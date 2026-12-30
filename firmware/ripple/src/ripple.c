/* SPDX-License-Identifier: MIT */

#define DT_DRV_COMPAT sofle_behavior_ripple

#include <stdbool.h>
#include <string.h>

#include <drivers/behavior.h>
#include <zephyr/device.h>
#include <zephyr/drivers/led_strip.h>
#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>
#include <zephyr/settings/settings.h>
#include <zephyr/sys/atomic.h>

#include <zmk/behavior.h>
#include <zmk/activity.h>
#include <zmk/event_manager.h>
#include <zmk/events/activity_state_changed.h>
#include <zmk/events/position_state_changed.h>
#include <zmk/rgb_underglow.h>
#include <zmk/workqueue.h>

#include "geometry.h"

#define IS_CENTRAL IS_ENABLED(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)

#if IS_CENTRAL
#include <zephyr/bluetooth/conn.h>
#include <zephyr/bluetooth/gatt.h>
#include <zmk/split/bluetooth/service.h>
#include <zmk/split/central.h>
#endif

LOG_MODULE_DECLARE(zmk, CONFIG_ZMK_LOG_LEVEL);

#define STRIP DT_CHOSEN(zmk_underglow)
BUILD_ASSERT(DT_PROP(STRIP, chain_length) == RIPPLE_LEDS, "The ripple effect needs 36 LEDs per half");

#define EFFECT_RIPPLE 4
#define EFFECT_COUNT 5
#define MAX_DROPS 6
#define FRAME_MS 33
/* Refresh period used by rgb_underglow.c */
#define UNDERGLOW_TICK_MS 50

struct drop {
    int64_t start;
    bool active;
    uint16_t distance[RIPPLE_LEDS];
};

struct press {
    int64_t time;
    uint8_t position;
    bool forward;
};

/* Defined in ZMK's rgb_underglow.c */
extern struct k_timer underglow_tick;

int __real_zmk_rgb_underglow_calc_effect(int direction);
int __real_zmk_rgb_underglow_select_effect(int effect);
int __real_zmk_rgb_underglow_on(void);

static const struct device *const strip = DEVICE_DT_GET(STRIP);
static atomic_t selected;
/* Set while this half has seen no key press for CONFIG_ZMK_IDLE_TIMEOUT. */
static atomic_t idle;

/* Only used on the low priority queue, which is also where ZMK writes to the LEDs. */
static struct drop drops[MAX_DROPS];
static struct led_rgb pixels[RIPPLE_LEDS];

K_MSGQ_DEFINE(presses, sizeof(struct press), 8, 8);

static void render(struct k_work *work);
static K_WORK_DELAYABLE_DEFINE(render_work, render);

static bool leds_on(void) {
    bool on = false;
    return zmk_rgb_underglow_get_state(&on) == 0 && on;
}

static bool showing(void) { return atomic_get(&selected) && leds_on(); }

static void render_now(void) {
    k_work_reschedule_for_queue(zmk_workqueue_lowprio_work_q(), &render_work, K_NO_WAIT);
}

/* ZMK's own effects redraw every 50 ms. Only let them run while this half is in use. */
static void start_zmk_effect(void) {
    if (leds_on() && !atomic_get(&idle)) {
        k_timer_start(&underglow_tick, K_NO_WAIT, K_MSEC(UNDERGLOW_TICK_MS));
    }
}

static void darken(struct k_work *work) {
    /* A key press may have ended the idle time while this was waiting. */
    if (!atomic_get(&idle)) {
        return;
    }

    memset(pixels, 0, sizeof(pixels));
    int err = led_strip_update_rgb(strip, pixels, RIPPLE_LEDS);
    if (err) {
        LOG_ERR("Failed to darken the LEDs (%d)", err);
    }
}
static K_WORK_DEFINE(darken_work, darken);

/*
 * Stops ZMK's effect and shows black, without changing the saved on/off state. The queue keeps its
 * order, so a frame that ZMK had already queued is drawn first and the black one stays.
 */
static void stop_zmk_effect(void) {
    k_timer_stop(&underglow_tick);
    k_work_submit_to_queue(zmk_workqueue_lowprio_work_q(), &darken_work);
}

static void queue_press(uint8_t position, bool forward) {
    struct press press = {.time = k_uptime_get(), .position = position, .forward = forward};

    /* Never wait here: a missing drop is better than a late key. */
    if (position < RIPPLE_KEYS && k_msgq_put(&presses, &press, K_NO_WAIT) == 0) {
        render_now();
    }
}

static void add_drop(const struct press *press) {
    struct drop *slot = &drops[0];

    for (int i = 0; i < MAX_DROPS; i++) {
        if (!drops[i].active) {
            slot = &drops[i];
            break;
        }
        if (drops[i].start < slot->start) {
            slot = &drops[i];
        }
    }

    slot->active = true;
    slot->start = press->time;
    for (int i = 0; i < RIPPLE_LEDS; i++) {
        slot->distance[i] = ripple_distance(
            ripple_keys[press->position],
            ripple_led_position(i, !IS_CENTRAL, CONFIG_SOFLE_RIPPLE_FIRST_KEY_LED));
    }
}

#if IS_CENTRAL
#define RIPPLE_DEV DEVICE_DT_NAME(DT_DRV_INST(0))
/*
 * The computer and the right half share CONFIG_BT_BUF_ACL_TX_COUNT send buffers. The right half can
 * take over 200 ms to free one, so drops may only hold two and the rest stay free for key reports.
 */
#define MAX_IN_FLIGHT 2
BUILD_ASSERT(CONFIG_BT_BUF_ACL_TX_COUNT >= MAX_IN_FLIGHT + 3, "Too few buffers left for key reports");

static struct k_spinlock in_flight_lock;
static struct bt_conn *in_flight_conn;
static int in_flight;

int __real_bt_gatt_write_without_response_cb(struct bt_conn *conn, uint16_t handle,
                                             const void *data, uint16_t length, bool sign,
                                             bt_gatt_complete_func_t func, void *user_data);

static bool reserve_send(struct bt_conn *conn) {
    k_spinlock_key_t key = k_spin_lock(&in_flight_lock);
    bool ok = in_flight < MAX_IN_FLIGHT;

    if (ok) {
        in_flight++;
        in_flight_conn = conn;
    }
    k_spin_unlock(&in_flight_lock, key);
    return ok;
}

static void release_send(struct bt_conn *conn, void *user_data) {
    k_spinlock_key_t key = k_spin_lock(&in_flight_lock);

    if (conn == in_flight_conn && in_flight > 0) {
        in_flight--;
    }
    k_spin_unlock(&in_flight_lock, key);
}

/* Zephyr does not report writes that were still waiting when the link dropped. */
static void disconnected(struct bt_conn *conn, uint8_t reason) {
    k_spinlock_key_t key = k_spin_lock(&in_flight_lock);

    if (conn == in_flight_conn) {
        in_flight = 0;
        in_flight_conn = NULL;
    }
    k_spin_unlock(&in_flight_lock, key);
}

BT_CONN_CB_DEFINE(ripple_conn_callbacks) = {.disconnected = disconnected};

/* ZMK sends behaviors to the right half with this call. Everything but drops passes unchanged. */
int __wrap_bt_gatt_write_without_response_cb(struct bt_conn *conn, uint16_t handle,
                                             const void *data, uint16_t length, bool sign,
                                             bt_gatt_complete_func_t func, void *user_data) {
    const struct zmk_split_run_behavior_payload *payload = data;

    if (length != sizeof(*payload) || func != NULL ||
        strncmp(payload->behavior_dev, RIPPLE_DEV, sizeof(payload->behavior_dev)) != 0) {
        return __real_bt_gatt_write_without_response_cb(conn, handle, data, length, sign, func,
                                                        user_data);
    }

    if (!reserve_send(conn)) {
        /* Skip this drop on the right half. */
        return 0;
    }

    int err = __real_bt_gatt_write_without_response_cb(conn, handle, data, length, sign,
                                                       release_send, NULL);
    if (err) {
        release_send(conn, NULL);
    }
    return err;
}
#endif

static void forward_press(const struct press *press) {
#if IS_CENTRAL
    struct zmk_behavior_binding binding = {
        .behavior_dev = RIPPLE_DEV,
        .param1 = press->position,
    };
    struct zmk_behavior_binding_event event = {.position = press->position,
                                               .timestamp = press->time};

    for (int i = 0; i < ZMK_SPLIT_CENTRAL_PERIPHERAL_COUNT; i++) {
        zmk_split_central_invoke_behavior(i, &binding, event, true);
    }
#endif
}

/* color holds the full brightness value of each channel, level scales it. */
static struct led_rgb scale(struct led_rgb color, uint32_t level) {
    return (struct led_rgb){
        .r = color.r * level / 255,
        .g = color.g * level / 255,
        .b = color.b * level / 255,
    };
}

static struct led_rgb user_color(void) {
    struct zmk_led_hsb hsb = zmk_rgb_underglow_calc_hue(0);
    uint32_t max = 255 * hsb.b * CONFIG_ZMK_RGB_UNDERGLOW_BRT_MAX / 10000;
    uint32_t min = max * (100 - hsb.s) / 100;
    uint32_t part = hsb.h % 60;
    uint32_t up = min + (max - min) * part / 60;
    uint32_t down = max - (max - min) * part / 60;

    switch (hsb.h / 60 % 6) {
    case 0:
        return (struct led_rgb){.r = max, .g = up, .b = min};
    case 1:
        return (struct led_rgb){.r = down, .g = max, .b = min};
    case 2:
        return (struct led_rgb){.r = min, .g = max, .b = up};
    case 3:
        return (struct led_rgb){.r = min, .g = down, .b = max};
    case 4:
        return (struct led_rgb){.r = up, .g = min, .b = max};
    default:
        return (struct led_rgb){.r = max, .g = min, .b = down};
    }
}

static void render(struct k_work *work) {
    bool visible = showing();
    struct press press;

    while (k_msgq_get(&presses, &press, K_NO_WAIT) == 0) {
        if (visible) {
            add_drop(&press);
            if (press.forward) {
                forward_press(&press);
            }
        }
    }

    if (!visible) {
        memset(drops, 0, sizeof(drops));
        return;
    }

    int64_t now = k_uptime_get();
    struct led_rgb color = user_color();
    bool moving = false;

    for (int d = 0; d < MAX_DROPS; d++) {
        if (now - drops[d].start >= CONFIG_SOFLE_RIPPLE_DURATION_MS) {
            drops[d].active = false;
        }
        moving |= drops[d].active;
    }

    for (int i = 0; i < RIPPLE_LEDS; i++) {
        uint32_t level = 0;

        for (int d = 0; d < MAX_DROPS; d++) {
            if (drops[d].active) {
                level += ripple_level(now - drops[d].start, drops[d].distance[i],
                                      CONFIG_SOFLE_RIPPLE_DURATION_MS, CONFIG_SOFLE_RIPPLE_SPEED,
                                      CONFIG_SOFLE_RIPPLE_WIDTH);
            }
        }
        pixels[i] = scale(color, MIN(level, 255));
    }

    /* The driver may reuse the buffer, so pixels is rebuilt for every frame. */
    int err = led_strip_update_rgb(strip, pixels, RIPPLE_LEDS);
    if (err) {
        LOG_ERR("Failed to update the LEDs (%d)", err);
    }

    /* With no drop left the LEDs are now dark, and nothing runs until the next key press. */
    if (moving) {
        k_work_schedule_for_queue(zmk_workqueue_lowprio_work_q(), &render_work, K_MSEC(FRAME_MS));
    }
}

#if IS_ENABLED(CONFIG_SETTINGS)
static void save(struct k_work *work) {
    uint8_t value = atomic_get(&selected);
    settings_save_one("ripple/selected", &value, sizeof(value));
}
static K_WORK_DELAYABLE_DEFINE(save_work, save);

static int load(const char *name, size_t len, settings_read_cb read_cb, void *cb_arg) {
    uint8_t value;

    if (!settings_name_steq(name, "selected", NULL)) {
        return -ENOENT;
    }
    if (len != sizeof(value)) {
        return -EINVAL;
    }

    int rc = read_cb(cb_arg, &value, sizeof(value));
    if (rc < 0) {
        return rc;
    }
    atomic_set(&selected, value != 0);
    return 0;
}

/* Runs after all settings are loaded, so ZMK's own effect may already have started. */
static int loaded(void) {
    if (atomic_get(&selected)) {
        k_timer_stop(&underglow_tick);
        render_now();
    }
    return 0;
}

SETTINGS_STATIC_HANDLER_DEFINE(sofle_ripple, "ripple", NULL, load, loaded, NULL);
#endif

static void set_selected(bool value) {
    if (atomic_set(&selected, value) != value) {
#if IS_ENABLED(CONFIG_SETTINGS)
        k_work_reschedule(&save_work, K_MSEC(CONFIG_ZMK_SETTINGS_SAVE_DEBOUNCE));
#endif
    }
}

int __wrap_zmk_rgb_underglow_calc_effect(int direction) {
    int current =
        atomic_get(&selected) ? EFFECT_RIPPLE : __real_zmk_rgb_underglow_calc_effect(0);
    return (current + EFFECT_COUNT + direction) % EFFECT_COUNT;
}

int __wrap_zmk_rgb_underglow_select_effect(int effect) {
    if (effect == EFFECT_RIPPLE) {
        set_selected(true);
        k_timer_stop(&underglow_tick);
        render_now();
        return 0;
    }

    int err = __real_zmk_rgb_underglow_select_effect(effect);
    if (err < 0) {
        return err;
    }

    set_selected(false);
    if (atomic_get(&idle)) {
        /* Changed from the other half: clear any ring that was still showing on this one. */
        stop_zmk_effect();
    } else {
        start_zmk_effect();
    }
    return err;
}

int __wrap_zmk_rgb_underglow_on(void) {
    int err = __real_zmk_rgb_underglow_on();

    if (atomic_get(&selected)) {
        k_timer_stop(&underglow_tick);
        render_now();
    } else if (atomic_get(&idle)) {
        /* Switched on from the other half: stay dark until a key is pressed on this one. */
        stop_zmk_effect();
    }
    return err;
}

static int position_listener(const zmk_event_t *eh) {
    const struct zmk_position_state_changed *ev = as_zmk_position_state_changed(eh);

    if (ev && ev->state && showing()) {
        /* The right half already shows its own keys, so only send it the left ones. */
        queue_press(ev->position, IS_CENTRAL && ev->source == ZMK_POSITION_STATE_CHANGE_SOURCE_LOCAL);
    }
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(sofle_ripple, position_listener);
ZMK_SUBSCRIPTION(sofle_ripple, zmk_position_state_changed);

#if IS_ENABLED(CONFIG_SOFLE_LEDS_OFF_WHEN_IDLE)
/*
 * Lit LEDs are by far the largest load on the battery, so ZMK's effects go dark while idle and
 * return with the next key press. The water drop effect is already dark between key presses.
 */
static int activity_listener(const zmk_event_t *eh) {
    const struct zmk_activity_state_changed *ev = as_zmk_activity_state_changed(eh);

    if (!ev) {
        return ZMK_EV_EVENT_BUBBLE;
    }

    bool now_idle = ev->state != ZMK_ACTIVITY_ACTIVE;

    if (atomic_set(&idle, now_idle) == now_idle || atomic_get(&selected) || !leds_on()) {
        return ZMK_EV_EVENT_BUBBLE;
    }

    if (now_idle) {
        stop_zmk_effect();
    } else {
        start_zmk_effect();
    }
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(sofle_leds_idle, activity_listener);
ZMK_SUBSCRIPTION(sofle_leds_idle, zmk_activity_state_changed);
#endif

static int on_pressed(struct zmk_behavior_binding *binding, struct zmk_behavior_binding_event event) {
    if (showing()) {
        queue_press(MIN(binding->param1, RIPPLE_KEYS), false);
    }
    return ZMK_BEHAVIOR_OPAQUE;
}

static int on_released(struct zmk_behavior_binding *binding,
                       struct zmk_behavior_binding_event event) {
    return ZMK_BEHAVIOR_OPAQUE;
}

static const struct behavior_driver_api ripple_driver_api = {
    .binding_pressed = on_pressed,
    .binding_released = on_released,
};

BEHAVIOR_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL, CONFIG_KERNEL_INIT_PRIORITY_DEFAULT,
                        &ripple_driver_api);

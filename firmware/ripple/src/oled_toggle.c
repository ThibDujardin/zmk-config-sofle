/* SPDX-License-Identifier: MIT */

#define DT_DRV_COMPAT sofle_behavior_oled_toggle

#include <stdbool.h>

#include <drivers/behavior.h>
#include <zephyr/device.h>
#include <zephyr/init.h>
#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>
#include <zephyr/settings/settings.h>
#include <zephyr/sys/atomic.h>

#include <zmk/activity.h>
#include <zmk/behavior.h>
#include <zmk/display.h>

LOG_MODULE_DECLARE(zmk, CONFIG_ZMK_LOG_LEVEL);

/*
 * Puts the OLED controller to sleep on request. Its power stays on, so it keeps its setup and can
 * come back at any time, unlike after a power cut.
 */

/* Defined in ZMK's display/main.c */
extern struct k_work unblank_display_work;
void unblank_display_cb(struct k_work *work);
void blank_display_cb(struct k_work *work);

int __real_zmk_display_init(void);

static atomic_t oled_off;

/* ZMK wakes the screen on the first key press after an idle period. Skip that while it is off. */
static void unblank_if_on(struct k_work *work) {
    if (!atomic_get(&oled_off)) {
        unblank_display_cb(work);
    }
}

static void apply(struct k_work *work) {
    if (atomic_get(&oled_off)) {
        blank_display_cb(work);
    } else if (zmk_activity_get_state() == ZMK_ACTIVITY_ACTIVE) {
        unblank_display_cb(work);
    }
}
static K_WORK_DEFINE(apply_work, apply);

/* Settings are loaded before this runs. The screen setup is queued first and always lights it. */
int __wrap_zmk_display_init(void) {
    unblank_display_work.handler = unblank_if_on;

    int err = __real_zmk_display_init();
    if (atomic_get(&oled_off)) {
        k_work_submit_to_queue(zmk_display_work_q(), &apply_work);
    }
    return err;
}

#if IS_ENABLED(CONFIG_SETTINGS)
static void save(struct k_work *work) {
    uint8_t value = atomic_get(&oled_off);
    settings_save_one("oled/off", &value, sizeof(value));
}
static K_WORK_DELAYABLE_DEFINE(save_work, save);

static int load(const char *name, size_t len, settings_read_cb read_cb, void *cb_arg) {
    uint8_t value;

    if (!settings_name_steq(name, "off", NULL)) {
        return -ENOENT;
    }
    if (len != sizeof(value)) {
        return -EINVAL;
    }

    int rc = read_cb(cb_arg, &value, sizeof(value));
    if (rc < 0) {
        return rc;
    }
    atomic_set(&oled_off, value != 0);
    return 0;
}

SETTINGS_STATIC_HANDLER_DEFINE(sofle_oled, "oled", NULL, load, NULL, NULL);
#endif

/* The left half picks the new state, so both screens always end up the same. */
static int choose_state(struct zmk_behavior_binding *binding,
                        struct zmk_behavior_binding_event event) {
    binding->param1 = !atomic_get(&oled_off);
    return 0;
}

static int on_pressed(struct zmk_behavior_binding *binding, struct zmk_behavior_binding_event event) {
    atomic_set(&oled_off, binding->param1 != 0);
    k_work_submit_to_queue(zmk_display_work_q(), &apply_work);
#if IS_ENABLED(CONFIG_SETTINGS)
    k_work_reschedule(&save_work, K_MSEC(CONFIG_ZMK_SETTINGS_SAVE_DEBOUNCE));
#endif
    return ZMK_BEHAVIOR_OPAQUE;
}

static int on_released(struct zmk_behavior_binding *binding,
                       struct zmk_behavior_binding_event event) {
    return ZMK_BEHAVIOR_OPAQUE;
}

static const struct behavior_driver_api oled_toggle_driver_api = {
    .binding_convert_central_state_dependent_params = choose_state,
    .binding_pressed = on_pressed,
    .binding_released = on_released,
    .locality = BEHAVIOR_LOCALITY_GLOBAL,
#if IS_ENABLED(CONFIG_ZMK_BEHAVIOR_METADATA)
    .get_parameter_metadata = zmk_behavior_get_empty_param_metadata,
#endif
};

BEHAVIOR_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL, CONFIG_KERNEL_INIT_PRIORITY_DEFAULT,
                        &oled_toggle_driver_api);

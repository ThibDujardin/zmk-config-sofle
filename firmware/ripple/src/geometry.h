/* SPDX-License-Identifier: MIT */

#pragma once

#include <stdint.h>

#define RIPPLE_KEYS 60
#define RIPPLE_LEDS 36
#define RIPPLE_BOARD_WIDTH 1500

struct ripple_point {
    int16_t x;
    int16_t y;
};

/* Key centres by keymap position, in hundredths of a key width. From ZMK's josefadamcik Sofle layout. */
static const struct ripple_point ripple_keys[RIPPLE_KEYS] = {
    {50, 87}, {150, 87}, {250, 62}, {350, 50}, {450, 62}, {550, 74}, {950, 74}, {1050, 62}, {1150, 50}, {1250, 62}, {1350, 87}, {1450, 87},
    {50, 187}, {150, 187}, {250, 162}, {350, 150}, {450, 162}, {550, 174}, {950, 174}, {1050, 162}, {1150, 150}, {1250, 162}, {1350, 187}, {1450, 187},
    {50, 287}, {150, 287}, {250, 262}, {350, 250}, {450, 262}, {550, 274}, {950, 274}, {1050, 262}, {1150, 250}, {1250, 262}, {1350, 287}, {1450, 287},
    {50, 387}, {150, 387}, {250, 362}, {350, 350}, {450, 362}, {550, 374}, {650, 324}, {850, 324}, {950, 374}, {1050, 362}, {1150, 350}, {1250, 362}, {1350, 387}, {1450, 387},
    {225, 487}, {325, 462}, {425, 462}, {529, 471}, {636, 476}, {864, 476}, {971, 471}, {1075, 462}, {1175, 462}, {1275, 487},
};

/*
 * Left half chain in PandaKB's QMK order: one unused LED, six underglow LEDs, then the keys in a
 * zigzag from the outer thumb key. The right half is its mirror image.
 */
#define RIPPLE_KEYS_FIRST 7

static const struct ripple_point ripple_underglow[RIPPLE_KEYS_FIRST] = {
    /* Unused position, placed at the encoder. */
    {650, 324},
    {150, 154}, {350, 70}, {550, 137}, {600, 487}, {400, 462}, {200, 487},
};

static const uint8_t ripple_led_keys[RIPPLE_LEDS - RIPPLE_KEYS_FIRST] = {
    50, 36, 24, 12, 0,  1,  13, 25, 37, 51, 52, 38, 26, 14, 2,
    3,  15, 27, 39, 53, 54, 40, 28, 16, 4,  5,  17, 29, 41,
};

static inline struct ripple_point ripple_led_position(int led, bool right_half, int first_key_led) {
    int i = (led + RIPPLE_KEYS_FIRST - first_key_led) % RIPPLE_LEDS;
    struct ripple_point p = i < RIPPLE_KEYS_FIRST
                                ? ripple_underglow[i]
                                : ripple_keys[ripple_led_keys[i - RIPPLE_KEYS_FIRST]];

    if (right_half) {
        p.x = RIPPLE_BOARD_WIDTH - p.x;
    }
    return p;
}

static inline uint16_t ripple_distance(struct ripple_point a, struct ripple_point b) {
    int32_t dx = a.x - b.x;
    int32_t dy = a.y - b.y;
    uint32_t n = dx * dx + dy * dy;
    uint32_t root = 0;

    for (uint32_t bit = 1U << 30; bit; bit >>= 2) {
        if (n >= root + bit) {
            n -= root + bit;
            root = (root >> 1) + bit;
        } else {
            root >>= 1;
        }
    }
    return root;
}

/* Brightness from 0 to 255 of one drop on an LED at the given distance. */
static inline uint8_t ripple_level(uint32_t age_ms, uint32_t distance, uint32_t duration_ms,
                                   uint32_t speed, uint32_t width) {
    if (age_ms >= duration_ms) {
        return 0;
    }

    /* Key widths per second to hundredths per millisecond. */
    uint32_t radius = age_ms * speed / 10;
    uint32_t offset = distance > radius ? distance - radius : radius - distance;

    if (offset >= width) {
        return 0;
    }
    return 255 * (width - offset) / width * (duration_ms - age_ms) / duration_ms;
}

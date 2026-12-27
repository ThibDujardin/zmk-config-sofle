/* SPDX-License-Identifier: MIT */
/* Run on a computer: cc -Wall -Wextra -Werror -o /tmp/geometry_test geometry_test.c && /tmp/geometry_test */

#include <assert.h>
#include <stdbool.h>
#include <stdio.h>

#include "../src/geometry.h"

static int nearest_led(int key, bool right, int first) {
    int best = 0;
    for (int i = 1; i < RIPPLE_LEDS; i++) {
        if (ripple_distance(ripple_keys[key], ripple_led_position(i, right, first)) <
            ripple_distance(ripple_keys[key], ripple_led_position(best, right, first))) {
            best = i;
        }
    }
    return best;
}

int main(void) {
    bool seen[RIPPLE_KEYS] = {false};

    for (int i = 0; i < RIPPLE_LEDS - RIPPLE_KEYS_FIRST; i++) {
        int key = ripple_led_keys[i];
        assert(key < RIPPLE_KEYS && !seen[key]);
        seen[key] = true;
        assert(ripple_keys[key].x < RIPPLE_BOARD_WIDTH / 2);
        for (int first = 6; first <= 7; first++) {
            assert(nearest_led(key, false, first) == i + first);
        }
    }

    /* Top row: outer left key is LED 11, and so is its mirror on the right half. */
    assert(nearest_led(0, false, 7) == 11);
    assert(nearest_led(11, true, 7) == 11);

    struct ripple_point a = {0, 0}, b = {300, 400}, c = {1500, 500};
    assert(ripple_distance(a, a) == 0);
    assert(ripple_distance(a, b) == 500);
    assert(ripple_distance(c, a) == 1581);

    assert(ripple_level(0, 0, 900, 14, 130) == 255);
    assert(ripple_level(900, 0, 900, 14, 130) == 0);
    assert(ripple_level(0, 400, 900, 14, 130) == 0);
    /* The ring reaches a key four widths away after about 286 ms, and has left the start. */
    assert(ripple_level(286, 400, 900, 14, 130) > 150);
    assert(ripple_level(286, 0, 900, 14, 130) == 0);

    puts("ok");
    return 0;
}

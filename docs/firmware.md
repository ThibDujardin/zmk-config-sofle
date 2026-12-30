# Firmware guide

## What this repository contains

This is a ZMK user configuration for the PandaKB Sofle, not a separate ZMK firmware fork. `config/west.yml` fetches ZMK `v0.3` from the upstream `zmkfirmware/zmk` repository, plus the `zmk-nice-oled` display module pinned to a commit. Keep the workflow version in `build.yml` equal to the ZMK version: newer ZMK renames the `nice_nano_v2` board used here. The files you are most likely to edit are:

| File | Purpose |
| --- | --- |
| [`config/sofle.keymap`](../config/sofle.keymap) | Key bindings, layers, macros, and the French AZERTY key aliases. |
| [`config/sofle.conf`](../config/sofle.conf) | Firmware features such as OLED widgets, sleep, encoders, RGB, and ZMK Studio. |
| [`config/sofle_left.conf`](../config/sofle_left.conf) | Left-half-only settings: reporting the right half's battery. |
| [`build.yaml`](../build.yaml) | Left/right wireless split builds and the settings-reset build. |
| [`.github/workflows/build.yml`](../.github/workflows/build.yml) | Runs the upstream ZMK GitHub Actions build workflow. |

The left and right targets use `nice_nano_v2` controllers and the `sofle_left` / `sofle_right` shields. The split wireless behavior is provided by those ZMK shields; it is not something you need to implement in the keymap. ZMK Studio's USB RPC snippet is enabled on the left build only.

## French AZERTY

Set the macOS input source to **French**, the layout of a Mac AZERTY keyboard. On **French - PC**, **ABC-AZERTY**, or Windows, several symbols come out wrong, including `-`, `!`, `=`, and `@`. ZMK sends key positions; it cannot change the host's input source.

The keymap is written in intended French characters. [`config/keys_fr_mac.h`](../config/keys_fr_mac.h) defines the symbols that are in a different place on a Mac (`MAC_*`). The letters, digits, and remaining symbols come from [`config/keys_fr.h`](../config/keys_fr.h) (`FR_*`), from zmk-locale-generator v1.5.0 with its Unicode data license.

The number row and the `, ; : =` keys match a Mac keyboard, with or without Shift. The Sofle has fewer keys, so `)`, `$`, and `-` are on the right thumb row; with Shift they give `°`, `*`, and `_`. Holding `lower` gives digits and programming symbols.

Hold `raise` and press the base-layer `,` `;` `:` `=` keys for `<` `>` `` ` `` `~`. The last two are dead keys; press Space after them. If `<` and `>` give `@` and `#`, change the keyboard type to ANSI in the macOS keyboard settings.

The undo/cut/copy/paste macros currently use the macOS Command modifier. They now send the correct French-layout letters, but Windows uses Ctrl for these shortcuts. A separate Windows shortcut mode can be added if you want the same macro positions to work on both systems.

## Bluetooth devices

The keyboard remembers up to five computers or phones, one per slot. Hold `raise` and use the left half's top row:

- **Device 1 to 5** (`BT_SEL 0` to `BT_SEL 4`) switches to that slot. To pair a new device, select a free slot, then connect to the keyboard from that device's Bluetooth settings.
- **Forget device** (`BT_CLR`) erases the pairing of the slot in use. Also remove the keyboard from that device's Bluetooth settings before pairing again.

When USB and Bluetooth are both connected, **USB/BT** (hold `lower` and `raise`, then press the right encoder position) chooses which one receives typing.

## Media keys

Hold `raise` and press I, O, or P for the previous track, play/pause, or the next track. Without `raise`, turn the left knob for the volume, press it to mute, and press the right knob to play or pause.

## Screenshots

macOS does not use the Print Screen key. Hold `raise` and press the Z position to select an area to capture on macOS (Cmd+Shift+4), or the R position for the Windows Print Screen key.

## OLED and ZMK Studio

The display is enabled in `config/sofle.conf` and drawn by the [`nice_oled` module](https://github.com/mctechnology17/zmk-nice-oled), as in PandaKB's own firmware; its options are listed in the module README. The screen and the lit LEDs turn off after 1 minute without a key press and return with the next key press; see [Battery life](#battery-life). Deep sleep follows after 15 minutes and also cuts power to the LEDs. **OLED on/off** and **LEDs on/off** are separate keys; see [Lights and screens](#lights-and-screens). ZMK Studio is also already enabled, with its USB transport snippet on the left/central build. Connect the left half over USB when using Studio.

The OLED is a small status display; it is not where the full keymap diagram goes. ZMK Studio is the interactive keymap editor, and the SVG below is a separate, static reference for the layers:

![Sofle AZERTY keymap](../images/sofle-keymap.svg)

To regenerate the SVG after changing the keymap, install `keymap-drawer` and run:

```sh
keymap -c config/keymap-drawer.yaml parse --zmk-keymap config/sofle.keymap --columns 6 \
  --layer-names "AZERTY - normal layer" "LOWER - hold the left thumb key" \
    "RAISE - hold the right thumb key" "ADJUST - hold both thumb keys" \
  | keymap -c config/keymap-drawer.yaml draw - > images/sofle-keymap.svg
```

## Lights and screens

Hold `lower` and `raise`, then press a key on the left half:

| Key | Position | Effect on both halves |
| --- | --- | --- |
| **LEDs on/off** | Tab, or press the left knob | LEDs only. They still draw standby current while dark. |
| **OLED on/off** | Left Shift | Screens only, by putting them to sleep. They come back at once. While off, they may flash briefly at startup. |
| **All ON** | Left Ctrl | Restores power to the LEDs and screens. The screens also need a full restart. |
| **All OFF** | W | Cuts power to the LEDs and screens. This saves the most battery. |

The LEDs and the OLED share one power switch on the board, so only **All OFF** can remove the LED standby current. The keyboard remembers all of these choices across restarts.

## LED effects

**Next effect** cycles through five effects: solid, breathe, spectrum, swirl, and water drop. The first four come from ZMK `v0.3`.

Water drop is added by [`firmware/ripple`](../firmware/ripple). The LEDs stay dark until a key is pressed, then a ring spreads from that key across both halves. It uses the current color, saturation, and brightness. Its speed, width, and duration are the `CONFIG_SOFLE_RIPPLE_*` options in `firmware/ripple/Kconfig`, which can be set in `config/sofle.conf`. Both halves need firmware from the same build. During fast typing the right half may skip some rings from left-hand keys, because key reports go first.

The LED order comes from PandaKB's QMK source and has not been checked on this keyboard. If rings start one key away from the pressed key, set `CONFIG_SOFLE_RIPPLE_FIRST_KEY_LED=6`.

- **Color -/+** works in solid, breathe, and water drop. Spectrum and swirl run through all colors by themselves.
- **Satur. -/+** works in every effect. It starts at the maximum, so use **Satur. -** first. At zero the LEDs are white and **Color -/+** shows no change.
- **Bright -/+** works in all except breathe, which controls the brightness itself.

Solid, breathe, spectrum, and swirl go dark after 1 minute without a key press and return with the next one.

## Battery life

Each half has its own 1500 mAh battery and its own idle and sleep timers. The currents below are estimates from typical part data for one half. They were not measured on this keyboard.

| State of one half | Estimated current | Estimated time on about 1300 mAh |
| --- | --- | --- |
| LEDs lit in one saturated color (solid, breathe, spectrum, swirl) | 100 to 300 mA, set by brightness; white can be up to three times more | 4 to 12 hours, less for white |
| LEDs dark but powered: water drop between key presses, LEDs toggled off, or idle | 20 to 50 mA | 1 to 2.5 days |
| **All OFF** (LEDs and OLED unpowered) | 1 to 2 mA | several weeks |
| Deep sleep | far below 1 mA | months |

What the firmware does about it:

- **Idle after 1 minute** (`CONFIG_ZMK_IDLE_TIMEOUT`, was 10 minutes). The OLED turns off, and solid, breathe, spectrum, and swirl go dark (`CONFIG_SOFLE_LEDS_OFF_WHEN_IDLE`). The next key press or encoder turn brings both back at once, with the same effect and brightness. The saved LED state does not change, so the LEDs are still on after deep sleep. This also applies on USB power.
- The left half counts the keys of both halves, the right half only its own. After a minute of left-hand-only use its OLED and LEDs are dark until a right-hand key is pressed. Water drop rings from left-hand keys still cross it.
- **Deep sleep after 15 minutes** (`CONFIG_ZMK_IDLE_SLEEP_TIMEOUT`, unchanged). Waking takes a reconnection and usually loses the first key press, so a shorter delay costs comfort. Lower it if battery life matters more to you.

What you can do:

- **Bright -** is the strongest control while the LEDs are lit: the current follows the brightness. One color (red, green, or blue at full saturation) draws about a third of white.
- Water drop keeps the LEDs dark most of the time, so it lasts several times longer than a lit effect.
- The LED chips draw standby current even when dark. Toggling the LEDs off therefore saves no more than water drop does. Only **All OFF** removes that standby current, and it turns the OLED off too; see the next section for how to get the OLED back.

Cutting LED power automatically while idle would save the most, but the OLED does not come back when power returns without a restart, so it is not done.

## LEDs or OLED stay off

**All OFF** cuts power to the LEDs and OLED on both halves, and the keyboard remembers it across restarts and flashing. While power is off, the other LED keys have no visible effect. To recover:

1. Switch both halves on and check that both type. Hold `lower` and `raise`, then press **All ON** (the left Ctrl position). The LEDs should light immediately.
2. Wait 10 seconds so the state is saved.
3. Unplug USB, switch both halves off, wait 30 seconds, then switch them back on. The OLED controller is only initialised at startup. On this keyboard the reset button did not bring the screens back, but a full power cut did.
4. If the LEDs are back but the screens are still dark, press **OLED on/off** once: that choice is saved separately.

If that does not work, use "Restore Stock Settings" in ZMK Studio in case an older saved keymap hides the key. As a last resort, flash `settings_reset` and then the normal firmware on both halves; this also clears Bluetooth pairings.

## Build and flash

Push a change to GitHub or run the `Build` workflow manually. Download the left/right firmware artifacts from the workflow run, then follow the [ZMK installation guide](https://zmk.dev/docs/user-setup) to flash them. Use the settings-reset artifact only when you need to clear saved Bluetooth/settings state.

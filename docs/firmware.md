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

Set the host input source to the matching PC layout: **French - PC** on macOS and the standard French AZERTY layout on Windows. The built-in macOS **French** input source uses different symbol positions and does not match these aliases. ZMK sends keyboard HID usages; it cannot change the host's input source.

The keymap uses `FR_*` aliases from [`config/keys_fr.h`](../config/keys_fr.h), so it is written in terms of intended French characters rather than US-position names. The alias header is from zmk-locale-generator v1.5.0 and includes its Unicode data license. The base layer follows a conventional French AZERTY arrangement; the number row sends the usual French-PC symbols, and holding `lower` gives digits and programming symbols. Verify punctuation on both host input sources after flashing, especially characters that use AltGr/Option.

The physical `<`/`>` key of an AZERTY keyboard does not exist on the Sofle. Hold `raise` and press the base-layer `,` `;` `:` `!` keys for `<` `>` `` ` `` `²`. The backtick may be a dead key on some hosts; press Space after it. If macOS swaps `<` and `²`, change the keyboard type to ISO in the keyboard settings.

The undo/cut/copy/paste macros currently use the macOS Command modifier. They now send the correct French-layout letters, but Windows uses Ctrl for these shortcuts. A separate Windows shortcut mode can be added if you want the same macro positions to work on both systems.

## Bluetooth devices

The keyboard remembers up to five computers or phones, one per slot. Hold `raise` and use the left half's top row:

- **Device 1 to 5** (`BT_SEL 0` to `BT_SEL 4`) switches to that slot. To pair a new device, select a free slot, then connect to the keyboard from that device's Bluetooth settings.
- **Forget device** (`BT_CLR`) erases the pairing of the slot in use. Also remove the keyboard from that device's Bluetooth settings before pairing again.

When USB and Bluetooth are both connected, **USB/BT** (hold `lower` and `raise`, then press the right encoder position) chooses which one receives typing.

## Screenshots

macOS does not use the Print Screen key. Hold `raise` and press the Z position to select an area to capture on macOS (Cmd+Shift+4), or the R position for the Windows Print Screen key.

## OLED and ZMK Studio

The display is enabled in `config/sofle.conf` and drawn by the [`nice_oled` module](https://github.com/mctechnology17/zmk-nice-oled), as in PandaKB's own firmware; its options are listed in the module README. The screen turns off after 10 minutes without a key press. Deep sleep follows after 15 minutes and also cuts power to the LEDs. Toggling RGB off no longer turns the screen off. ZMK Studio is also already enabled, with its USB transport snippet on the left/central build. Connect the left half over USB when using Studio.

The OLED is a small status display; it is not where the full keymap diagram goes. ZMK Studio is the interactive keymap editor, and the SVG below is a separate, static reference for the layers:

![Sofle AZERTY keymap](../images/sofle-keymap.svg)

To regenerate the SVG after changing the keymap, install `keymap-drawer` and run:

```sh
keymap -c config/keymap-drawer.yaml parse --zmk-keymap config/sofle.keymap --columns 6 \
  --layer-names "AZERTY - normal layer" "LOWER - hold the left thumb key" \
    "RAISE - hold the right thumb key" "ADJUST - hold both thumb keys" \
  | keymap -c config/keymap-drawer.yaml draw - > images/sofle-keymap.svg
```

## LED effects

**Next effect** cycles through five effects: solid, breathe, spectrum, swirl, and water drop. The first four come from ZMK `v0.3`.

Water drop is added by [`firmware/ripple`](../firmware/ripple). The LEDs stay dark until a key is pressed, then a ring spreads from that key across both halves. It uses the current color, saturation, and brightness. Its speed, width, and duration are the `CONFIG_SOFLE_RIPPLE_*` options in `firmware/ripple/Kconfig`, which can be set in `config/sofle.conf`. Both halves need firmware from the same build. During fast typing the right half may skip some rings from left-hand keys, because key reports go first.

The LED order comes from PandaKB's QMK source and has not been checked on this keyboard. If rings start one key away from the pressed key, set `CONFIG_SOFLE_RIPPLE_FIRST_KEY_LED=6`.

- **Color -/+** works in solid, breathe, and water drop. Spectrum and swirl run through all colors by themselves.
- **Satur. -/+** works in every effect. It starts at the maximum, so use **Satur. -** first. At zero the LEDs are white and **Color -/+** shows no change.
- **Bright -/+** works in all except breathe, which controls the brightness itself.

## LEDs or OLED stay off

**Power OFF** cuts power to the LEDs and OLED on both halves, and the keyboard remembers it across restarts and flashing. While power is off, the other LED keys have no visible effect. To recover:

1. Switch both halves on and check that both type. Hold `lower` and `raise`, then press **Power ON** (the Tab position). The LEDs should light immediately.
2. Wait 10 seconds so the state is saved.
3. Unplug USB, switch both halves off, wait 30 seconds, then switch them back on. The OLED controller is only initialised at startup. On this keyboard the reset button did not bring the screens back, but a full power cut did.

If that does not work, use "Restore Stock Settings" in ZMK Studio in case an older saved keymap hides the key. As a last resort, flash `settings_reset` and then the normal firmware on both halves; this also clears Bluetooth pairings.

## Build and flash

Push a change to GitHub or run the `Build` workflow manually. Download the left/right firmware artifacts from the workflow run, then follow the [ZMK installation guide](https://zmk.dev/docs/user-setup) to flash them. Use the settings-reset artifact only when you need to clear saved Bluetooth/settings state.

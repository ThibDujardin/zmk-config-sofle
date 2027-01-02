# PandaKB Sofle build

This repository tracks a wireless Sofle keyboard, its 3D-printed case, and its ZMK keymap.

![FreeCAD view of the left top shell](images/case/top-left.png)

## Case status

Both top shells have been printed and validated; these are the final top-shell files. The left PLA power slider also worked on a printed USB corner: ON/OFF worked, the USB-C cable went fully in, and charging worked. The user also reports the V11 bottoms as good ([scope of each trial](docs/design-and-status.md)). They use M2×20 screws, M2 nuts, and one layer of 3 mm foam; the earlier heat-set insert design was dropped. The slider in PETG has no separate report yet.

- [Current STL files, test pieces, and CAD sources](case/README.md)
- [Printing and assembly](docs/printing-and-assembly.md)
- [Dimensions and coordinate frame](docs/dimensions.md)
- [Design notes, test history, and next steps](docs/design-and-status.md)

## Hardware

- [PandaKB Sofle RGB MX Kit3 wireless](https://pandakb.com/products/pcb-kit/sofle-rgb-mx-pcb-kit/), nRF52840 nice!nano-type controllers, OLED, and one encoder observed on the left. The physical PCB revision is not confirmed.
- Outemu Honey Peach V3 silent linear MX switches.
- Two 3.7 V, 1500 mAh batteries, each 75 × 40 × 3 mm, with MX1.25 connectors.
- Per half: five M2×20 screws through the top plate and five standard M2 hex nuts pressed into the underside. No heat-set inserts.
- Black adhesive foam, 6 mm wide and 3 mm thick: one layer on each side of every screw.
- White braided Apple USB-C cable used for the corner test.

See the [PandaKB electronics build guide](https://pandakb.com/build-guides/sofle-rgb-mx-build-guide/) for the kit, and use the case-specific assembly instructions above.

## Firmware

The [firmware guide](docs/firmware.md) explains the repo structure, French AZERTY mapping, wireless split builds, OLED status widgets, ZMK Studio, and flashing. The current keymap is also shown in [the layer diagram](images/sofle-keymap.svg).

| Layer | Current use |
| --- | --- |
| `AZERTY` | Mac French AZERTY typing, symbols on the number row, media keys, and thumb keys for `lower` and `raise`. |
| `lower` | Hold Lower for function keys, digits, and programming symbols. |
| `raise` | Hold Raise for navigation, Bluetooth profiles, and GUI-based undo/cut/copy/paste macros. |
| `adjust` | Hold Lower and Raise together for Bluetooth, RGB, external power, and output controls. |

### Layer ideas

Ideas only; none have been selected or implemented. Possible candidates: a navigation and editing layer, a numpad layer, or shortcuts for recurring application tasks. Record real usage before choosing a new layer.

## Credits and licensing

The shell and bottom derive from [AlexNly's case](https://github.com/AlexNly/zmk-config-sofle/tree/main/case). The Sofle/PandaKB PCB plan has its own [upstream MIT notice](case/sources/pcb/UPSTREAM-NOTICE.txt). See [licensing and provenance](docs/licensing.md): there is no confirmed license covering the whole repository.

# PandaKB Sofle build

This repository tracks a wireless Sofle keyboard, its 3D-printed case, and its ZMK keymap.

![FreeCAD view of the left top shell](images/case/top-left.png)

## Case status

Both top shells have been printed and validated; these are the final top-shell files. The left PLA power slider also worked on a printed USB corner: ON/OFF worked, the USB-C cable went fully in, and charging worked. The slider in PETG and the bottom have not yet been validated in the assembled case.

- [Current STL files, test pieces, and CAD sources](case/README.md)
- [Printing and assembly](docs/printing-and-assembly.md)
- [Dimensions and coordinate frame](docs/dimensions.md)
- [Design notes, test history, and next steps](docs/design-and-status.md)

## Hardware

- [PandaKB Sofle RGB MX Kit3 wireless](https://pandakb.com/products/pcb-kit/sofle-rgb-mx-pcb-kit/), nRF52840 nice!nano-type controllers, OLED, and one encoder observed on the left. The physical PCB revision is not confirmed.
- Outemu Honey Peach V3 silent linear MX switches.
- Two 3.7 V, 1500 mAh batteries, each 75 × 40 × 3 mm, with MX1.25 connectors.
- Brass M2 heat-set inserts, 4 mm long and 3.5 mm outside diameter; M2×16 screws through the top plate.
- Black adhesive foam, 6 mm wide and 3 mm thick, two layers per screw column.
- White braided Apple USB-C cable used for the corner test.

See the [PandaKB electronics build guide](https://pandakb.com/build-guides/sofle-rgb-mx-build-guide/) for the kit, and use the case-specific assembly instructions above.

## Firmware

The current bindings are in [`config/sofle.keymap`](config/sofle.keymap), and the settings are in [`config/sofle.conf`](config/sofle.conf). The [build matrix](build.yaml) builds left, right, and settings-reset targets; ZMK Studio is enabled on the left build. Firmware artifacts come from the [GitHub Actions workflow](.github/workflows/build.yml), not a directory in this repo. See the [ZMK installation guide](https://zmk.dev/docs/user-setup) for flashing.

| Layer | Current use |
| --- | --- |
| `default` | QWERTY typing, number row, media keys, and thumb keys for `lower` and `raise`. |
| `lower` | Hold Lower for function keys, numbers, and symbols. |
| `raise` | Hold Raise for navigation, Bluetooth profiles, and GUI-based undo/cut/copy/paste macros. |
| `adjust` | Hold Lower and Raise together for Bluetooth, RGB, external power, and output controls. |

### Layer ideas

Ideas only; none have been selected or implemented. Possible candidates: a navigation and editing layer, a numpad layer, or shortcuts for recurring application tasks. Record real usage before choosing a new layer.

## Credits and licensing

The shell and bottom derive from [AlexNly's case](https://github.com/AlexNly/zmk-config-sofle/tree/main/case). The Sofle/PandaKB PCB plan has its own [upstream MIT notice](case/sources/pcb/UPSTREAM-NOTICE.txt). See [licensing and provenance](docs/licensing.md): there is no confirmed license covering the whole repository.

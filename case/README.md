# Case files

Use these STL files, not the CAD inputs or upstream 3MFs. The left and right top shells are printed and validated. The user reports the V11 bottoms as good; see the [scope of each trial](../docs/design-and-status.md). The parts for the right side are exact X mirrors.

### Left-side models

These are rendered views of the printable meshes, not photographs of the assembled keyboard.

| Top shell, viewed from inside | Bottom, viewed from inside |
| --- | --- |
| ![Left top shell](../images/case/top-left.png) | ![Left bottom with its five wide screw columns](../images/case/bottom-left.png) |

### Printable parts

| Part | Left | Right |
| --- | --- | --- |
| Top shell — validated | [STL](left/top.stl) | [STL](right/top.stl) |
| Power slider — assembly trial pending | [STL](left/slider.stl) | [STL](right/slider.stl) |
| Bottom V11 — reported good | [STL](left/bottom.stl) | [STL](right/bottom.stl) |

## Test pieces

| Part | Left | Right |
| --- | --- | --- |
| USB corner, located by two switches | [STL](test-pieces/usb-corner-left.stl) | [STL](test-pieces/usb-corner-right.stl) |
| Wall coupon, isolated pocket geometry | [STL](test-pieces/wall-left.stl) | [STL](test-pieces/wall-right.stl) |
| M2 nut trial, three pocket sizes | [STL](test-pieces/nut-trial.stl) | — |

Do not clamp the USB corner down with screws. The nut trial has pockets of 4.1, 4.2, and 4.3 mm across flats, marked by one, two, and three notches. The user's nut only entered the 4.3 mm pocket, with some effort, and the V11 bottoms use that size. Print it first if your nuts, filament, or printer differ.

## Upstream base

The following are unchanged [AlexNly originals](https://github.com/AlexNly/zmk-config-sofle/tree/main/case), not current print files: [top V6](upstream/top.3mf), [bottom V6](upstream/bottom.3mf), and [tenting feet V6](upstream/tenting-feet.3mf). AlexNly's numbering is separate from this project's.

See [printing and assembly](../docs/printing-and-assembly.md) before printing, or [CAD sources](sources/README.md) to rebuild the parts.

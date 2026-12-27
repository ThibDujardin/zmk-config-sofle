# Case files

Use these STL files, not the CAD inputs or upstream 3MFs. The left and right top shells are printed and validated. The slider and bottom remain to be validated in the full assembly; the parts for the right side are exact X mirrors.

### Left-side models

These are FreeCAD views of the printable meshes, not photographs of the assembled keyboard.

| Top shell, viewed from inside | Bottom, viewed from inside |
| --- | --- |
| ![Left top shell](../images/case/top-left.png) | ![Left bottom and insert columns](../images/case/bottom-left.png) |

### Printable parts

| Part | Left | Right |
| --- | --- | --- |
| Top shell — validated | [STL](left/top.stl) | [STL](right/top.stl) |
| Power slider — assembly trial pending | [STL](left/slider.stl) | [STL](right/slider.stl) |
| Bottom — trial pending | [STL](left/bottom.stl) | [STL](right/bottom.stl) |

## Test pieces

| Part | Left | Right |
| --- | --- | --- |
| USB corner, located by two switches | [STL](test-pieces/usb-corner-left.stl) | [STL](test-pieces/usb-corner-right.stl) |
| Wall coupon, isolated pocket geometry | [STL](test-pieces/wall-left.stl) | [STL](test-pieces/wall-right.stl) |
| Heat-set insert practice piece | [STL](test-pieces/insert-practice.stl) | — |

Do not clamp the USB corner down with screws. The insert piece is a single column cut from the bottom; its geometry was checked by script only, without independent review or a physical trial.

## Upstream base

The following are unchanged [AlexNly originals](https://github.com/AlexNly/zmk-config-sofle/tree/main/case), not current print files: [top V6](upstream/top.3mf), [bottom V6](upstream/bottom.3mf), and [tenting feet V6](upstream/tenting-feet.3mf). AlexNly's numbering is separate from this project's.

See [printing and assembly](../docs/printing-and-assembly.md) before printing, or [CAD sources](sources/README.md) to rebuild the parts.

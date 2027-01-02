# Case dimensions

This is the dimensional reference for the V10 shell, V12 slider, and V11 bottom. All lengths are in millimeters. The [maker STEP](../case/sources/pcb/sofle-rgb-mx-20260424-pcb.step) was aligned in CAD to the shell (about 0.1 mm average agreement); that does not identify the user's PCB revision. Photo estimates are only accurate to about ±0.2 mm at best.

## Coordinate frame

Use the left half in assembly orientation, not the print STL orientation. X points toward the controller, Y outward on the USB side, and Z toward the keys. Right-hand geometry is the exact X mirror.

- Shell rim: `z = -18.4998`. Plate: `z = -1.5…1.5`. Wall: 3.0 thick at the slider.
- USB wall: `y = 62.5805 - 0.03979 × x`. Local `u = (x - 51.55) / cos(atan(-0.03979))` along the wall; `v` increases outward from the front face (`v = 0`, inner wall `v = -3`). Local Z is unchanged.

## PCB, switch, and USB

| Item | Value | Evidence |
| --- | --- | --- |
| PCB thickness and edge | 1.6 thick; edge at `v = -3.98`, leaving 0.98 behind the inner wall | Maker STEP. The frozen V12 CAD check approximates the edge as `v = -3.97`. |
| PCB vertical span | `z = -5.15…-3.5` | Model assumption with fully seated MX switches. |
| Rim to PCB underside | 13.35 modeled; about 13.5 ± 0.5 measured | Ruler on the lower shell rim; angle, foam, and switch seating can affect it. |
| Switch locating holes | Ø0.9 at `(50.19, 55.09)` and `(53.18, 54.97)`; setback 2.5 from the inner wall | Maker STEP. |
| Switch knob | Centers `x = 50.9 / 52.4`; width 1.35; `z = -2.85…-2.25`; travel 1.5 | Photo estimates; position and travel consistent with the maker plan. |
| Knob tip and body front | Tip `v ≈ -2.65`, checked from `-2.9` to `-2.0`; body front `v ≈ -4.15` | Deduced from typical switch geometry, not measured. |
| USB-C receptacle | Center `x = 51.8`, `z = 0.375`; mouth `v ≈ -2.95` | Photo estimate. V10 opening: 14.5 wide, floor at `z = -3.5`. |
| Cable envelope | 12.35 × 6.5 | Maximum envelope used for CAD checks; only the white braided Apple cable was tried on the corner. |
| Reset button | `x = 59.8…63.0`, `y = 11.7…19.8`, underside | CAD reference position. |

The V10 pocket has a 1.2 mm front web, shoulders above, and a sill below. The V12 slider back is at `v = -3.65`, and the finger fronts are at `v = -2.5`. If the knob tip extends beyond `v = -2.5`, a large plug could touch it. See the [slider section](../images/case/slider-section.png).

## V11 screw stack

- Screw centers `(x, y)`: `(-53.98, 31.67)`, `(-54.28, -6.60)`, `(48.49, -25.86)`, `(21.80, -4.07)`, `(21.82, 36.19)`. Nominal free hole: Ø2.3.
- Five columns: radius 7, top at `z = -7.7`, solid down to the floor.
- One 3 mm foam layer compresses to about 2.55 between each column and the nominal PCB underside, with 5.5 of column on each side of the screw.
- M2×20 from the plate top (`z = 1.5`) ends at `z = -18.5`, level with the underside. The user's available M2 lengths are 6, 8, 10, 12, 16, and 20.
- Hex nut pocket, open at the underside: 4.3 across flats, 2.4 deep. The nut is assumed to be the standard 4.0 across flats × 1.6 thick; it was not measured. In the printed trial it only entered the 4.3 pocket (not 4.1 or 4.2), with some effort. It sits 0.8 inside the underside, under 8.4 of plastic.
- A diode and a lead sit about 3.1 from the screw center at `(21.82, 36.19)`, above the wide column. Component height is assumed to be at most 1.9.

Clearance between a column and a 1.9 component, with the bottom flush:

| Rim to PCB underside | Clearance |
| --- | --- |
| 13.35 (modeled) | 0.65 |
| 13.0 | 0.30 |
| 12.7 | 0 |

See the [V11 bottom section](../images/case/bottom-section.png) and the [assembly instructions](printing-and-assembly.md).

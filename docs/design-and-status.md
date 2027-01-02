# Case design, evidence, and next steps

## Current status

| Part | Evidence | Still to check |
| --- | --- | --- |
| Top shells V10 | Both full shells have been printed and validated by the user. The left USB corner was also tested with two switches; its opening was centered on the port. | No further shell trial required for the current design. |
| Slider V12 | Left PLA slider reached ON and OFF on the same corner. The white braided Apple USB-C cable went fully in and charging worked. | PETG slider and fit in the full assembly. |
| Bottom V11 | Geometry checked and reviewed; no retaining tab. On 2 January 2027 the user reported the bottoms as good, without detailing each check, side, or material. | Long-term use. No measured PCB height or component clearance. |
| Right half | The parts are exact X mirrors. The user reports mirrored hardware and validated the printed top shell. | No separate report for the right slider. |
| M2 nut trial | Printed and tried by the user: the nut only enters the 4.3 mm pocket, with some effort. | Repeat with other nuts, filament, or printers. |

## Why these versions

- **V10 shell:** The V9 shell's 8.5 mm opening blocked the cable moulding, and the slider could lift off the knob. The receptacle sits near the **inner** wall face and does not retain the slider. V10 widens the opening to 14.5 mm and guides the slider with a front web, shoulders, and sill.
- **V12 slider:** V4 fingers were too short; V5 clips were hard to mount. V8 slid well as an isolated PETG print, but that did not validate the assembly. V10/V11 were based on the PCB being against the inner wall and would only take about 0.1 mm of the knob at the estimated depth. The maker plan instead shows a 0.98 mm gap; V12 moves the back and fingers inward. See the [V12 section](../images/case/slider-section.png).
- **V7 bottom:** V3.4 had a working reset window but was up to about 7 mm too small. V4 corrected the outline. V5 added a tab with the wrong PCB position. V6 kept the tab; its no-PCB retention depended on a margin comparable to the 0.21–0.34 mm bottom-to-shell clearance, and some prototypes blocked the insert pockets. The user chose to drop the tab. V7 starts from the V4 solid and adds low screw columns and foam to support the PCB near components.
- **V11 bottom:** The left V7 was printed in transparent PETG. It fitted the V10 shell flush, and an M2×20 screw reached level with the underside, but its 8 mm columns left no room for foam beside the screw, and contact was only felt with two stacked layers. The user then dropped the heat-set inserts in favor of M2 nuts and M2×20 screws. The same outline went through these steps:
  - V8: M2 nuts in 7.6 mm deep pockets, M2×16 screws. Not printed.
  - V9: pockets 2.4 mm deep, M2×20 screws. Not printed.
  - V10: columns widened from 8 to 14 mm and raised by 0.8 mm, so that a single 3 mm foam layer is enough. This leaves less clearance to components than V7; see [dimensions](dimensions.md#v11-screw-stack). Its nut trial showed that the 4.2 mm pocket was too tight.
  - V11: 4.3 mm pocket. Current version.
- **Retention limits:** The V11 layout, like V7, relies on the installed PCB to block the slider from escaping, not on switches alone to hold the PCB. The original no-tab random search at a 0.97 mm modeled PCB setback found about 0.40 mm of motion with the PCB present, below the escape threshold. That is supporting evidence, not proof.

Do not print V10/V11 sliders or V5–V10 project bottoms. They are superseded.

## CAD lessons

- Check a side section for depths and component clearance, not just the front view. The wall flares at the bottom and has a slight twist on the sides.
- Print a small trial piece with several pocket sizes before committing to a nut or insert fit. Compare removed volumes against expectations and keep a negative control that should fail.
- In FreeCAD, use `transformShape` for rigid placement. Avoid coincident faces and fusions with fuzzy tolerances that can produce an invalid solid. Verify exported meshes as well as CAD solids.
- `GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED` only means the model passed its checks under its assumptions.

## Next steps

1. Confirm the PETG slider on both sides in the full assembly. Recheck screw tightness, slider engagement, and component clearance after some real use.
2. Evaluate whether the 1.7 mm slider protrusion needs shortening to prevent accidental power-on in a bag. Treat any geometry change as a new version.
3. Gather firmware layer ideas during real use; no new layer has been chosen.

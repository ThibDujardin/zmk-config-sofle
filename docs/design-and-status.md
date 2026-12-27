# Case design, evidence, and next steps

## Current status

| Part | Evidence | Still to check |
| --- | --- | --- |
| Top shells V10 | Both full shells have been printed and validated by the user. The left USB corner was also tested with two switches; its opening was centered on the port. | No further shell trial required for the current design. |
| Slider V12 | Left PLA slider reached ON and OFF on the same corner. The white braided Apple USB-C cable went fully in and charging worked. | PETG slider and fit in the full assembly. |
| Bottom V7 | Geometry checked and reviewed; no retaining tab. | First print, inserts, battery and wire routing, and clearance during final screw tightening. |
| Right half | The parts are exact X mirrors. The user reports mirrored hardware and validated the printed top shell. | Right slider and bottom assembly remain to be checked. |
| V7 insert practice piece | One column from V7; geometry checked by script. | No separate review or print yet. |

## Why these versions

- **V10 shell:** The V9 shell's 8.5 mm opening blocked the cable moulding, and the slider could lift off the knob. The receptacle sits near the **inner** wall face and does not retain the slider. V10 widens the opening to 14.5 mm and guides the slider with a front web, shoulders, and sill.
- **V12 slider:** V4 fingers were too short; V5 clips were hard to mount. V8 slid well as an isolated PETG print, but that did not validate the assembly. V10/V11 were based on the PCB being against the inner wall and would only take about 0.1 mm of the knob at the estimated depth. The maker plan instead shows a 0.98 mm gap; V12 moves the back and fingers inward. See the [V12 section](../images/case/slider-section.png).
- **V7 bottom:** V3.4 had a working reset window but was up to about 7 mm too small. V4 corrected the outline. V5 added a tab with the wrong PCB position. V6 kept the tab; its no-PCB retention depended on a margin comparable to the 0.21–0.34 mm bottom-to-shell clearance, and some prototypes blocked the insert pockets. The user chose to drop the tab. V7 starts from the V4 solid and adds low screw columns and foam to support the PCB near components.
- **Retention limits:** The V7 layout relies on the installed PCB to block the slider from escaping, not on switches alone to hold the PCB. The original no-tab random search at a 0.97 mm modeled PCB setback found about 0.40 mm of motion with the PCB present, below the escape threshold. That is supporting evidence, not proof.

Do not print V10/V11 sliders or V5/V6 project bottoms. They are superseded.

## CAD lessons

- Check a side section for depths and component clearance, not just the front view. The wall flares at the bottom and has a slight twist on the sides.
- Keep insert pockets open to the top of the columns. Compare removed volumes against expectations and keep a negative control that should fail.
- In FreeCAD, use `transformShape` for rigid placement. Avoid coincident faces and fusions with fuzzy tolerances that can produce an invalid solid. Verify exported meshes as well as CAD solids.
- `GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED` only means the model passed its checks under its assumptions.

## Next steps

1. Print the left slider, insert practice piece, and bottom in PETG; assemble them with the validated top shell. Check switch seating and repeat the rim-to-PCB measurement near USB and at the middle if the slider or bottom binds.
2. Confirm slider engagement, USB seating and charging, and PCB/diode clearance with the bottom flush. Then print and check the right slider and bottom.
3. Evaluate whether the 1.7 mm slider protrusion needs shortening to prevent accidental power-on in a bag. Treat any geometry change as a new version.
4. Gather firmware layer ideas during real use; no new layer has been chosen.

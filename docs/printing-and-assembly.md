# Print and assemble V10 / V12 / V7

Use only the [current print files](../case/README.md). These Prusa CORE One settings for PrusaSlicer are recommendations, not validated PETG results.

## Print

- Use black Bambu Lab PETG. Dry the spool at 65 °C for about 8 hours. Use the Bambu PETG profile if available, otherwise Generic PETG; keep temperatures within the range on the spool.
- Use a textured or satin sheet. On smooth PEI, use a glue stick.
- Do not rotate the STL files. They are already print-oriented. Keep the profile's elephant foot compensation.

| Part | Layer height | Perimeters | Infill | Outer brim | Other |
| --- | --- | --- | --- | --- | --- |
| Shell, bottom, insert practice piece | 0.20 mm STRUCTURAL (0.15 mm for smoother sides) | 4 | 20% gyroid | 5 mm | No supports; aligned seam |
| Slider | 0.10 or 0.15 mm | 4 | 100% rectilinear | 3 mm | No supports; 30–40 mm/s external perimeters |

The two top shells have already been printed and validated. For the remaining parts, print the left slider, insert practice piece, then left bottom. Assemble and check the left half before printing the right slider and bottom. Do not mix up the left and right sliders.

## Assemble V7

1. Practice on the one-column insert piece first. With the PCB and batteries away, use a soldering iron at about 220–240 °C for PETG to seat the brass inserts flush with the column tops. Let them cool.
2. Put two layers of 6 mm wide, 3 mm thick adhesive foam on each column. Leave every screw hole open. The modeled compressed stack is about 3.35 mm.
3. Insert the V12 slider into the V10 shell from the inside. Fit the PCB and switches with the switch knob between the two slider fingers. Check that the switches are fully seated.
4. Put the batteries in place without pinching wires. Offer up the bottom, then insert the M2×16 screws from the top plate.
5. Tighten gently, a little on each screw, and **stop when the bottom is flush with the shell**. Forcing it can raise the bottom by about 0.85 mm and let a column touch a diode.
6. Check that the slider reaches both positions, the cable seats fully, charging works, and the bottom sits flush without interfering with components.

![Cross-section through a V7 screw column](../images/case/bottom-section.png)

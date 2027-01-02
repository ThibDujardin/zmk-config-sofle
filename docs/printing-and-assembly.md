# Print and assemble V10 / V12 / V11

Use only the [current print files](../case/README.md). These are the recommended PrusaSlicer settings for a Prusa CORE One; the exact settings used for each validated print were not recorded.

## Print

- Use PETG: black Bambu Lab for the shells; the bottoms can use another PETG, such as transparent. Dry the spool at 65 °C for about 8 hours. Use the Bambu PETG profile if available, otherwise Generic PETG; keep temperatures within the range on the spool.
- Use a textured or satin sheet. On smooth PEI, use a glue stick.
- Do not rotate the STL files. They are already print-oriented. Keep the profile's elephant foot compensation.

| Part | Layer height | Perimeters | Infill | Outer brim | Other |
| --- | --- | --- | --- | --- | --- |
| Shell | 0.20 mm STRUCTURAL (0.15 mm for smoother sides) | 4 | 20% gyroid | 5 mm | No supports; aligned seam |
| Bottom, nut trial | 0.20 mm STRUCTURAL | 4 | 20% gyroid | None | No supports; aligned seam; 0.2 mm elephant foot compensation |
| Slider | 0.10 or 0.15 mm | 4 | 100% rectilinear | 3 mm | No supports; 30–40 mm/s external perimeters |

Print the bottoms with 0.20 mm layers: the ceiling of each nut pocket is stepped for that height so that it bridges without supports. Print the nut trial first if your nuts, filament, or printer differ, and use the same settings for the bottom. Do not mix up the left and right sliders.

## Assemble V11

You need five M2×20 screws, five M2 hex nuts, and 3 mm adhesive foam per half. There are no heat-set inserts.

1. From the underside, line up each nut with its pocket and push it straight in until it seats. It should sit about 0.8 mm inside the underside. A tight fit is intended, so that the nut stays put during assembly. If it jams, warm it slightly instead of forcing it.
2. Insert the V12 slider into the V10 shell from the inside. Fit the PCB and switches with the switch knob between the two slider fingers. Check that the switches are fully seated.
3. Offer up the bottom without foam and without force. Check that no column touches a component.
4. Stick **one layer** of 6 mm wide, 3 mm thick foam on each column, one piece on each side of the screw hole. Keep it beside the diodes and sockets, not on top of them, and leave the hole open. Each side has 5.5 mm of seat: trim the strip or let it overhang outward, never over the hole. The modeled compressed thickness is 2.55 mm.
5. Put the batteries in place without pinching wires. Offer up the bottom, then insert the M2×20 screws from the top plate. Their tips end level with the underside.
6. Tighten gently, a little on each screw, and **stop when the bottom is flush with the shell**. Do not rely on the shell to stop it: beyond flush, a column can press on a component.
7. Check that the slider reaches both positions, the cable seats fully, and charging works.

![Cross-section through a V11 screw column](../images/case/bottom-section.png)

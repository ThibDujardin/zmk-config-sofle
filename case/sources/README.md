# Rebuild the current case

From the repository root, use Python 3.8+ and a FreeCAD console executable with NumPy and Matplotlib available to **its** Python. The reference environment is FreeCAD 26.3.0 on macOS. Set `FREECADCMD` to the executable if the runner does not find it.

```sh
python3 case/sources/lancer.py
```

The runner stages scripts and inputs in the ignored `case/sources/.build/` directory. It stops on a failed check and leaves logs there. A rerun replaces generated reports and meshes in that directory, never the tracked print files.

| Step | Inputs and outputs |
| --- | --- |
| [`build-slider.py`](build-slider.py) | Cuts the V10 shell from the [left base mesh](inputs/shell-base-left.stl), compares the solid with the [V10 reference](inputs/top-reference.brep), and exports the shell, wall coupons, and V12 sliders for both sides. Also exports the left assembly solids. |
| [`build-bottom.py`](build-bottom.py) | Reuses the V12 frame and shell solid and adds the columns to the [left base bottom](inputs/bottom-base-left.brep). Exports both V7 bottoms and the left bottom solid. |
| [`build-usb-corner.py`](build-usb-corner.py) | Uses the generated shell and slider solids to cut the switch-located USB corner and export both sides. |
| [`build-insert-practice.py`](build-insert-practice.py) | Uses the generated left V7 solid to cut the one-column insert practice piece. |
| [`_verification.py`](_verification.py) | Checks the generated left assembly solids and exports V12 surface samples for simulation. |

The base shell mesh is the uncut V3 left shell from the design project. The bottom BREP is the V4 solid before adding columns. These frozen inputs and the V10 regression solid are not current print files. The [maker PCB STEP](pcb/sofle-rgb-mx-20260424-pcb.step) and its [MIT notices](pcb/UPSTREAM-NOTICE.txt) are a measurement reference, not a build dependency or a confirmed match to the physical PCB.

The committed STL files are exact copies of the print handoff. Rebuilt files are geometry-checked; STL bytes can differ because of export headers or meshing.

## Slider retention simulation

After rebuilding, run these with a Python environment that has NumPy:

```sh
python3 case/sources/simulation_parallele.py --graines 64
python3 case/sources/simulation_parallele.py --graines 64 --sans-pcb
```

The first run models V7 without a tab and with the PCB in place. The second removes the PCB as an escape control. `TENU` means the sampled motion did not reach the escape threshold; `S ECHAPPE` means it did. This search is not proof of physical retention.

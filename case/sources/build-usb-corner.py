"""Test corner cut out of shell V10 (unchanged geometry): front wall with the USB opening, plate, two switch cut-outs and one screw hole.
Two switches plugged through it into the PCB place the wall exactly like the full shell. Printed plate down, as the shell."""
import FreeCAD as App, Part, Mesh, MeshPart
from pathlib import Path
R = Path(__file__).resolve().parent; bad = []
def ck(k, v, ok):
    print('CHECK', k, v, bool(ok), flush=True)
    if not ok: bad.append(k)
def rd(p): q = Part.Shape(); q.read(str(R/p)); return q
shell, cur = rd('v12_curseur_work/coque_gauche_v12.brep'), rd('v12_curseur_work/curseur_v12.brep')
X0, Y0 = 20.05, 14.7;      # other cut positions leave sliver triangles in the STL
zone = Part.makeBox(100, 100, 40, App.Vector(X0, Y0, -25)); g = shell.common(zone)
ck('solid', [g.isValid(), len(g.Solids), round(g.Volume, 1)], g.isValid() and len(g.Solids) == 1)
ck('nothing_added_to_shell_mm3', q := round(g.cut(shell).Volume, 4), q < .01)
near = Part.makeBox(45, 12, 20, App.Vector(25, 54, -18.5)); ck('front_wall_identical_mm3', q := round(shell.common(near).cut(g).Volume, 4), q < .01 and shell.common(near).Volume > 300)
ck('slider_free_mm3', q := round(g.common(cur).Volume, 4), q < 1e-3)
cuts = [w.BoundBox for w in g.slice(App.Vector(0, 0, 1), -.03)]; sw = [b for b in cuts if abs(b.XLength-14) < .1 and abs(b.YLength-14) < .1]; hole = [b for b in cuts if b.XLength < 4]
ck('two_switches_one_screw', [len(sw), len(hole)], len(sw) == 2 and len(hole) == 1)
q = g.copy(); q.rotate(App.Vector(), App.Vector(1, 0, 0), 180); q.translate(App.Vector(0, 0, -q.BoundBox.ZMin))
f = R/'Sofle_Gabarit_Coin_USB_Gauche_V10_ESSAI.stl'; m = MeshPart.meshFromShape(Shape=q, LinearDeflection=.01, AngularDeflection=.1); m.fixDegenerations(1e-9); m.write(str(f)); m = Mesh.Mesh(str(f)); b = m.BoundBox
bed = sum(t.Area for t in m.Facets if max(p[2] for p in t.Points) < b.ZMin+1e-4)
ck('stl', [m.isSolid(), m.hasSelfIntersections(), m.countComponents(), round(m.Volume-g.Volume, 2), 'bed mm2', round(bed), [round(v, 1) for v in (b.XLength, b.YLength, b.ZLength)]], m.isSolid() and not m.hasSelfIntersections() and m.countComponents() == 1 and abs(m.Volume-g.Volume) < 1 and bed > 400)
import struct      # right half: exact X mirror
d = f.read_bytes(); N, = struct.unpack_from('<I', d, 80); o = bytearray(b'Sofle USB corner V10 right - X mirror'.ljust(80, b'\0')+struct.pack('<I', N))
for i in range(N): t = struct.unpack_from('<12f', d, 84+50*i); c = lambda k: (-t[k], t[k+1], t[k+2]); o += struct.pack('<12fH', *c(0), *c(3), *c(9), *c(6), 0)
fr = R/'Sofle_Gabarit_Coin_USB_Droit_V10_ESSAI.stl'; fr.write_bytes(o); r = Mesh.Mesh(str(fr)); ck('mirror', [r.isSolid(), r.hasSelfIntersections(), round(r.Volume-m.Volume, 3)], r.isSolid() and not r.hasSelfIntersections() and abs(r.Volume-m.Volume) < .1 and abs(r.BoundBox.XMax+m.BoundBox.XMin) < 1e-4)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
T = np.array([[p for p in t.Points] for t in m.Facets]); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12
fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(projection='3d'); ax.add_collection3d(Poly3DCollection(T, facecolors=[(min(1, .45+.5*abs(x @ np.array([.3, -.5, .8]))),)*3 for x in n]))
ax.set(xlim=(b.XMin, b.XMax), ylim=(b.YMin, b.YMax), zlim=(0, 20)); ax.set_box_aspect((b.XLength, b.YLength, 20)); ax.view_init(40, -65); ax.set_axis_off(); fig.savefig(R/'gabarit_v10.png', dpi=90)
print('RESULT', 'NEEDS_FIXES' if bad else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED', bad)

"""Practice piece: one screw column cut out of bottom V7, unchanged, to try setting a heat-set insert and an M2 screw."""
import FreeCAD as App, Part, Mesh, MeshPart
from pathlib import Path
R = Path(__file__).resolve().parent; bad = []; v7 = Part.Shape(); v7.read(str(R/'fond_v7_work/fond_gauche_v7.brep')); X, Y = -53.979, 31.668
def ck(k, v, ok):
    print('CHECK', k, v, bool(ok), flush=True)
    if not ok: bad.append(k)
cyl = lambda r, z0, z1: Part.makeCylinder(r, z1-z0, App.Vector(X, Y, z0))
ck('insert_pocket_open_in_solid_mm3', [round(v7.common(Part.makeCylinder(1.55, 5.9, App.Vector(x, y, -13.45))).Volume, 4) for x, y in ((X, Y), (-54.279, -6.599), (48.494, -25.857), (21.804, -4.072), (21.822, 36.193))], all(v7.common(Part.makeCylinder(1.55, 5.9, App.Vector(x, y, -13.45))).Volume < 1e-3 for x, y in ((X, Y), (-54.279, -6.599), (48.494, -25.857), (21.804, -4.072), (21.822, 36.193))))
g = v7.common(cyl(7.53, -19, 0)); g = max(g.Solids, key=lambda s: s.Volume); ck('solid', [g.isValid(), round(g.Volume, 1), round(g.BoundBox.ZLength, 2)], g.isValid() and abs(g.BoundBox.ZLength-10) < .01)
q = g.copy(); q.translate(App.Vector(-X, -Y, -g.BoundBox.ZMin)); f = R/'Sofle_Essai_Insert_V7_ESSAI.stl'; m = MeshPart.meshFromShape(Shape=q, LinearDeflection=.02, AngularDeflection=.2); m.fixDegenerations(1e-9); m.write(str(f)); m = Mesh.Mesh(str(f))
ck('stl', [m.isSolid(), m.hasSelfIntersections(), m.countComponents(), round(m.Volume-g.Volume, 2), round(m.BoundBox.XLength, 1)], m.isSolid() and not m.hasSelfIntersections() and m.countComponents() == 1)
print('RESULT', 'NEEDS_FIXES' if bad else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED', bad)

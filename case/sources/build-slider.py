"""V12 = V11 with back and fingers moved inwards: the maker PCB plan puts the PCB edge 0.98 mm behind the inner wall face, not against it.
The shell is unchanged and exported as V10. Knob tip still NOT measured: swept from -2.9 to -2.0.
V11 = V10 (same shell) with the back of the slider extended downwards along the 45 deg pocket floor, so that the tab of bottom V5 holds it.
V10: opening wide enough for the USB-C cable moulding + a slider guided top and bottom.
Read on IMG_2138/2139: the receptacle mouth is at the INNER wall face (v about -2.95), not outside. So the moulding must enter the wall,
and nothing stopped the V9 slider from lifting. V11: base pushed in from the inside, straight, into a closed pocket; web in front, PCB edge behind,
shoulders above, window sill below. The back groove lets the knob pass when the PCB comes up from below.
u along the face, v outward (0 outer face, -3 inner face), z up. Slider printed back face down, shell upside down."""
import FreeCAD as App, Part, Mesh, MeshPart, math, json, hashlib, struct
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent; W = ROOT / 'v12_curseur_work'; W.mkdir(exist_ok=True); TOL = 1e-5; V0 = 1e-3
A0, A1, X0 = 62.5805, -0.03979, 51.55
th = math.atan(A1); t = App.Vector(math.cos(th), math.sin(th), 0); n = App.Vector(-math.sin(th), math.cos(th), 0); O = App.Vector(X0, A0 + A1*X0, 0)
M = App.Matrix(t.x, n.x, 0, O.x, t.y, n.y, 0, O.y, 0, 0, 1, 0, 0, 0, 0, 1)
def place(s): q = s.copy(); q.transformShape(M); return q      # rigid
def to_u(x): return (x - X0) / math.cos(th)
def box(u0, u1, v0, v1, z0, z1): return Part.makeBox(u1-u0, v1-v0, z1-z0, App.Vector(u0, v0, z0))
def prism(pts, u0, u1): p = [App.Vector(u0, v, z) for v, z in pts]; return Part.Face(Part.makePolygon(p + p[:1])).extrude(App.Vector(u1-u0, 0, 0))
def moved(s, u=0, v=0, z=0): q = s.copy(); q.translate(App.Vector(u, v, z)); return q

# hardware: PCB edge from the maker plan, switch body and knob tip deduced (MSK-12C02), the rest from photos (+-0.2 mm)
KNOB_X = (50.9, 52.4); KNOB_W = 1.35; KNOB_Z = (-2.85, -2.25); TIP = -2.65; TIPS = (-2.9, -2.65, -2.0); PCBV, BODYV = -3.97, -4.15; C = sum(map(to_u, KNOB_X))/2; P = to_u(51.8)
def knob(x, tip=TIP): return box(to_u(x)-KNOB_W/2, to_u(x)+KNOB_W/2, BODYV, tip, *KNOB_Z)
HW = {'interrupteur': box(to_u(48.9), to_u(55.0), BODYV-2.7, BODYV, -3.5, -2.05), 'PCB': box(-14, 14, -10, PCBV, -5.15, -3.5), 'port USB-C': box(P-4.47, P+4.47, -10, -2.95, -1.25, 2.0)}
MW, MH, ZC = 12.35, 6.5, .375                                    # largest cable moulding allowed by the USB-C specification, port axis height
def plug(v): return box(P-MW/2, P+MW/2, v, 15, ZC-MH/2, ZC+MH/2)

# shell cut
OPW, OPZ = 7.25, -3.5                                            # opening: half width, floor
WEB, ZT, PB = -1.2, -3.45, -7.65; PH, GH, TRAVEL, SIDE = 9.7, 3.6, 1.1, .3; PKH, WNH = PH+TRAVEL+SIDE, GH+TRAVEL+SIDE; WZ = -6.95
def cutter():
    c = prism([(WEB, ZT), (WEB, PB), (-4, PB-(WEB+4)), (-4, ZT)], C-PKH, C+PKH)      # pocket, 45 deg ceiling when printed upside down
    return c.fuse(box(C-WNH, C+WNH, -2, 1, WZ, OPZ+.5)).fuse(box(P-OPW, P+OPW, -3.2, 1, OPZ, 4)).removeSplitter()
# slider: every section only shrinks from the back face (bed) outwards
GAP, BACK, FRONT = 1.6, -3.65, -1.35; TOP, FTOP, FFRONT = -3.62, -2.3, -2.5; BOT, NB = -7.45, -6.8; OUT = 1.7
def slider(us=C, back=BACK, ffront=FFRONT):
    low = BOT-(FRONT-back)
    b = prism([(back, TOP), (FRONT, TOP), (FRONT, BOT), (back, low)], us-PH, us+PH).fuse(box(us-GH, us+GH, FRONT-.5, OUT, NB, TOP))
    b = b.fuse(box(us-GAP/2-2.2, us+GAP/2+2.2, back, ffront, TOP-.5, FTOP)).cut(box(us-GAP/2, us+GAP/2, back-1, -1.1, low-1, FTOP+1))
    for s in (-1, 1):                                            # lead-in for the knob from below
        b = b.cut(Part.Face(Part.makePolygon([App.Vector(us+s*GAP/2, back-1, low-.01), App.Vector(us+s*(GAP/2+.7), back-1, low-.01), App.Vector(us+s*GAP/2, back-1, low+.9), App.Vector(us+s*GAP/2, back-1, low-.01)])).extrude(App.Vector(0, -1.1-(back-1), 0)))
    for k in (-2.4, -.8, .8, 2.4): b = b.cut(prism([(OUT+.01, NB-1), (OUT-.5, NB-1), (OUT-.5, TOP+1), (OUT+.01, TOP+1)], us+k-.4, us+k+.4))
    return b.removeSplitter()

rep = {'checks': {}, 'failures': [], 'assumptions': ['PCB edge from the maker plan, client PCB revision not confirmed', 'knob tip and switch body deduced, not measured', 'knob, PCB height and USB position read on photos (+-0.2 mm)', 'cable moulding within the USB-C maximum 12.35 x 6.5 mm', 'right half assumed mirrored', 'nothing physically tried']}
def ck(k, val, ok):
    rep['checks'][k] = [val, bool(ok)]; print('CHECK', k, val, bool(ok), flush=True)
    if not ok: rep['failures'].append(k)
# ---- shell ----
src = ROOT/'inputs/shell-base-left.stl'; mesh = Mesh.Mesh(str(src)); sh = Part.Shape(); sh.makeShapeFromMesh(mesh.Topology, .001); shell = Part.makeSolid(sh).removeSplitter()
new = shell.cut(place(cutter()), TOL); ck('shell_valid', [new.isValid(), len(new.Solids), round(new.Volume, 2)], new.isValid() and len(new.Solids) == 1)
plain = box(C-14, C+12.6, -3, 0, -15.5, 1.5).cut(box(to_u(47.62), to_u(56.1), -4, 1, -4.4, 3)); wall = plain.cut(cutter()).removeSplitter()
ref = Part.Shape(); ref.read(str(ROOT/'inputs/top-reference.brep')); ck('shell_same_as_v10_mm3', q := [round(new.cut(ref).Volume, 4), round(ref.cut(new).Volume, 4)], max(q) < .01)
exp, got = plain.common(cutter()).Volume, shell.Volume-new.Volume; gone = shell.common(place(box(P-OPW, P+OPW, -3.2, -3.0, OPZ, 4)), TOL).Volume; ck('removed_expected_vs_real_mm3', [round(exp, 2), round(got, 2), 'behind wall', round(gone, 2)], abs(exp+gone-got) < 1)
core = place(box(C-13, C+12, -2.9, -.1, -15, 1.4)); a, b = place(wall).common(core), new.common(core, TOL)
ck('ideal_wall_vs_shell_mm3', q := [round(a.cut(new, TOL).Volume, 3), round(b.cut(place(wall), TOL).Volume, 3), round(b.Volume, 1)], q[0] < 1 and q[1] < 1 and q[2] > 300)
ck('cable_enters_real_shell_mm3', q := [round(new.common(place(plug(v)), TOL).Volume, 4) for v in (0, -1, -2, -2.95)], max(q) < V0)
ck('control_same_cable_in_old_shell_mm3', q := round(shell.common(place(plug(-2)), TOL).Volume, 1), q > 5)
ck('side_clearance_mm', q := [round(new.distToShape(place(plug(-2.95)))[0], 2), round(place(slider()).distToShape(new)[0], 3)], q[0] > .3)
# ---- slider ----
slack = (GAP-KNOB_W)/2; pos = {'lo': to_u(KNOB_X[0])-slack, 'mid': C, 'hi': to_u(KNOB_X[1])+slack, 'lo_max': C-TRAVEL, 'hi_max': C+TRAVEL}
def hit(s): return s.common(wall).Volume
ck('travel_margin_beyond_click_mm', q := round(TRAVEL-(to_u(KNOB_X[1])-to_u(KNOB_X[0]))/2+0-0, 3), q >= .3)
for p, us in pos.items():
    s = slider(us); ck(f'{p}_wall_mm3', q := [round(hit(s), 5), round(place(s).common(new, TOL).Volume, 4)], max(q) < V0)
    ck(f'{p}_gaps_mm', g := {k: round(s.distToShape(h)[0], 3) for k, h in HW.items()}, min(g.values()) >= .2)
    ck(f'{p}_cable_mm3_down_to_finger_front', q := s.common(plug(FFRONT)).Volume, q < V0)
    e = {}
    for nm, d in {'out': (0, .35, 0), 'up': (0, 0, .35), 'down': (0, 0, -.35)}.items(): e[nm] = round(hit(moved(s, *d)), 3)
    ck(f'{p}_blocked_mm3', e, min(e.values()) > .05); q = moved(s, v=-.45).common(HW['PCB']).Volume; ck(f'{p}_blocked_inward_by_pcb_after_0.45_mm3', round(q, 3), q > .05)
    tl = [round(moved(s, 0, 0, .35).common(wall.common(box(*r, -4, 1, -16, 2))).Volume, 3) for r in ((C-14, C), (C, C+13))]; ck(f'{p}_top_guided_both_sides_mm3', tl, min(tl) > .05)
def push(sl, x, sg, tip, dz=0.): k = moved(knob(x, tip), z=dz); return [round(sl.common(k).Volume, 5), round(moved(sl, u=sg*.1).common(k).Volume/.1, 3)]      # overlap at rest, contact area
for p, x, sg in (('lo', KNOB_X[0], -1), ('hi', KNOB_X[1], 1)):
    s = slider(pos[p]); q = {tp: push(s, x, sg, tp) for tp in TIPS}; ck(f'{p}_knob_contact_mm2_per_tip', q, all(a[0] < V0 and a[1] > .25 for a in q.values()))
    q = push(slider(pos[p], -2.75, -1.9), x, sg, TIP); ck(f'{p}_control_v11_slider_must_miss_knob_mm2', q, q[1] < .1)
    ck(f'{p}_pcb_rises_past_slider_mm3', q := max(s.common(moved(h, z=-k/4)).Volume for k in range(0, 41) for h in (HW['PCB'], HW['interrupteur'], *(knob(x, tp) for tp in TIPS))), q < V0)
    q = {dz: [push(s, x, sg, TIP, dz)[1], round(min(s.distToShape(moved(h, z=dz))[0] for h in HW.values()), 2)] for dz in (-.85, -.6, -.4, -.2, 0., .2, .3, .4, .5, .65)}
    ck(f'{p}_pcb_height_error_contact_mm2_and_gap_mm', q, all(a[0] > .25 and a[1] >= .15 for d, a in q.items() if -.85 <= d <= .2)); rep[f'{p}_height_errors_with_contact_above_0.25'] = [d for d, a in q.items() if a[0] > .25]
s = slider(); path = [hit(moved(s, v=-k/4)) for k in range(0, 25)]; ck('insert_straight_from_inside_mm3', max(path), max(path) < V0); q = max(place(moved(s, v=-k/2)).common(new, TOL).Volume for k in range(0, 21)); ck('insert_straight_real_shell_mm3', round(q, 4), q < V0)
# loosest pose in every tilt: surface points against wall + PCB + switch body
def surf(sh, h=.35):
    vs, fs = sh.tessellate(.01); L = [tuple(x) for x in vs]
    for a, b, c in fs:
        a, b, c = (np.array(vs[i]) for i in (a, b, c)); k = max(1, int(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/h)); L += [tuple(a+(b-a)*i/k+(c-a)*j/k) for i in range(k+1) for j in range(k+1-i)]
    return np.unique(np.round(L, 3), axis=0)
def inside(Q, e=.01, dv=0.):
    u, v, z = Q.T; op = (abs(u-P) < OPW+e) & (z > OPZ-e); old = (u > to_u(47.62)-e) & (u < to_u(56.1)+e) & (z > -4.4-e)
    pk = (abs(u-C) < PKH+e) & (v < WEB+e) & (z < ZT+e) & (z > np.minimum(PB, PB-(WEB-v))-e); wn = (abs(u-C) < WNH+e) & (z > WZ-e) & (z < OPZ+.5+e)
    bad = (v > -3+e) & (v < -e) & (z < 1.5-e) & ~(op | old | pk | wn)
    return (bad | ((v < PCBV-e+dv) & (z > -5.15+e) & (z < -3.5-e)) | ((u > to_u(48.9)) & (u < to_u(55)) & (v < BODYV-e+dv) & (z > -3.5) & (z < -2.05-e))).any()
S0 = surf(slider(), .5); ctr = np.array([C, -2.05, -5.3])
def rot(ax, a): c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]]) if ax == 'pitch' else np.array([[c,0,s],[0,1,0],[-s,0,c]]) if ax == 'roll' else np.array([[c,-s,0],[s,c,0],[0,0,1]])
def loosest(ax, dv=0.):
    best = 0; f = 9.
    for a in np.radians(np.arange(-20, 20.1, .5)):
        R = (S0-ctr) @ rot(ax, a).T + ctr
        for v in np.arange(-.6, .61, .1):
            for z in np.arange(-.6, .61, .1):
                Q = R+(0, v, z)
                if inside(Q, .02, dv): continue
                best = max(best, abs(math.degrees(a))); k = Q[(Q[:, 2] > KNOB_Z[0]) & (Q[:, 2] < KNOB_Z[1])]; f = min(f, min(TIPS)-k[:, 1].min() if len(k) else -1)
    return [round(best, 1), round(float(f), 2)]
ck('model_control_seated_free_and_shifted_blocked', q := [bool(inside(S0)), bool(inside(S0+(0, 0, .5))), bool(inside(S0+(0, .5, 0))), bool(inside(S0+(0, -.6, 0)))], q == [False, True, True, True])
lo = {k: loosest(k) for k in ('pitch', 'roll', 'yaw')}; ck('max_tilt_deg_and_min_knob_overlap_mm', lo, lo['roll'][0] <= 4 and min(x[1] for x in lo.values()) >= .2)
lo = {k: loosest(k, -.2) for k in ('pitch', 'roll', 'yaw')}; ck('same_if_pcb_0.2_further_in', lo, min(x[1] for x in lo.values()) >= .1)
ck('slider_solid', [s.isValid(), len(s.Solids), round(s.Volume, 1)], s.isValid() and len(s.Solids) == 1)
# ---- exports ----
def stl(shape, f, minbed=None, maxhang=None):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=.01, AngularDeflection=.1); m.fixDegenerations(1e-9); m.write(str(f)); m = Mesh.Mesh(str(f)); b = m.BoundBox
    bed = sum(q.Area for q in m.Facets if max(p[2] for p in q.Points) < b.ZMin+1e-4); hang = sum(q.Area for q in m.Facets if q.Normal.z < -.72 and min(p[2] for p in q.Points) > b.ZMin+.01)
    if maxhang: ck(f'overhang_{f.name}_mm2', round(hang, 1), hang < maxhang)
    ck(f'stl_{f.name}', [m.isSolid(), m.hasSelfIntersections(), m.countComponents(), round(m.Volume, 2), round(bed, 1), [round(x, 2) for x in (b.XLength, b.YLength, b.ZLength)]], m.isSolid() and not m.hasSelfIntersections() and m.countComponents() == 1 and abs(m.Volume-shape.Volume) < 1 and (minbed is None or bed > minbed))
def turn(s, a): q = s.copy(); q.rotate(App.Vector(), App.Vector(1, 0, 0), a); q.translate(App.Vector(0, 0, -q.BoundBox.ZMin)); return q
def mirror(L, R):
    d = L.read_bytes(); N, = struct.unpack_from('<I', d, 80); o = bytearray(b'Sofle V12 right - X mirror'.ljust(80, b'\0')+struct.pack('<I', N))
    for i in range(N): q = struct.unpack_from('<12f', d, 84+50*i); f = lambda k: (-q[k], q[k+1], q[k+2]); o += struct.pack('<12fH', *f(0), *f(3), *f(9), *f(6), 0)
    R.write_bytes(o); r, l = Mesh.Mesh(str(R)), Mesh.Mesh(str(L)); ck('mirror_'+R.name, [r.isSolid(), r.hasSelfIntersections(), round(r.Volume-l.Volume, 3)], r.isSolid() and not r.hasSelfIntersections() and abs(r.Volume-l.Volume) < .2 and abs(r.BoundBox.XMax+l.BoundBox.XMin) < 1e-4)
F = lambda x: ROOT/f'Sofle_{x}_V12_ESSAI.stl'
stl(turn(slider(), 90), F('Curseur_Gauche'), 60, 12); mirror(F('Curseur_Gauche'), F('Curseur_Droit'))
for name, solid, bed, hang in (('Coque', new, 5000, None), ('Eprouvette_Paroi', wall, 30, 20)):
    left = ROOT/f'Sofle_{name}_Gauche_V10_ESSAI.stl'
    right = ROOT/f'Sofle_{name}_Droite_V10_ESSAI.stl'
    stl(turn(solid, 180), left, bed, hang)
    mirror(left, right)
new.exportBrep(str(W/'coque_gauche_v12.brep')); place(slider(pos['lo'])).exportBrep(str(W/'curseur_v12.brep')); Part.Compound([place(x) for x in (knob(KNOB_X[0]), *HW.values())]).exportBrep(str(W/'maquette_pcb_usb_v12.brep')); place(plug(FFRONT)).exportBrep(str(W/'maquette_prise_v12.brep'))
fig, ax = plt.subplots(1, 2, figsize=(16, 8)); q = slider(pos['lo'])
def draw(a, sh, ori, at, i, col, lab, al=1, zo=1):
    for w in sh.slice(ori, at): p = [k.Point for k in w.OrderedVertexes]; a.fill([k[i] for k in p], [k[2] for k in p], color=col, alpha=al, label=lab, ec='k', lw=.6, zorder=zo); lab = None
uu = pos['lo']+GAP/2+.4; X = App.Vector(1, 0, 0)
draw(ax[0], wall, X, uu, 1, '.75', 'coque'); draw(ax[0], q, X, uu, 1, 'orange', 'curseur', 1, 2); draw(ax[0], plug(FFRONT), X, uu, 1, '#f4f4f4', 'bout du câble', 1, 0)
for (k, h), c in zip(HW.items(), ('.25', '#8aa35a', '#7fa8d0')): draw(ax[0], h, X, .1, 1, c, k)
draw(ax[0], knob(KNOB_X[0]), X, to_u(KNOB_X[0]), 1, 'red', 'téton', .7, 3); ax[0].set(xlim=(-7, 5), ylim=(-15.5, 4.5), aspect='equal', title='Coupe de côté', xlabel='intérieur <- -> extérieur (mm)'); ax[0].legend(loc='lower left', fontsize=8)
Y = App.Vector(0, 1, 0)
for sh, at, c, lab, al, zo in ((wall, -.5, '.75', 'coque (face)', 1, 2), (q, -3.2, 'orange', 'curseur, partie cachée', .45, 3), (q, 0, 'orange', 'curseur, bouton', 1, 4), (HW['port USB-C'], -3.5, '#7fa8d0', 'port USB-C', 1, 1), (knob(KNOB_X[0]), -3.2, 'red', 'téton', .8, 5)): draw(ax[1], sh, Y, at, 0, c, lab, al, zo)
r = plt.Rectangle((P-MW/2, ZC-MH/2), MW, MH, fill=False, ec='b', ls='--', lw=1.5, label='bout du câble', zorder=6); ax[1].add_patch(r); ax[1].invert_xaxis(); ax[1].set(ylim=(-15.5, 4.5), aspect='equal', title='Vue de face'); ax[1].legend(loc='lower left', fontsize=8)
fig.tight_layout(); fig.savefig(ROOT/'v12_coupe.png', dpi=75)
rep['status'] = 'NEEDS_FIXES' if rep['failures'] else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED'; rep['source_sha256'] = hashlib.sha256(src.read_bytes()).hexdigest(); rep['outputs'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(ROOT.glob('Sofle_*V12_ESSAI.stl'))}
(ROOT/'validation_curseur_v12.json').write_text(json.dumps(rep, indent=2)); print('RESULT', rep['status'], rep['failures'])

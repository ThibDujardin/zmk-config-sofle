"""Bottom V11 = V4 + 5 wide columns around the screws, no tab (the model relies on the PCB to retain the slider).
M2x20 screws from the plate side into M2 hex nuts pressed into pockets in the underside. No heat-set inserts.
Columns are 14 mm wide and stop 2.55 mm below the PCB, so that one 3 mm foam layer fits on each side of the screw.
Pocket 4.3 mm across flats: the only size of the printed trial piece (4.1 / 4.2 / 4.3) that the nut entered, with some effort."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent; s = (ROOT/'build-slider.py').read_text(encoding='utf-8'); exec(s[:s.index('# ---- shell ----')])      # frame, hardware, slider(), ck()
rep['assumptions'] = ['PCB underside at z -5.15 (user ruler: about 13.5 mm from the rim, expected 13.35)', 'parts under the PCB no taller than 1.9 mm near the screws', 'right half assumed mirrored', 'M2 nut 4.0 x 1.6 mm, not measured; enters the printed 4.3 pocket with effort (user trial)', 'these checks do not replace a physical trial']
rep['known_limits'] = {
    'V9_check_hard_column_to_parts_if_pcb_0.65_lower_mm': 'V9 had 0.80 with a limit of > 0.5; V11 has 0.00 and would FAIL it. Accepted only because one foam layer needs higher columns; needs a PCB height measure or a trial',
    'overtightening': 'plastic touches a 1.9 mm part after the bottom rises 0.65 (nominal PCB); the shell stops it only at about 0.85 (estimate, source not recorded). Stop when flush',
    'foam': 'margin above the tallest part went from > 1 (V9) to > 0.5. Put the strips beside diodes and sockets, not on them'}
def rd(p): q = Part.Shape(); q.read(str(ROOT/p)); return q
(ROOT/'fond_v11_work').mkdir(exist_ok=True); v4, shell = rd('inputs/bottom-base-left.brep'), rd('v12_curseur_work/coque_gauche_v12.brep'); ZR = v4.BoundBox.ZMax
PCBZ, PARTS, CT, RO, PLATE, SCREW = -5.15, 1.9, -7.7, 7.0, 1.5, 20.0; TIP_Z = PLATE-SCREW
BED = v4.BoundBox.ZMin; AF, NUT_AF, NUT_H, RB, LAY = 4.3, 4.0, 1.6, 1.15, .2; SEAT = BED+2.4      # pocket and nut across flats, nut thickness, free bore, layer height, nut seat (multiple of the layer height)
def cyl(x, y, r, z0, z1): return Part.makeCylinder(r, z1-z0, App.Vector(x, y, z0))
HOLES = [(w.BoundBox.Center.x, w.BoundBox.Center.y) for w in v4.slice(App.Vector(0, 0, 1), -18) if w.BoundBox.XLength < 4 and abs(w.BoundBox.XLength-w.BoundBox.YLength) < .1]; ck('five_screw_holes', len(HOLES), len(HOLES) == 5)
PR = [min(w.BoundBox.XLength for w in v4.slice(App.Vector(0, 0, 1), -14.5) if math.hypot(w.BoundBox.Center.x-x, w.BoundBox.Center.y-y) < .1)/2 for x, y in HOLES]
ck('foam_mm', q := {'free': 3.0, 'squeezed': round(PCBZ-CT, 2), 'squeezed if ruler 13.5': round(PCBZ+.15-CT, 2), 'left_above_tallest_part': round(PCBZ-CT-PARTS, 2)}, q['squeezed'] < 2.7 and q['squeezed if ruler 13.5'] < 2.8 and q['left_above_tallest_part'] > .5)
ck('bottom_may_rise_before_plastic_touches_parts_mm', q := round(PCBZ-PARTS-CT, 2), q > .5)      # the shell walls stop it only at about 0.85: do not overtighten
rep['known_limits']['hard_column_to_parts_mm'] = {k: round(PCBZ-d-PARTS-CT, 2) for k, d in (('nominal', 0), ('pcb 0.35 lower', .35), ('pcb 0.65 lower', .65))}
def hexa(x, y, af, z0, z1): return Part.Face(Part.makePolygon([App.Vector(x+af/math.sqrt(3)*math.cos(math.radians(60*k)), y+af/math.sqrt(3)*math.sin(math.radians(60*k)), z0) for k in range(7)])).extrude(App.Vector(0, 0, z1-z0))
def sq(x, y, a, b, z0, z1): return Part.makeBox(2*a, 2*b, z1-z0, App.Vector(x-a, y-b, z0))
def cutter_of(x, y, af=AF):      # hexagon, then a slot, then a square, then the round bore: each ceiling only needs straight bridges
    c = hexa(x, y, af, BED-1, SEAT).fuse(hexa(x, y, af, SEAT-.1, SEAT+LAY).common(sq(x, y, 5, RB, SEAT-.2, SEAT+1))); return c.fuse(sq(x, y, RB, RB, SEAT, SEAT+2*LAY)).fuse(cyl(x, y, RB, SEAT, CT+1))
def build():
    new = v4
    for (x, y), pr in zip(HOLES, PR): new = new.fuse(cyl(x, y, RO, BED+.5, CT).fuse(cyl(x, y, pr+.3, BED, ZR-.3)).removeSplitter()).cut(cutter_of(x, y))
    r = new.removeSplitter(); return r if r.isValid() and abs(r.Volume-new.Volume) < .01 else new
def stl(shape, f):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=.01, AngularDeflection=.1); m.fixDegenerations(1e-9); m.write(str(f)); m = Mesh.Mesh(str(f)); b = m.BoundBox
    ck('stl_'+f.name, q := [m.isSolid(), m.hasSelfIntersections(), m.countComponents(), round(m.Volume-shape.Volume, 1), [round(x, 1) for x in (b.XLength, b.YLength, b.ZLength)]], q[0] and not q[1] and q[2] == 1 and abs(q[3]) < 5)
def mirror(L, R):
    d = L.read_bytes(); N, = struct.unpack_from('<I', d, 80); o = bytearray(b'Sofle bottom V11 right - X mirror'.ljust(80, b'\0')+struct.pack('<I', N))
    for i in range(N): q = struct.unpack_from('<12f', d, 84+50*i); f = lambda k: (-q[k], q[k+1], q[k+2]); o += struct.pack('<12fH', *f(0), *f(3), *f(9), *f(6), 0)
    R.write_bytes(o); r, l = Mesh.Mesh(str(R)), Mesh.Mesh(str(L)); ck('mirror_'+R.name, q := [r.isSolid(), r.hasSelfIntersections(), round(r.Volume-l.Volume, 3)], q[0] and not q[1] and abs(q[2]) < .5 and abs(r.BoundBox.XMax+l.BoundBox.XMin) < 1e-4)
out, made = [], {}
for kind in ('V11',):
    new = made[kind] = build(); H = [(x, y) for x, y in HOLES]; ring = lambda x, y, r0, r1, z0, z1: cyl(x, y, r1, z0, z1).cut(cyl(x, y, r0, z0-1, z1+1))
    exp = sum(cyl(x, y, RO, BED, CT).cut(v4).cut(cutter_of(x, y)).Volume-cyl(x, y, RO, BED, CT).common(v4).common(cutter_of(x, y)).Volume for x, y in H)      # columns where V4 was empty - new cuts in V4
    ck('solid_added_vs_expected_mm3', q := [new.isValid(), len(new.Solids), round(new.Volume-v4.Volume, 2), round(exp, 2)], q[0] and q[1] == 1 and abs(q[2]-q[3]) < 3)
    lost = v4.cut(new); ck('v4_kept_outside_nut_pockets_mm3', q := [round(lost.cut(Part.Compound([hexa(x, y, AF+.002, BED-1, SEAT+2*LAY+.001) for x, y in H])).Volume, 4), 'removed for the pockets', round(lost.Volume, 1)], q[0] < .01)
    ck('only_columns_above_rim_mm3', q := round(new.common(Part.makeBox(300, 300, 20, App.Vector(-150, -150, ZR+.01))).cut(Part.Compound([cyl(x, y, RO+.001, ZR, CT+.001) for x, y in H])).Volume, 4), q < .01)
    ck('plastic_over_nut_full_ratio', q := [round(new.common(ring(x, y, RB+.02, RO, SEAT+2*LAY+.01, CT)).Volume/ring(x, y, RB+.02, RO, SEAT+2*LAY+.01, CT).Volume, 3) for x, y in H]+['thickness', round(CT-SEAT, 2)], min(q[:5]) > .99 and q[-1] >= 2)
    bat = Part.makeBox(40, 75, 3.5, App.Vector(-45, -32.5, BED+1.5)); ck('battery_space_mm', q := [round(new.common(moved(bat, z=.01)).Volume, 3), round(min(cyl(x, y, RO, BED, CT).distToShape(bat)[0] for x, y in H), 2)], q[0] < .01 and q[1] > 1.5)
    ck('foam_seat_each_side_mm', q := round(RO-1.5, 2), q >= 5); ck('column_to_shell_mm', q := round(min(cyl(x, y, RO, ZR, CT).distToShape(place(box(C-14, C+12.6, -3, 0, -15.5, 1.5)))[0] for x, y in H), 1), q > 2)
    r = 1.05; ck('screw_path_free_mm3', q := [round(new.common(cyl(x, y, r, -19, CT+1)).Volume, 4) for x, y in H], max(q) < V0)
    nut = lambda x, y, a=0: (lambda h: (h.rotate(App.Vector(x, y, 0), App.Vector(0, 0, 1), a), h)[1])(hexa(x, y, NUT_AF, SEAT-NUT_H, SEAT-.001))
    ck('nut_enters_from_below_mm3', q := max(round(new.common(moved(nut(x, y), z=-d)).Volume, 4) for x, y in H for d in (0, .5, 1, 2, 3)), q < V0)
    ck('control_nut_cannot_turn_mm3', q := min(round(new.common(nut(x, y, 30)).Volume, 3) for x, y in H), q > .1); ck('control_nut_cannot_pull_through_mm3', q := min(round(new.common(moved(nut(x, y), z=.5)).Volume, 2) for x, y in H), q > 2)
    ck('solid_around_pocket_ratio', q := [round(new.common(ring(x, y, AF/math.sqrt(3)+.05, RO, BED, SEAT+1)).Volume/ring(x, y, AF/math.sqrt(3)+.05, RO, BED, SEAT+1).Volume, 3) for x, y in H], min(q) > .99)
    ck('M2x20_mm', q := {'past the nut': round(SEAT-NUT_H-TIP_Z, 2), 'tip above underside': round(TIP_Z-BED, 2), 'sticks out if bottom rises 0.5': round(BED+.5-TIP_Z, 2), 'nut inside underside': round(SEAT-NUT_H-BED, 2)}, q['past the nut'] >= .6 and abs(q['tip above underside']) < .05 and q['nut inside underside'] > .5)
    ck('goes_in_from_below_shell_mm3', q := max(round(moved(new, z=-k).common(shell).Volume, 4) for k in (0, .5, 1, 2, 4, 6, 9, 12)), q < V0)
    ck('gap_to_slider_over_travel_mm', q := round(min(new.distToShape(place(slider(u)))[0] for u in (C-TRAVEL, C, C+TRAVEL)), 2), q > .5)
    A, B = ROOT/f'Sofle_Fond_Gauche_V11_ESSAI.stl', ROOT/f'Sofle_Fond_Droit_V11_ESSAI.stl'; stl(new, A); mirror(A, B); out += [A, B]; new.exportBrep(str(ROOT/f'fond_v11_work/fond_gauche_v11.brep'))
fig, axs = plt.subplots(1, 1, figsize=(9, 8)); axs = [axs]; x0, y0 = HOLES[0]; Y = App.Vector(0, 1, 0)
for ax, kind in zip(axs, made):
    def dr(sh, c, lab):
        for w in sh.slice(Y, y0):
            p = [k.Point for k in w.OrderedVertexes]
            if len(p) > 2 and min(abs(k.x-x0) for k in p) < 14: ax.fill([k.x-x0 for k in p], [k.z for k in p], color=c, ec='k', lw=.6, label=lab); lab = None
    slab = lambda z0, z1, h: Part.makeBox(24, 10, z1-z0, App.Vector(x0-12, y0-5, z0)).cut(cyl(x0, y0, h, z0-1, z1+1))
    dr(made[kind], '#6fa8dc', 'bottom V11'); dr(ring(x0, y0, 1.2, RO, CT, PCBZ), '#f2d06b', '3 mm foam, one layer'); dr(slab(PCBZ, -3.5, 2.05), '#8aa35a', 'PCB'); dr(slab(-1.5, 1.5, 1.1), '.75', 'top plate')
    dr(hexa(x0, y0, NUT_AF, SEAT-NUT_H, SEAT).cut(cyl(x0, y0, 1.0, -19, 0)), '#c9932b', 'M2 nut')
    dr(cyl(x0, y0, 1.0, TIP_Z, PLATE).fuse(cyl(x0, y0, 1.9, PLATE, PLATE+1.6)).removeSplitter(), '#555555', 'M2x20 screw'); ax.set(xlim=(-11, 11), ylim=(-19, 4), aspect='equal', title='Bottom V11: section at a screw'); ax.legend(loc='lower right', fontsize=8)
fig.tight_layout(); fig.savefig(ROOT/'v11_fond_coupe.png', dpi=75)
rep['status'] = 'NEEDS_FIXES' if rep['failures'] else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED'; rep['outputs'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out}
(ROOT/'validation_fond_v11.json').write_text(json.dumps(rep, indent=2)); print('RESULT', rep['status'], rep['failures'])

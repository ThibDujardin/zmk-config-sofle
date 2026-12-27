"""Bottom V7 = V4 + 5 low columns around the screws, no tab (the model relies on the PCB to retain the slider).
Columns stop 3.35 mm below the PCB; two layers of the 3 mm foam squeezed in between carry the PCB and swallow the parts soldered near the screws (IMG_2152).
Screws go in from the plate side: M2x16, into heat-set inserts at the column tops (user: brass M2, 4 mm long, 3.5 mm outer diameter)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent; s = (ROOT/'build-slider.py').read_text(encoding='utf-8'); exec(s[:s.index('# ---- shell ----')])      # frame, hardware, slider(), ck()
rep['assumptions'] = ['PCB underside at z -5.15 (user ruler: about 13.5 mm from the rim, expected 13.35)', 'parts under the PCB no taller than 1.9 mm near the screws', 'right half assumed mirrored', 'nothing physically tried']
def rd(p): q = Part.Shape(); q.read(str(ROOT/p)); return q
(ROOT/'fond_v7_work').mkdir(exist_ok=True); v4, shell = rd('inputs/bottom-base-left.brep'), rd('v12_curseur_work/coque_gauche_v12.brep'); ZR = v4.BoundBox.ZMax
PCBZ, PARTS, CT, RO, PLATE, SCREW = -5.15, 1.9, -8.5, 4.0, 1.5, 16.0; TIP_Z = PLATE-SCREW; THROAT = -16.45      # below THROAT the V4 hole (2.2 then 2.3) is kept
RP, DP, RB, INS = 1.6, 5.0, 1.15, 4.0      # insert pocket radius (as V4) and depth (1 mm spare for melted plastic), free bore, insert length
def cyl(x, y, r, z0, z1): return Part.makeCylinder(r, z1-z0, App.Vector(x, y, z0))
HOLES = [(w.BoundBox.Center.x, w.BoundBox.Center.y) for w in v4.slice(App.Vector(0, 0, 1), -18) if w.BoundBox.XLength < 4 and abs(w.BoundBox.XLength-w.BoundBox.YLength) < .1]; ck('five_screw_holes', len(HOLES), len(HOLES) == 5)
PR = [min(w.BoundBox.XLength for w in v4.slice(App.Vector(0, 0, 1), -14.5) if math.hypot(w.BoundBox.Center.x-x, w.BoundBox.Center.y-y) < .1)/2 for x, y in HOLES]
ck('foam_mm', q := {'free': 6.0, 'squeezed': round(PCBZ-CT, 2), 'left_above_tallest_part': round(PCBZ-CT-PARTS, 2)}, 3 < q['squeezed'] < 4 and q['left_above_tallest_part'] > 1)
ck('hard_column_to_parts_if_pcb_0.65_lower_mm', q := round(PCBZ-.65-PARTS-CT, 2), q > .5)
def cutter_of(x, y): return cyl(x, y, RB, THROAT, CT+1).fuse(cyl(x, y, RP, CT-DP, CT+1))
def build():
    new = v4
    for (x, y), pr in zip(HOLES, PR): new = new.fuse(cyl(x, y, RO, ZR-.5, CT).fuse(cyl(x, y, pr+.3, -16.6, ZR-.3)).cut(cyl(x, y, RB, -17, THROAT)).removeSplitter()).cut(cutter_of(x, y))
    r = new.removeSplitter(); return r if r.isValid() and abs(r.Volume-new.Volume) < .01 else new
def stl(shape, f):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=.02, AngularDeflection=.2); m.fixDegenerations(1e-9); m.write(str(f)); m = Mesh.Mesh(str(f)); b = m.BoundBox
    ck('stl_'+f.name, q := [m.isSolid(), m.hasSelfIntersections(), m.countComponents(), round(m.Volume-shape.Volume, 1), [round(x, 1) for x in (b.XLength, b.YLength, b.ZLength)]], q[0] and not q[1] and q[2] == 1 and abs(q[3]) < 5)
def mirror(L, R):
    d = L.read_bytes(); N, = struct.unpack_from('<I', d, 80); o = bytearray(b'Sofle bottom V7 right - X mirror'.ljust(80, b'\0')+struct.pack('<I', N))
    for i in range(N): q = struct.unpack_from('<12f', d, 84+50*i); f = lambda k: (-q[k], q[k+1], q[k+2]); o += struct.pack('<12fH', *f(0), *f(3), *f(9), *f(6), 0)
    R.write_bytes(o); r, l = Mesh.Mesh(str(R)), Mesh.Mesh(str(L)); ck('mirror_'+R.name, q := [r.isSolid(), r.hasSelfIntersections(), round(r.Volume-l.Volume, 3)], q[0] and not q[1] and abs(q[2]) < .5 and abs(r.BoundBox.XMax+l.BoundBox.XMin) < 1e-4)
out, made = [], {}
for kind in ('V7',):
    new = made[kind] = build(); H = [(x, y) for x, y in HOLES]; ring = lambda x, y, r0, r1, z0, z1: cyl(x, y, r1, z0, z1).cut(cyl(x, y, r0, z0-1, z1+1))
    bore = lambda: math.pi*(RB**2*((CT-DP)-THROAT)+RP**2*DP)
    exp = sum(math.pi*(RO**2*(CT-ZR)+pr**2*(ZR+16.5))-bore() for pr in PR)     # columns + V4 pockets filled - new bores
    ck('solid_added_vs_expected_mm3', q := [new.isValid(), len(new.Solids), round(new.Volume-v4.Volume, 2), round(exp, 2)], q[0] and q[1] == 1 and abs(q[2]-q[3]) < 3)
    lost = v4.cut(new); ck('v4_kept_outside_insert_pockets_mm3', q := [round(lost.cut(Part.Compound([cyl(x, y, RP+.001, CT-DP-.001, CT) for x, y in H])).Volume, 4), 'pockets brought to 3.2 mm', round(lost.Volume, 3)], q[0] < .01 and q[2] < .6)
    ck('only_columns_above_rim_mm3', q := round(new.common(Part.makeBox(300, 300, 20, App.Vector(-150, -150, ZR+.01))).cut(Part.Compound([cyl(x, y, RO+.001, ZR, CT+.001) for x, y in H])).Volume, 4), q < .01)
    ck('column_full_ratio', q := [round(new.common(ring(x, y, RP+.05, RO, ZR-.4, CT)).Volume/ring(x, y, RP+.05, RO, ZR-.4, CT).Volume, 3) for x, y in H], min(q) > .99)
    r = 1.05; ck('screw_path_free_mm3', q := [round(new.common(cyl(x, y, r, -19, CT+1)).Volume, 4) for x, y in H], max(q) < V0)
    bite = min(INS, CT-TIP_Z); ck('insert_fits_pocket_mm', q := {'depth spare': DP-INS, 'interference on 3.5 mm insert': round(3.5-2*RP, 2), 'wall around pocket': RO-RP}, q['depth spare'] >= .5 and .1 < q['interference on 3.5 mm insert'] < .5 and q['wall around pocket'] >= 2); ck('M2x16_thread_engaged_mm', q := [round(bite, 2), 'tip z', TIP_Z, 'free below tip if bottom rises 1 mm', round(TIP_Z-1-THROAT, 2)], q[0] >= 3 and q[-1] > .5)
    ck('goes_in_from_below_shell_mm3', q := max(round(moved(new, z=-k).common(shell).Volume, 4) for k in (0, .5, 1, 2, 4, 6, 9, 12)), q < V0)
    ck('gap_to_slider_over_travel_mm', q := round(min(new.distToShape(place(slider(u)))[0] for u in (C-TRAVEL, C, C+TRAVEL)), 2), q > .5)
    A, B = ROOT/f'Sofle_Fond_Gauche_V7_ESSAI.stl', ROOT/f'Sofle_Fond_Droit_V7_ESSAI.stl'; stl(new, A); mirror(A, B); out += [A, B]; new.exportBrep(str(ROOT/f'fond_v7_work/fond_gauche_v7.brep'))
fig, axs = plt.subplots(1, 1, figsize=(9, 8)); axs = [axs]; x0, y0 = HOLES[0]; Y = App.Vector(0, 1, 0)
for ax, kind in zip(axs, made):
    def dr(sh, c, lab):
        for w in sh.slice(Y, y0):
            p = [k.Point for k in w.OrderedVertexes]
            if len(p) > 2 and min(abs(k.x-x0) for k in p) < 14: ax.fill([k.x-x0 for k in p], [k.z for k in p], color=c, ec='k', lw=.6, label=lab); lab = None
    slab = lambda z0, z1, h: Part.makeBox(24, 10, z1-z0, App.Vector(x0-12, y0-5, z0)).cut(cyl(x0, y0, h, z0-1, z1+1))
    dr(made[kind], '#6fa8dc', 'fond V7'); dr(ring(x0, y0, 1.2, RO, CT, PCBZ), '#f2d06b', 'mousse 2 x 3 mm écrasée'); dr(slab(PCBZ, -3.5, 2.05), '#8aa35a', 'PCB'); dr(slab(-1.5, 1.5, 1.1), '.75', 'plaque de la coque')
    dr(ring(x0, y0, 1.0, RP, CT-INS, CT), '#c9932b', 'insert')
    dr(cyl(x0, y0, 1.0, TIP_Z, PLATE).fuse(cyl(x0, y0, 1.9, PLATE, PLATE+1.6)).removeSplitter(), '#555555', 'vis M2x16'); ax.set(xlim=(-11, 11), ylim=(-19, 4), aspect='equal', title='Fond V7 : coupe à une vis'); ax.legend(loc='lower right', fontsize=8)
fig.tight_layout(); fig.savefig(ROOT/'v7_fond_coupe.png', dpi=75)
rep['status'] = 'NEEDS_FIXES' if rep['failures'] else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED'; rep['outputs'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out}
(ROOT/'validation_fond_v7.json').write_text(json.dumps(rep, indent=2)); print('RESULT', rep['status'], rep['failures'])

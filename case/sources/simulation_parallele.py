#!/usr/bin/env python3
"""Can the slider escape? 6-DoF random walk, one process per CPU core. Needs numpy only (the Python shipped with FreeCAD works too).
Obstacles: shell wall, bottom tab, PCB edge. It is a random search: "held" is strong evidence, not a proof.
Run lancer.py first to generate the V12 slider points. The default models V11
without a retaining tab. Run again with --sans-pcb as an escape control."""
import argparse, os, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
DIR = {'dehors': (0, 1, 0), 'dedans': (0, -1, 0), 'haut': (0, 0, 1), 'bas': (0, 0, -1), 'dedans_haut': (0, -.7, .7), 'dedans_bas': (0, -.7, -.7)}
def job(a):
    z, name, d, seed, o = a; k = dict(np.load(z)); S = k.pop('S'); g = {n: float(v) for n, v in k.items() if n != 'OLD'}; old = k['OLD']; d = np.array(d, float); c0 = S.mean(0); e = .01; C = g['C']
    def hit(Q):
        u, v, w = Q.T; op = (abs(u-g['P']) < g['OPW']+e) & (w > g['OPZ']-e); od = (u > old[0]-e) & (u < old[1]+e) & (w > -4.4-e)
        pk = (abs(u-C) < g['PKH']+e) & (v < g['WEB']+e) & (w < g['ZT']+e) & (w > np.minimum(g['PB'], g['PB']-(g['WEB']-v))-e); wn = (abs(u-C) < g['WNH']+e) & (w > g['WZ']-e) & (w < g['OPZ']+.5+e)
        bad = (v > -3+e) & (v < -e) & (w < 1.5-e) & ~(op | od | pk | wn)
        if o['tab']: bad |= (abs(u-C) < 5.5) & (v < o['vf']-e) & (w < o['top']-e) & (w+v < o['top']+o['vf']-o['ch']-e)
        if o['pcb'] is not None: bad |= (v < -3-o['pcb']-e) & (w > -5.15+o['dz']) & (w < -3.5+o['dz'])
        return bad.any()
    def T(q):
        cx, cy, cz = np.cos(q[3:]); sx, sy, sz = np.sin(q[3:]); R = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]) @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @ np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); return (S-c0) @ R.T + c0 + q[:3]
    r = np.random.default_rng(seed); q = np.zeros(6); q[0] = (-1.1, 0., 1.1)[seed % 3]; q0 = q.copy(); top = q; best = 0.; L = np.array([.12, .12, .12, .03, .03, .03])
    if hit(T(q)): return name, float('nan')            # start position already collides: wrong parameters
    for i in range(o['n']):
        n = q + r.normal(size=6)*L*r.choice([.15, .5, 1.5]); n[:3] += d*.02
        if abs(n[3:]).max() > 1.2 or hit(T(n)): continue
        q = n; m = float((T(q).mean(0)-T(q0).mean(0)) @ d)
        if m > best: best, top = m, q.copy()
        if best > 4: break
        if i % 3000 == 2999 and r.random() < .6: q = top.copy()
    return name, best
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--points', type=Path, default=Path(__file__).resolve().parent/'.build/v12_curseur_work/points_curseur.npz'); p.add_argument('--pcb', type=float, default=.98, help='gap PCB edge to inner wall, mm'); p.add_argument('--pcb-dz', type=float, default=0.); p.add_argument('--sans-pcb', action='store_true')
    p.add_argument('--languette', type=float, help='enable a tab at this front-face v'); p.add_argument('--haut', type=float, default=-5.95, help='z of the tab top'); p.add_argument('--chanfrein', type=float, default=0., help='45 deg chamfer on the top front edge of the tab, mm'); p.add_argument('--graines', type=int, default=24); p.add_argument('--pas', type=int, default=25000); p.add_argument('--coeurs', type=int, default=os.cpu_count() or 1)
    a = p.parse_args()
    if not a.points.is_file():
        p.error('slider points missing; run lancer.py first or pass --points')
    a.coeurs = min(a.coeurs, 61) if os.name == 'nt' else a.coeurs; o = {'tab': a.languette is not None, 'vf': a.languette, 'top': a.haut, 'ch': a.chanfrein, 'pcb': None if a.sans_pcb else a.pcb, 'dz': a.pcb_dz, 'n': a.pas}; t = time.time(); res = {}
    with ProcessPoolExecutor(a.coeurs) as x:
        for n, m in x.map(job, [(a.points, n, d, s, o) for n, d in DIR.items() for s in range(a.graines)]): res.setdefault(n, []).append(m)
    out = {n: round(max(v) if not np.isnan(v).any() else float('nan'), 2) for n, v in res.items()}; w = max(out.values()) if not np.isnan(list(out.values())).any() else float('nan')
    print(o); print(out); print('RESULT', 'PARAMETRES INVALIDES' if np.isnan(w) else 'TENU' if w < 1.6 else 'S ECHAPPE', f'{w:.2f} mm', f'{time.time()-t:.0f} s, {a.coeurs} coeurs')

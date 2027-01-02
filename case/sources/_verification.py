"""Check current assembly solids and export the slider points for simulation."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent; s = (ROOT/'build-slider.py').read_text(encoding='utf-8')
exec(s[:s.index('# ---- shell ----')] + s[s.index('def surf('):s.index('S0 = surf(')])
def rd(p): q = Part.Shape(); q.read(str(ROOT/p)); return q
A, B, D = rd('v12_curseur_work/coque_gauche_v12.brep'), rd('v12_curseur_work/curseur_v12.brep'), rd('fond_v11_work/fond_gauche_v11.brep')
ok = all(q.isValid() and len(q.Solids) == 1 for q in (A, B, D)) and A.common(B).Volume < 1e-3 and D.common(A).Volume < 1e-3 and place(moved(slider(), v=.5)).common(A).Volume > 3
np.savez(ROOT/'v12_curseur_work/points_curseur.npz', S=surf(slider(), .45), C=C, P=P, PKH=PKH, WNH=WNH, WEB=WEB, ZT=ZT, PB=PB, WZ=WZ, OPW=OPW, OPZ=OPZ, OLD=np.array([to_u(47.62), to_u(56.1)]))
print('RESULT', 'OK' if ok else 'NEEDS_FIXES', [round(q.Volume, 1) for q in (A, B, D)])

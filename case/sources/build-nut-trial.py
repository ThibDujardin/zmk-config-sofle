"""Nut trial piece: three columns with the bottom V11 pocket at 4.1 / 4.2 / 4.3 mm across flats, marked by 1 / 2 / 3 notches."""
from pathlib import Path
s = (Path(__file__).resolve().parent/'build-bottom.py').read_text(encoding='utf-8'); exec(s[:s.index('def build():')] + s[s.index('def stl('):s.index('def mirror(')])      # dimensions, cutter_of(), stl(), ck()
c = Part.makeBox(39, 13, ZR-BED, App.Vector(-6.5, -6.5, BED))
for k, af in enumerate((4.1, 4.2, 4.3)):
    c = c.fuse(cyl(13*k, 0, 4, ZR-.5, CT)).cut(cutter_of(13*k, 0, af))
    for n in range(k+1): c = c.cut(Part.makeBox(1, 1.2, 20, App.Vector(13*k-.5+(n-k/2)*2.4, -6.6, BED-1)))
c = c.removeSplitter(); ck('trial_piece', [c.isValid(), len(c.Solids), round(c.Volume)], c.isValid() and len(c.Solids) == 1); stl(c, ROOT/'Sofle_Essai_Ecrou_M2_V10_ESSAI.stl')
print('RESULT', 'NEEDS_FIXES' if rep['failures'] else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED', rep['failures'])

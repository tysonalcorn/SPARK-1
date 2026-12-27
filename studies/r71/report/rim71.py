# SPDX-License-Identifier: MIT
"""Check proposed L48 drive contact against the actual stationary STEP."""
from pathlib import Path
import sys,csv,math
import cadquery as cq
p=Path(sys.argv[1])
with (p/'rim48.csv').open()as f:
    parts={r['id']:s for r,s in zip(csv.DictReader(f),cq.importers.importStep(str(p/'rim48.step')).val().Solids(),strict=True)}
rim=parts['R39']
for k in ('NBR0','NBR1'):
    ring=parts[k]
    d=ring.distance(rim)
    assert d<1e-5
    shifted=ring.translate((0,.1,0))
    opening=shifted.distance(rim)
    print(k,'nominal separation %.6f mm. With 0.1 mm outward shift %.6f mm'%(abs(d),opening))
    assert abs(opening-.1)<1e-4
R=.093
tire=.008
F=300*9.80665e-5/tire
print('No nominal squeeze. At assumed 0.30 friction, ideal stall %.6f Nm needs at least %.3f N combined normal'%(R*F,F/.30))
print('If squeeze is 0.2 mm with +/-0.20, 0.15 and 0.15 mm bounds, extrema are -0.30 to 0.70 mm. No rated support or stopping.')

# SPDX-License-Identifier: MIT
"""Optional extraction of the mass slope used in module68, from published R65 duty.csv."""
import csv,sys,hashlib
from pathlib import Path
def projection(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='10d2c754a6873419888aa94364991d62279c6f5cc5861aa74bbcefb740d0f701'
    with p.open() as f:
        for r in csv.DictReader(f):
            if (r['motor'],r['case'],r['route'])==('K','target','mixed3'):
                t=float(r['s'])/3600
                yield [r['index'],r['s'],(float(r['mot_W'])-9.6)*t/float(r['kg']),t*(float(r['coil'])/.89 if int(r['move']) else 5.)]
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['index','seconds','motion_Wh_per_kg','release_or_idle_Wh'])
writer.writerows(projection(Path(sys.argv[1])))


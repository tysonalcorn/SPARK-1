# SPDX-License-Identifier: MIT
"""Bounding checks only. Preloads, stress factors and properties are scenario inputs."""
import csv, math, sys
from pathlib import Path

def table(n):
    data=list(csv.DictReader((Path(sys.argv[1])/(n+'.csv')).open()))
    assert all(r['release']=='0' for r in data)
    return data
def annulus(d,b):
    return (d+b)*(d-b)*math.pi/4
def check(r,k,v):
    assert math.isclose(float(r[k]),v,abs_tol=1e-6)

sleeves=table('sleeves')
faces=table('faces')
assert len(sleeves)==20 and len(faces)==11
for r in sleeves:
    vert=r['group']=='vertical'
    at_limit=int(r['limits'])
    nominal=6.7 if vert else 7
    od_tol,id_tol=(.08,.12) if 'pipe' in r['material'] else (.025,.05)
    area=annulus(10-od_tol*at_limit,nominal+id_tol*at_limit)
    load=float(r['proof_fraction_nominal_N'])*1.25
    check(r,'area',area)
    check(r,'needed_MPa_at15',1.5*load/area)
    # Opposite dimensional corners for the pressure and the OD fit screens.
    radial=(10.2-10-od_tol*at_limit)/2
    check(r,'after_0025_each_and_01deg',radial-2*.025-51.689*math.tan(math.radians(.10)))
    if r['material'].startswith('4130') and at_limit and load==14625:
        # Uniform sleeve compression between perfectly rigid faces. The free-standing
        # sleeve model only bounds whether a proud end could seat the opposite wall.
        shortening=load*50.8/(200000*area)
        print(f"{r['group']} adverse stress with factors {1.5*load/area:.2f} MPa vs 434.37 comparator. Maximum radial error pair leaves {radial-.05-51.689*math.tan(math.radians(.10)):.4f} mm.")
        print(f"  At E=200 GPa and 14.625 kN actual, 50.8 mm tube shortens {shortening:.4f} mm. A 0.10 mm proud end would still stand {0.1-shortening:.4f} mm high in this idealization.")
dims={'wheel_head':(9.78,6.8),'face_head':(9.78,6.9),
      'vertical_washer':(12,10.2),'keeper_washer':(14,10.2),
      'keeper_head':(9.78,6.7),'M5_liner':(8,6)}
for r in faces:
    a=annulus(*dims[r['feature']])
    check(r,'max_annulus_mm2',a)
    check(r,'pressure_at125_MPa',1.25*float(r['nominal_preload'])/a)
print(f"Wall-only vertical washer ideal pressure {14625/annulus(12,10.2):.2f} MPa. Neither end seating nor load partition demonstrated.")


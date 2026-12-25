"""Original SPARK-1 shop fixture sensitivity study. SI forces, mm dimensions. No actuation."""
import csv
from pathlib import Path
from decimal import Decimal as D
here = Path(__file__).resolve().parent

def save(file,fields,rows):
    with (here/file).open("w", newline="", encoding="utf8") as out:
        w=csv.writer(out,lineterminator="\n")
        w.writerow(fields.split())
        w.writerows([[round(v,5) if isinstance(v,float) else v for v in r] for r in rows])

def assess(x0=313, pitch=120, stroke=405, cg=16.740287):
    span=640
    xmid=(span-stroke)/2
    x1=xmid-pitch/2
    guard=x1-56.8/2-5.7
    assert guard >= 20 and abs((span-(xmid+pitch/2+stroke+34.1))-guard)<1e-6
    assert min(pitch-68.2,guard)>0
    assert [20+60*i for i in range(11)][-1] == span-20
    rows=[]
    # One surviving side with both blocks. Load acts behind first block.
    for force in (6.4*9.80665, 6.4*9.80665*3, 200, 400):
        for off in (20, 50, 100, 130):
            for label,mp in [('specified',40.),('overhung',(x0+xmid-cg)*force/1000)]:
                roll=force*off/1000
                front=force/2+mp*1000/pitch
                rear=force-front
                assert abs((front-rear)*pitch/2000-mp)<1.e-7
                # Represent opposing roll moments by loading one block exclusively.
                # No credit for preload friction or adjacent bolt participation.
                uplift=max(0.,-rear)
                bolt3=uplift+roll*1000/7.5
                bolt4=uplift+roll*1000/26
                rows.append([label,force,off,mp,roll,front,rear,front/16190+roll/130,
                             force/16190+mp/100+roll/130,bolt3,bolt3/4880,bolt4,bolt4/8520,0])
    save('demand.csv','case F_N offset_mm pitch_Nm roll_Nm near_N far_N two_index single_index local_M3_N M3_proof_ratio local_M4_N M4_proof_ratio release',rows)
    print(len(rows),'screens, end margin mm',round(guard,3))
    for r in rows:
        if r[0]=='overhung' and 180<r[1]<190 and r[2] in (20,130):print(r)
    with (here/'fixture-lines.csv').open(encoding='utf8') as f:
        costs=list(csv.DictReader(f))
    for r in costs:
        assert D(r['order_qty'])*D(r['unit_USD']) == D(r['ext_USD'])
    print('Fixture guides + screws only USD',sum(D(r['ext_USD']) for r in costs))

if __name__ == '__main__':
    assess()

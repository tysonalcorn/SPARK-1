"""EE45 offline integration. Facts and generated reservations only. All dimensions in mm unless stated."""
import csv,hashlib,sys,math,io,zipfile,collections
from pathlib import Path
src,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
def data(b):return list(csv.DictReader(io.StringIO(b.decode())))
def read(fn):return data((src/f'{fn}.csv').read_bytes())
def write(fn,rs):
    with open(out/f'{fn}.csv','w',newline='')as f:
        w=csv.DictWriter(f,list(rs[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in rs:w.writerow({k:round(v,8)if type(v)==float else v for k,v in r.items()}|dict(release=0))
pins="""a0b1d1a61e7a55ad07c7e59c9eeee24e44dfaab6cef5f71402b6a943e067e008  S44-body-index.csv
d605c688f798885f7cbbaaba46711ce59bc67aee5a3da7c1aa0af92f0bdbe5b3  S44-body.zip
96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1  SPARK-1-EE44-review.zip
db1eeb807e4164c5e443a430eb822799338ae24cb0eebee5419889446492ec51  added.csv
45d9cbf2d40d94c9abcc716bb6dcd8265fb2c09d92b56927f838dce6195f1f70  arm_mass.csv
dc66916fb75d71ccc0604704cbe8af7c624e956f08a20de281c3fc69396d972a  governing.csv
2905d10d135ac3cfc034662db9becef7f337fa87b4af7e6518e07094a0b7ac89  growth44.csv
7d3ee2a32ce06d7d862330c38cd306d31933696c34bc36117d513379abe587f5  head-limits.csv
398b88f066c68a23e21b78d756a9e87ce2adb5babf28007424f29350e35e0d26  installed44.csv
407c05085ed06b45dc8255755c9607528a0e9b8756132634e8da2b708216cae5  load44.csv
62587acdd08ee4edb50485c99c9ca681b8128b9adc3ed28bdf71b669d91eca8c  loads.csv
008a940cebe2b4f6b1a77d450c5b8eb009713807f20413569ab55a625a803b76  mass.csv
a3eb5e1399d0ca6af67d4dc698537c09ed171849fb64df5606dd3833bd58800f  pack44.csv
679b540a8eb16b490100fe2e72bf5526d01accf024428d835d31683d6573c2ac  pose.csv
867bfd589afe5a7ef521e4726d0575b3916e2d6c2709b55ab1f67ec9c1c4006c  service_events.csv
91ebccc076e59c1565e0cbfcd9723b346af939528c2a477343ca5c59972a5485  thermal.csv
dfc41f4b288bf9c70a0e15de995df47357a8767540d1c03c3c1f253947c64bb3  centres.csv
3f3df5d97ba104912fd1b409b50862b9346d418b3c40cb4287ab3f8e6e846a8b  brake.csv
3ebc5bed0d70a59b7ab360fd8cf808b543e4d1cca10422462feae31e392bba41  balance-yaw.csv
37bfa8522050f113679caa296945aa841f1f49b018dc141194e8775036b3bf5b  L21-mass.csv
51586dd4a6c9ff4ef7bf4905e25c723570558620aad062d41e1372ea74f0b2b0  joint.zip
fe58096869c2b993ef78bfb1578b2c0ff2743cc1c364061ac636f4baa428044a  final_tasks.csv
1b6584eca9d0f5e7ffd770b3738e4e94dd1916303c16667f48a32cde68f0ee93  pose_change.csv
9c6e272de1bcf568c281be0b0399d201e0c573639b359909a677985a49ecc08b  N40-crosswalk.csv
07e0581248796c4d1f4fe9143df25964ae291cf8dbc8d1e6b217acd85a453890  L22-transfer.csv
46b3bb3682c38fdac0fcdcec8624666a3bc93cded6a8300bb93923bf02543637  integrated_mass.csv"""
for h,fn in [p.split()for p in pins.splitlines()]:
    if hashlib.sha256((src/fn).read_bytes()).hexdigest()!=h:raise ValueError(fn)
def previous(fn):
    with zipfile.ZipFile(src/'SPARK-1-EE44-review.zip')as z:
        return data(z.read('hardware/electrical/ee44/results/'+fn+'.csv'))

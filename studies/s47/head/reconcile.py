# SPDX-License-Identifier: MIT
"""Verify the exact frozen source panels, model moments and geometric limits.
Arguments: G47 results, L25 archive (ZIP), optional result directory containing delta.csv.
"""
import sys, math, hashlib, io, csv, zipfile
from pathlib import Path
from itertools import product
g=Path(sys.argv[1]); archive=Path(sys.argv[2])
d=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent
def sha(x):return hashlib.sha256(x).hexdigest()
def data(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(k):return data((d/k).read_bytes())
def write(k,cols,rows):
    with (d/k).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(cols.split()+['release']);w.writerows([*r,0]for r in rows)
a=archive.read_bytes()
assert sha(a)=='c9224718bc0c01d5d289600bf1af2fe98c289028e1e92da3034459105b56c1b5'
with zipfile.ZipFile(io.BytesIO(a)) as z:
    for r in read('inputs.csv'):
        src=(g/r['name']).read_bytes() if r['name'].startswith('parked.') else z.read(r['name'])
        assert sha(src)==r['sha256']
    x={r['id']:float(r['kg_delta'])for r in data(z.read('S47-delta.csv')) if r['group']=='doors'}
    y={r['id']:float(r['kg'])for r in read('delta.csv')}
    assert len(x)==84 and set(x)==set(y)
    assert max(abs(x[k]-y[k])for k in x)<1.e-7
    with zipfile.ZipFile(io.BytesIO(z.read('panels.zip'))) as src,zipfile.ZipFile(d/'stationary.zip') as dst:
        assert len(dst.namelist())==2 and all(dst.read(k)==src.read(k) for k in ('order.txt','assembly.brep'))
    with zipfile.ZipFile(io.BytesIO(z.read('oriented.zip'))) as stl:
        plates=data(z.read('plates.csv'))
        assert len(plates)==4
        assert all(sha(stl.read(r['id']+'.stl'))==r['mesh_sha256']for r in plates)
        assert abs(sum(float(r['total_g'])for r in plates)-190.55)<1e-4
        assert sum(int(r['seconds'])for r in plates)==25028
motion=(g/'mass.csv').read_bytes()
print('G47 source mass digest',sha(motion))
print('L25 source archive',sha(a))
write('trace.csv','source sha256',[('L25-frozen',sha(a)),('G47-mass',sha(motion))])
delta=read('delta.csv')
def block(label,rows):
    k=sum(float(r['kg'])for r in rows)
    return [label,k,*[sum(float(r['kg'])*float(r[c+'_mm'])for r in rows)/k for c in 'xyz']]
change=block('net',delta)
cases=[block(key,[r for r in delta if r['action']==key])for key in ['remove','insert']]+[change]
for r in data(motion):
    kg=float(r['kg']); t=kg+change[1]
    cases.append([r['pose'],t,*[(kg*float(r[c])+change[1]*change[2+i])/t for i,c in enumerate('xyz')]])
write('conditional-mass.csv','G47_stage kg x_mm y_mm z_mm',cases)
print(cases[:4])
# Nominal section relationship only. 0.5 mm axial transition is an explicit gauge challenge.
sleeve_bore=4.4
trans=4.7
h=.5
challenge=math.pi/4*(trans**2-sleeve_bore**2)*h
print('Full cylinder runout witness per screw, cubic mm',challenge)
stack=[]
for errors in (0,.05,.10,.15,.20,.25):
    # Positive signed radial gap means an assembly fit before thermal, deflection and roughness.
    stack.append([errors,round((sleeve_bore-4)/2-errors,3),round((sleeve_bore-trans)/2-errors,3),
                  round((10.04-9.2)/2-errors,3),round((7.2-6.4)/2-errors,3),round((10.04-7.22)/2-errors,3)])
write('local-gap.csv','radial_offset_mm M4_shank_in_sleeve assumed_transition_in_sleeve flange_in_cover body_in_cover maximum_head_in_cover',stack)

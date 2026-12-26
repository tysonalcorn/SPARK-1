"""Optional provenance rebuild from three hash-checked R46 inputs and public S30 parts.csv.
Run python3 inputs.py DIRECTORY_WITH_ZIPS PATH_TO_PUBLIC_PARTS_CSV. No network required."""
from pathlib import Path
import sys, io, csv, zipfile, hashlib, re
def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def archive(file,key):
    b=(Path(sys.argv[1])/('SPARK-1-'+file+'.zip')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==key
    return zipfile.ZipFile(io.BytesIO(b))
L=archive('L20-review','0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878')
G=archive('G42-frozen','1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789')
S=archive('S42-review','83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305')
P=Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(P).hexdigest()=='a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'
entries=[]
def add(group,name,m,lo,hi,origin):
    entries.append([group,name,m,lo,hi,origin])
for t in rows(L.read('all-mass.csv')):
    if not t['role'].startswith('bench'):
        add('head',t['id'],float(t['g'])/1000,float(t['zmin']),float(t['zmax']),'L20 ledger')
for t in rows(G.read('studies/g42/results/adapter.csv')):
    b=list(map(float,t['bounds'].split()))
    add('adapter',t['id'],float(t['g'])/1000,b[2],b[5],'G42 ledger')
D={r['id']:float(r['density_g_cm3']) for r in rows(S.read('studies/s39/results/parts.csv')) if r['density_g_cm3']!='gauge'}
seen=set()
for side in ['front','back']:
    for r in rows(S.read('studies/s42/results/'+side+'.csv')):
        n=r['id']
        if n in seen or r['group']=='bench envelope' or '_218_' in n or n.endswith('_218') or n.startswith('post'):continue
        seen.add(n)
        z=float(r['cz'])+(0 if n.endswith('_855') or '_855_' in n else 45)
        add('frame',n,float(r['mm3'])*D[n]/1e6,z,z,'S42 geometric centroid with S39 density')
for t in rows(P):
    if t['module']!='06-arm':continue
    n=t['id']
    if n=='G23_palm':continue
    b=list(map(float,t['bounds_mm'].split()))
    if n.endswith('_gauge'):
        m={'G28_S_gauge':1.17,'G28_E_gauge':.80,'G28_W_gauge':.38}[n]
        src='historical candidate kg'
    else:
        steel=re.match(r'V25_M25_|G28_[SEW]_(out|case)|G28_R_(cup[0-7]|web-?1_)',n)
        density=7.85 if steel else (1.20 if n.startswith(('R9_','V25_')) else 2.70)
        m=float(t['volume_mm3'])*density/1e6
        src='S30 proxy g/cm3 '+str(density)
    add('arm',n,m,b[2],b[5],src)
assert len(entries)==730+9+232+129
with open('moments.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['group','id','mass_kg','low_z_mm','high_z_mm','basis'])
    w.writerows(entries)

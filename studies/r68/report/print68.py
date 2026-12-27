# SPDX-License-Identifier: MIT
"""Recount separate-color shell plates. Emitted paths and material estimates only."""
import csv,math,re,sys
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1])
def read(k):
    with (p/k).open(newline='')as f:return list(csv.DictReader(f))
a={r['stl']:r for r in read('out/new_mesh.csv')}
rows=read('print/current/out/plates.csv')
assert len(a)==len(rows)==26 and {r['name']for r in rows}==set(a)
ids={r['id']:r for r in read('out/Pindex.csv')}
assert all(abs(float(r['native_mm3'])-float(ids[r['id']]['mm3']))<.05 and int(r['edge_exceptions'])==0 for r in a.values())
used=Counter()
s=0
edge=256
for r in rows:
    k=a[r['name']]
    assert float(k['rotX'])==float(r['orientation'])
    used[k['color']]+=float(r['grams'])
    assert r['release']=='0' and r['result']=='screen' and float(r['Z'])<256
    gap=min([float(r['ext_min'+x])for x in 'XY']+[256-float(r['ext_max'+x])for x in 'XY'])-.35
    edge=min(gap,edge)
    assert gap>0 and abs(gap-float(r['edge_less035']))<.002
    s+=sum(int(t)*{'s':1,'m':60,'h':3600,'d':86400}[u] for t,u in re.findall(r'(\d+)\s*([dhms])',r['estimate']))
print('Current solo plates, height max, XY edge allowance min mm',len(rows),max(float(r['Z'])for r in rows),round(edge,3))
print('Slicer time hours and minutes',s//3600,(s//60)%60,'total g',round(sum(used.values()),2))
roll=0
for c,g in sorted(used.items()):
    n=math.ceil(1.15*g/1000)
    print(c,'grams, spools after 15 percent, remaining g',round(g,2),n,round(1000*n-1.15*g,2))
    roll+=n
print('At assumed USD 22.99 per kilogram, stock USD',round(roll*22.99,2))
print('No print test, loading, head clearance, seam, fixture, or trim outcome implied.')


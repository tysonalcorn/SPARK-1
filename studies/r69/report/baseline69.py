# SPDX-License-Identifier: MIT
"""Audit the S64 host against earlier public text records. Optional raw meshes require the separate source study."""
from pathlib import Path
import csv,hashlib,sys,math,re,struct,collections,io,zipfile
from decimal import Decimal
def h(b):return hashlib.sha256(b).hexdigest()
with Path(__file__).with_name('baseline69.csv').open() as f:pins=list(csv.DictReader(f))
assert len(pins)==4
def meshes(data,r):
    assert h(data)==r['sha256']
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*n and n==int(r['tris'])
    total=0.;edges=collections.Counter()
    for item in struct.iter_unpack('<12fH',data[84:]):
        x,y,z,p,q,u,v,w,t=item[3:-1]
        total+=x*(q*t-u*w)+y*(u*v-p*t)+z*(p*w-q*v)
        a,b,c=(tuple(round(c0,5) for c0 in item[i:i+3])for i in (3,6,9))
        for seg in ((a,b),(b,c),(c,a)):edges[tuple(sorted(seg))]+=1
    assert set(edges.values())=={2}
    err=100*abs(abs(total/6)/float(r['native_mm3'])-1)
    assert abs(err-abs(float(r['err_pct'])))<.00001 and err<.022
    return err
def reproduce(get):
    d={}
    for r in pins:
        content=get(r['member'])
        assert h(content)==r['sha256']
        d[Path(r['member']).stem]=list(csv.DictReader(io.StringIO(content.decode())))
    assert len(d['Pindex'])==2351 and len(d['allocation'])==148
    earlier=[r for r in d['allocation']if r['pool']=='article']
    assert sum(r['kind']=='open'for r in earlier)==55
    for unit in ('USD','CNY','EUR'):
        print(unit,*[sum(Decimal(r[k]) for r in earlier if r['currency']==unit and r['low']!='TBD')for k in ('low','high')])
    p={r['name']:r for r in d['plates']}
    assert len(p)==26 and set(p)=={r['stl'] for r in d['new_mesh']}
    grams=collections.defaultdict(Decimal);t=0
    for r in d['new_mesh']:
        row=p[r['stl']]
        assert row['result']=='screen' and row['release']=='0' and row['orientation']==r['rotX']
        grams[r['color']]+=Decimal(row['grams'])
        t+=sum(int(i)*{'s':1,'m':60,'h':3600}[k]for i,k in re.findall(r'(\d+)([hms])',row['estimate']))
    spools=sum(math.ceil(g*Decimal('1.15')/1000)for g in grams.values())
    assert spools==4 and len([r for r in earlier if r['id']=='S57' and r['qty_or_lot']=='4' and Decimal(r['low'])==Decimal('91.96')])==1
    print('estimated g',dict(grams),'total',sum(grams.values()),'separate 1 kg spools incl 15%',spools,'estimated seconds',t)
    print('minimum reported edge margin',min(float(r['edge_less035'])for r in p.values()),'mm, maximum Z',max(float(r['Z'])for r in p.values()),'mm')
    return d
if __name__=='__main__':
    p=Path(sys.argv[1])
    if p.is_file():
        with zipfile.ZipFile(p)as z:
            assert z.testzip() is None
            pref=next(k[:-len('in/Pindex.csv')]for k in z.namelist()if k.endswith('in/Pindex.csv')and '/host/' not in k)
            get=lambda k:z.read(pref+k)
            d=reproduce(get)
            print('26 meshes match. Max abs volume error percent',format(max(meshes(get('host/print/current/panels/'+r['stl']),r)for r in d['new_mesh']),'.6f'))
    else:
        prev={r['member']:r['prior'] for r in pins}
        reproduce(lambda k:(p/prev[k]).read_bytes())


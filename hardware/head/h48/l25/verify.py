from neck import *
def read(n):return list(csv.DictReader(open(n+'.csv')))
for r in read('inputs'):assert sha(Path(r['file']).read_bytes())==r['sha256']
for name,count in [('table',698),('reference',2047),('alternative',2024),('panels',48),('pickup',24),('capture',21)]:
 with zipfile.ZipFile(name+'.zip')as z:
    names=z.read('order.txt').decode().splitlines()
    assert len(set(names))==len(names)==count and z.testzip() is None
 print('order',name,count)
for tag,n in [('panels',48),('pickup',24),('capture',21),('bend',12),('witnesses',9)]:
    B=cq.Shape.importBrep(tag+'.brep');P=cq.importers.importStep(tag+'.step').val()
    assert len(B.Solids())==len(P.Solids())==n,(tag,n,len(B.Solids()),len(P.Solids()))
    assert all(q.isValid() for q in B.Solids())and all(q.isValid() for q in P.Solids()),tag
    print(tag,n,'delta',abs(vol(P)-vol(B)))
    assert abs(vol(P)-vol(B))<max(.1,vol(B)*.00001)
for tag,n,count in [('static',144,0),('access2',252,0),('drift2',240,6),('seat',21,0),('entry',91,6),('entry-rejected',91,37)]:
    a=read(tag);c='n'if tag=='drift2'else'clashes'
    assert len(a)==n and sum(int(t[c])>0 for t in a)==count
    print(tag,n,count)
assert sum(1 for r in read('drift2')if abs(float(r['x']))<2 and int(r['n'])==0)==80
assert sum(int(r['clear_line']) for r in read('probe')if r['d']=='1.6'and r['target']=='hem'and float(r['dz'])<=.61)==0
for tag,n in [('energy',288),('legs',828),('D-legs',1104),('probe',45),('lineage',702),('plates',4),('panel-mass',72),('capture-mass',21)]:assert len(read(tag))==n
with zipfile.ZipFile('oriented.zip')as z:
 for r in read('plates'):assert sha(z.read(r['id']+'.stl'))==r['mesh_sha256']
with np.load('colours.npz',allow_pickle=False)as z:
 for r in read('colours'):
    k=r['key'];assert sha(z[k+'v'].tobytes()+z[k+'f'].tobytes())==r['sha256']
print('Numeric checks and retained triangles verified')

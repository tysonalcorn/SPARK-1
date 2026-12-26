"""R46 trade alternate. Irreconcilable layouts are mutually exclusive. No new installed OEM solid."""
from vehicle import *
f=Path(sys.argv[1])/'SPARK-1-R46-trade.zip'
assert h(f)=='86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05'
z=zipfile.ZipFile(f)
ref=next(r for r in table(z,'ledger.csv')if r['group']=='dry')
m0=float(ref['kg'])
h0=float(ref['moment_high_kgm_about_300mm'])
old=next(r for r in table(z,'ledger.csv')if r['group']=='head')
U={r['id']:float(r['grams'])/1000 for r in read(D/'upper.csv')}
B={r['id']:list(map(float,r['bounds'].split()))for r in read(D/'paired-index.csv')}
m1=m0-float(old['kg'])+sum(U.values())
h1=h0-float(old['moment_high_kgm_about_300mm'])+sum(u*(B[n][5]-300)/1000 for n,u in U.items())
out=[]
for (case,m,a),(name,pack),misc,obj,cut in product([('R46',m0,h0),('S43',m1,h1)],[('N60',16.6),('N40',11.1)],[10,15],[0,.5],[0,3.5]):
    g=60+m+misc+pack+obj-cut
    upper=a+.16*pack+.150*misc+.630*obj-.640*cut
    out.append(dict(account=case,pack=name,other=misc,object=obj,reduction_assumed=cut,gross_kg=round(g,5),balance_to_50kg_payload=round(110-g,5),upper_moment_kgm=round(upper,6),z_if_base100=round(300+1000*(upper-12)/g,4),base_Z_max=round(300-1000*upper/60,4),total_required_cut_at940_if_base100=round(max(0,(upper+.640*cut-12)/.640),5),release=0))
save('hermes',out)
def envelope(a,b):return box(-a/2,-b/2,0,a/2,b/2,357)
Q=readorder(D/'paired-body.zip')
R={r['id']:r['group']for r in read(D/'paired-index.csv')}
low={k:v for k,v in Q.items()if R[k] in ('08-shell','04-systems','05-tray','06-arm','01-frame')and B[k][2]<650}
o=[];a=[]
for lab,b in {'X545':envelope(545,465),'X465':envelope(465,545)}.items():test(o,'OEM box',lab,b,low)
for r in read(D/'box-inputs.csv'):
    name=r['pack']
    if name=='N50':continue
    l,w,t=[float(r[j]) for j in ('L','W','H')]
    for gap,dx in product((0,3),[0,-500,500]):
        b=box(-l/2-gap+min(dx,0),-w/2-gap,460-t/2-gap,l/2+gap+max(dx,0),w/2+gap,460+t/2+gap)
        test(o,'low bay',f'{name} g{gap} X{dx}',b,low)
for row in o:
    k=Counter(R[j.split('=')[0]]for j in row['objects'].split())
    a.append(dict(case=row['id'],frame=k['01-frame'],systems=k['04-systems'],arm=k['06-arm'],tray=k['05-tray'],shell=k['08-shell'],total=row['hits'],release=0))
save('hermes-path',a);save('hermes-pairs',o)


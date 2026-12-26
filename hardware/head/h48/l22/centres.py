from core import *
def r(n):return list(csv.DictReader(open(n+'.csv')))
v=unpack('vehicle')
L=[]
for a in r('mass'):
    if a['scope']in ['workholding','bench']:continue
    k=a['id'];q=v[k]
    c=q.Center().toTuple()
    L.append(dict(id=k,g=float(a['grams']),x=c[0],y=c[1],z=c[2],release=0))
save('centres',L)
vec=lambda r:np.array([float(r[i])for i in ['x','y','z']])
M=sum(a['g']for a in L)/1000
c=sum(a['g']*vec(a) for a in L)/1000/M
print('New head',len(L),M,c,'moment',M*(c[2]-300)/1000)
old=next(q for q in r('s44-module')if q['group']=='L21' and q['scenario']=='mid')
assert abs(float(old['kg'])-7.23254)<.00001
ref=float(old['kg'])
o=np.array([float(old[n+'_mm'])for n in 'xyz'])
K=[]
for a in r('s44-pack'):
    for w in [0,.25,.5,1,1.5]:
        mg=float(a['kg'])
        u=np.array([float(a[n+'_mm'])for n in 'xyz'])
        mx=mg-ref+M+w
        pos=(mg*u-ref*o+M*c+w*np.array([0,0,920]))/mx
        req=103+(300-pos[2])*mx/60
        z=max(0,(pos[2]-300)/1000*mx/.64)
        K.append(dict(pack=a['pack'],space=a['space'],pack_z=a['pack_z'],scenario=a['scenario'],growth=a['growth'],extended=a['extended'],additional_kg=w,total_kg=mx,x_mm=pos[0],y_mm=pos[1],z_mm=pos[2],required_base_ceiling=req,further_cut940=z,deck_N=(mx-60)*9.80665,mass_z_only=int(mx<=110 and pos[2]<=300),release=0))
save('s44-delta',K)
for k in sorted(set(a['pack']for a in K)):
    cases=[t for t in K if t['pack']==k and t['space']=='raised_10mm' and t['additional_kg']==.5 and t['extended']=='1']
    print(k,len(cases),sum(t['mass_z_only']for t in cases),[(round(t['total_kg'],2),round(t['z_mm'],2))for t in cases])

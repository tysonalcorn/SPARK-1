from base import *
checks=[]
def register(name,s,volume):
 checks.append(dict(id=name,valid=int(s.isValid()),delta=s.Volume()-volume))
for k in ['installed','protected','bay_shared','bay_split']:
 a=cq.importers.importStep(str(P/(k+'.step'))).val().Solids()
 for t,r in zip(a,read(O/(k+'.csv')),strict=True):
    register(k+'_'+r['id'],t,float(r['volume']))
v=scene('overlay')
for k,s in step('G49_pan').items():register('G49_pan_'+k,v[k],s.Volume())
write('transfer',checks)
print([(k['id'],k['delta'])for k in checks if not k['valid'] or abs(k['delta'])>.05])
# Determine whether the two actual mechanical structures can accept an interposed yaw and auxiliary plate beneath insulated modules.
result=[]
for q in ['Daux','Uyaw']:
 a=next(r for r in read(O/'bay_shared.csv')if r['id']==q)
 x,y,z0,X,Y,Z=map(float,a['bounds'].split())
 for case,p in [('shallow',2.),('deep',5.),('socket',9.),('allowance',11.)]:
    gauge=[x,y,z0-p,X,Y,z0];t=box(gauge)
    for k,b in edges('overlay').items():
        if not near(gauge,b):continue
        vol=sum(abs(h.Volume())for h in t.intersect(v[k]).Solids())
        result.append(dict(id=q,lower_extension=p,other=k,volume=vol))
write('thermal_fit',result)

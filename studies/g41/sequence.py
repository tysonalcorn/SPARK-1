"""Sequence challenge including tools and conservative swept volumes."""
from fixture import *
L=Log()
lower=only(f,'under','Ybar','Ytie','Ystop','yblock')
caps=only(f,'upper','end','jaw','top','cap')
grounded=omit(environment(),lower,caps)
def sweep(name,items,env,x=0,y=0,z=0):
    sweep={}
    for k,q in items.items():
        a=bb(q);b=a+np.array([x,y,z]*2)
        sweep[k]=box(*np.minimum(a[:3],b[:3]),*np.maximum(a[3:],b[3:]))
    L.check(name,sweep,env)
lo=only(f,'under')
tie=only(f,'Ytie')
stops=only(f,'yblock')
lock=only(f,'Ybar','Ystop')
sweep('bar positive X',move(lo,z=.6),grounded,x=520)
sweep('bar lower',lo,grounded,z=.6)
sweep('center positive Y',move(tie,z=-.6),grounded|lo,y=350)
sweep('center raise',tie,grounded|lo,z=-.6)
for j in (-1,1):
    stop=only(stops,'yblock'+str(j))
    sweep('stop outward',move(stop,z=.6),grounded|lo|tie,y=j*180)
    sweep('stop settle',stop,grounded|lo|tie,z=.6)
L.check('low approach',only(tools,'Ystop','Ybar'),grounded|lower)
for d in (0,1,10,15,20,25,30,40,55):
    L.check('low screws '+str(d),move(lock,z=-d),grounded|omit(lower,lock))
    L.check('low drivers '+str(d),move(only(tools,'Ybar','Ystop'),z=-d),grounded|omit(lower,lock))
sweep('cap down',omit(caps,only(caps,'cap','top')),grounded|lower,z=150)
for d in (0,1,10,20,40,60,90):
    L.check('cap screws '+str(d),move(only(caps,'cap','top'),z=d),omit(environment(),only(caps,'cap','top')))
L.finish('sequence')
# Measured geometry challenges for the primary S41 plate. Compare ±0.20 to ±0.30.
A=Log()
plate=only(a,'bench_plate')
rest=omit(environment(),plate,only(a,'floor_M5','post','skid','beam','rib','heel'))
for d in (0,.05,.069,.071,.10,.20,.24,.26,.30,.45):
    for i,j in product((-1,1),repeat=2):
        A.check(f'plate {d}',move(plate,d*i,d*j),rest)
for d in (0,.10,.20,.25,.27,.30,.35):
    for i,j in product((-1,1),repeat=2):
        k='T_'+str(i)+'_'+str(j)+'_bolt'
        A.check(f'shank {d}',move({k:a[k]},x=d),plate|table)
A.finish('float')

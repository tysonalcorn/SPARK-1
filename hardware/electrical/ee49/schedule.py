"""Independent charger scheduling and projection screen. No device software."""
from base import *
from itertools import product
timeline=[];brief=[]
def simulate(seq,model,count,gate,rate,service,taper):
 t=0.;admit={};free={'U':0,'D':0};wait=0
 for j,(minutes,ua,da) in enumerate(seq):
    k=j%count
    meet=max(admit.get((k,c),0)for c in 'UD')
    key=dict(model=model,sets=count,per_island=1,gate=gate,effective_A=rate,pause_min=service,taper_min=taper)
    if j:
        gap=max(0,meet-t-(service if gate=='departure'else 0))
        wait+=gap;t+=gap+service
    begin=t;t+=minutes
    for c,ah in [('U',ua),('D',da)]:
        request=t+service
        needed=j+count<len(seq)and(c=='U'or seq[j+count][2]>0)
        # Do not assign a charger until a pack is out of service. Reserve one slot per island.
        start=max(request,free[c]);done=start+ah*60/rate+taper
        if needed:admit[k,c]=free[c]=done
        timeline.append(key|dict(leg=j+1,island=c,kit=k+1,start=begin,off_at=t,Ah=ah,need_later=int(needed),earliest=request if needed else '',
             charging=start if needed else '',recharged=done if needed else '',queue=start-request if needed else ''))
 brief.append(key|dict(powered=sum(q[0]for q in seq),parked=service*(len(seq)-1),wait=wait,elapsed=t,largest=max(max(u,d) for m,u,d in seq),within156=int(max(max(u,d)for m,u,d in seq)<=15.6)))
def ref(q):
 return q['mode']=='stress' and q['route']=='desk'and q['legs']=='4'and q['source']=='B52'and q['load']=='rigid'and float(q['Rph'])==.12
old=[(float(r['minutes']),float(r['UA']),float(r['DA']))for r in rows('elegs')if ref(r)]
assert len(old)==4
seqs={'EE48':old}
for tag in ['G48','reg','wide']:
 for route,n in [('desk',4),('late',3),('late',6)]:
    seqs[tag+'_'+route+str(n)]=[(float(q['target_min']),float(q['UA']),float(q['DA']))for q in read(O/'legs.csv')if q['tag']==tag and q['upper']=='split95'and q['mode']=='stress'and float(q['Rph'])==.24 and q['condition']=='service'and q['route']==route and int(q['legs'])==n and int(q['full_trace'])]
    assert len(seqs[tag+'_'+route+str(n)])==n
for k,s in seqs.items():
 for count in sorted(set([1,2,3,len(s)])):
    for gate in ['departure','before_service']:
        for rate,handling,taper in [(3.75,30,30),(3.0,45,60)]:
            if count==1 and gate=='before_service':continue
            simulate(s,k,count,gate,rate,handling,taper)
# Count 1 omits a second fitting interval by construction. Correct it separately by giving each fit 30 or 45 min.
# A single kit needs removal then charging then a second fitting, with no time savings.
for r in brief:
 if r['sets']==1:
    r['elapsed']+=r['parked'];r['parked']*=2
for r in timeline:
 if r['sets']==1:
    for k in ['start','off_at','earliest','charging','recharged']:
        if r[k]!='':r[k]+=(r['leg']-1)*r['pause_min']
for r in brief:
 if r['model']=='EE48'and r['sets']==2 and r['effective_A']==3.75:assert abs(r['elapsed']-(715.23 if r['gate']=='departure'else 745.23))<.02
for k in 'UD':
 end={}
 for r in timeline:
    if r['island']!=k or not r['need_later']:continue
    h=tuple(list(r.values())[:7])
    assert r['charging']>=end.get(h,0)and r['charging']>=r['off_at']+r['pause_min']-.0001
    end[h]=r['recharged']
write('schedule',brief);write('queue',timeline)
ap=[]
for v in ['vehicle']:
 for deg in [-5,0,5]:
    t=math.radians(deg);points=[]
    for q in rows(v):
        x,y,z,X,Y,Z=map(float,q['bounds'].split())
        for i,j in product([x,X],[y,Y]):points.append(i*math.sin(t)+j*math.cos(t))
    a,b=min(points),max(points)
    ap.append(dict(scene=v,yaw=deg,span=b-a,opening=812.8,allow_each=25,fixed=381.4-max(-a,b),recentered=381.4-(b-a)/2))
# R51 occurrence-bound witnesses from fitted EE48, including deck relief. Use only the published extrema.
for deg,a,b in [(-5,-379.8458762571947,374.3550644640922),(5,-374.3550644640922,379.8458762571947)]:
    ap.append(dict(scene='R51_legacy_extrema',yaw=deg,span=b-a,opening=812.8,allow_each=25,fixed=381.4-max(-a,b),recentered=381.4-(b-a)/2))
write('door',ap)
print(ap)

"""Isolated lower fastener loads. Positive hold of the supported metal stack is prerequisite."""
from neck import *
rows=[]
def run(label,D,keys,ext):
 m={q['id']:q['scope']for q in csv.DictReader(open('mass.csv'))}
 A={k:v for k,v in D.items() if (k not in m or m[k] in ('workholding','body posts')or k.startswith(('J24_boss','stay_M5','foot_M4','spacer_','bench_M6','saddle_M3','cable_'))or k in ('Y_plate','T_plate','fork'))}
 for k in keys:
    q=D[k]
    a,b,z,c,d,Z=bb(q);x=(a+c)/2;y=(b+d)/2
    def test(name,q):
        h=[]
        for f,v in A.items():
            if k==f or not overlap(bb(v),bb(q)):continue
            w=vol(v.intersect(q))
            if w>1e-5:h.append((f,round(w,4)))
        rows.append(dict(stage=label,id=k,test=name,hits=len(h),objects=str(h),release=0))
        if h:print(label,k,name,h[:2])
    # Carry in horizontally via the free side, axis always vertical. Deliberate clearance over-box.
    for direction in ('outX','inX','rear'):
        dx=53*(1 if x>0 else -1)*{'outX':1,'inX':-1,'rear':0}[direction]
        dy=(58 if y>0 else -58) if direction=='rear' else 0
        for z0 in [899,905]:
            for radius,l,h in [(ext,(Z-z)+.25,0),(ext+.3,0,6)]:
                lo,hi=sorted([x,x+dx]);u,v=sorted([y,y+dy])
                Q=box(lo-radius,hi+radius,u-radius,v+radius,z0-l,z0+h)
                test(direction+'_'+str(z0)+'_'+('head+thread' if l else 'bit'),Q)
    test('lower_to_seat',cz(x,y,871.5 if label=='vehicle'else 873,909,ext))
for model,tag,ext in [('joint','vehicle',4.8),('bench','table',5.4)]:
 D=unpack(model)
 keys=[k for k in D if (tag=='vehicle'and '-U24_neck'in k and abs(abs(bb(D[k])[0]+bb(D[k])[3])/2-72)<.1)or(tag=='table'and k.startswith('bench_M6'))]
 run(tag,D,keys,ext)
save('side',rows)

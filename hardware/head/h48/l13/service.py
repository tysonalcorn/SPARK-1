"""Direct insertion and assembly dependency screens. No claims for oblique hand access."""
from check import *
p,b,g,h,t=loadall(Path(sys.argv[1]))
# Fixed S36 body. Exclude only L13 head and slide nuts assumed prepositioned.
base=Scene({k:q for k,q in p.items()if k not in g})
vols={
'body':box(-28.6,28.6,-72.6,-15.4,760.7,1171),
'nose':box(-30,30,-74,-14,835.7,1208),
'clamp':box(-30,30,-12.25,12.25,857,1261),
'plate':box(-76,76,-69,69,865,1310),
'case':box(-42.5,53.8,-42.5,42.5,877.7,1310)}
records=[]
def assess(sc,stage,key,q):
    con=sc.check(q)
    records.append(dict(stage=stage,id=key,hits=len(con),names=' '.join(con),vol=round(sum(con.values()),5)))
for k,v in vols.items():assess(base,'lower_400',k,v)
# Closer to a full hex-key shank plus compact handle. Check free end only, no gloved hand.
for group,prefix,classes in [
    ('motor','input_',{'fixed'}),('case','case_',{'fixed'}),('sleeve','socket_',{'fixed','stator'}),
    ('base','rib_',{'fixed','stator'}),('cover','cover_',{'fixed','stator'}),
    ('top','output_',{'fixed','stator','rotating'}),('lock','park_',{'fixed','stator','rotating','park'})]:
    parts={k:q for k,q in p.items()if (g.get(k)in classes or group in ('base','top','lock','cover')and k not in g) and (group in ('cover','top','lock')or not k.startswith(('U13_skin','U13_cover')))}
    # The purchased stage includes a turntable even before the bolts go home.
    parts['U13_turn']=h['U13_turn']
    # Pitch forks and slide are already in place when the platform is fitted.
    if group in ('top','lock'):
        parts.update({k:q for k,q in p.items()if g.get(k)=='carrier'})
    scene=Scene(parts,b)
    for k,q in t.items():
        if not k.startswith(prefix):continue
        x,y,z=q.Center().toTuple()
        lo,Z=bb(q)[[2,5]]
        s=-1 if group in ('motor','sleeve')else 1
        end=Z if s>0 else lo
        assess(scene,'stem',k,q)
        assess(scene,'handle',k,cz(15,*sorted([end,end+s*80]),x,y))
        if group in ('sleeve','motor'):
            # 150 AF3 blade option. Reserve 5 for insertion and length variation.
            assess(scene,'long_hex',k,cz(1.85,Z-145,Z,x,y))
            assess(scene,'long_handle',k,cz(75,Z-245,Z-145,x,y))
        # Continuous blank head insertion envelope, up to maximum diameter, over the intended pocket axis.
        index='U13_'+k
        actual=bb(h[index])
        length=max(actual[5]-actual[2],1)
        d=5 if prefix in ('rib_','park_')else 6 if prefix=='case_'else 4
        # Include travel to seat, omit screw itself. Shank enters a drilled clearance already occupied by the final thread proxy.
        top=(actual[2]+d if s<0 else actual[5]-d)
        radius={4:3.61,5:4.36,6:5.11}[d]
        held=cz(radius,*sorted([top,end+s*length]),x,y)
        con=scene.check(held,{index})
        records.append(dict(stage='transport',id=k,hits=len(con),names=' '.join(con),vol=round(sum(con.values()),5)))
emit(DOUT/'sequence.csv',records)
print('blocked',[r for r in records if r['hits']])

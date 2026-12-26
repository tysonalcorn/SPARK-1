"""R60. Pass S55 and G57 results directories. No site or control data."""
import sys,csv,math,itertools,hashlib
from pathlib import Path
from collections import Counter,defaultdict
s,g=map(Path,sys.argv[1:])
def table(p):return list(csv.DictReader(p.open()))
def a(n):return table(s/'route'/(n+'.csv'))
def b(n):return table(s/'out'/(n+'.csv'))
edges=a('segments')
assert len(set(r['key']for r in edges))==66
assert all(r['status']=='UNAVAILABLE'and r['release']=='0'for r in edges)
print('unavailable route rows',sorted(Counter(r['kind']for r in edges).items()))
outline=[(float(r['x_mm']),float(r['y_mm']))for r in a('outline')]
body=b('body')
actual={(float(r['x'+u]),float(r['y'+v]))for r in body for u,v in itertools.product('01',repeat=2)}
# This hull bounds projected parked component boxes for all signed headings, without arm extension.
for (x,y),(X,Y) in zip(outline,outline[1:]+outline[:1]):
    assert min(math.hypot(i-x,j-y)for i,j in actual)<1e-4
    assert min((X-x)*(j-y)-(Y-y)*(i-x)for i,j in actual)>-.01
print('body rows, outline points, dimensions mm',len(body),len(outline),*[round(max(float(r[k+'1'])for r in body)-min(float(r[k+'0'])for r in body),3)for k in 'xyz'])
def bounds(lo,hi):
    q=[]
    for x,y in outline:
        a=math.degrees(math.atan2(x,y))
        for t in (lo,hi,a-180,a,a+180):
            if lo<=t<=hi:q.append(x*math.sin(math.radians(t))+y*math.cos(math.radians(t)))
    return min(q),max(q)
for r in a('projection'):
    lo,hi=bounds(float(r['low_deg']),float(r['high_deg']))
    if r['leading_end']=='tail':lo,hi=-hi,-lo
    h=float(r['opening_mm'])/2-25
    shift={'axle':0,'reuse_nose_zero':31.85,'fixed_minimax':-(lo+hi)/2}[r['strategy']]
    assert max(abs(float(r[k])-val)for k,val in [('left_shift_mm',shift),('ymin_mm',lo),('ymax_mm',hi),('less_tracking10_mm',h-max(abs(lo+shift),abs(hi+shift))-10)])<1e-5
print('verified projection rows',len(a('projection')))
for w in [760.,812.8,900.]:
    for mode in ('axle','mirror31.85','repeat31.85','minimax'):
        def residual(t):
            m,M=bounds(-t,t)
            d={'axle':0.,'mirror31.85':31.85,'repeat31.85':31.85,'minimax':-(m+M)/2}[mode]
            # Returning tail-first without a turn flips travel-frame sign on the same world line.
            e=d if mode=='repeat31.85' else -d
            return w/2-35-max(-m-d,M+d,M-e,-m+e)
        x,y=0.,20.
        for _ in range(40):
            t=(x+y)/2
            if residual(t)>=0:x=t
            else:y=t
        print(w,mode,'symmetric yaw limit deg, 25+10 mm each side',round(x,3)if residual(0)>=0 else 'infeasible at zero','spare at 5 deg',round(residual(5),3))
# Separate revisions. Pair leading/trailing under identical CG and pivot perturbations.
summary=defaultdict(dict)
for r in b('elevator'):
    key=(int(r['direction']),float(r['offset']),r['profile'],float(r['grade']),r['failure'])
    tag=(r['dx'],r['dy'],r['skew'],r['phase'])
    assert tag not in summary[key]
    summary[key][tag]=int(r['feasible'])
for r in b('elevator_results'):
    group=summary[int(r['direction']),float(r['offset']),r['profile'],float(r['grade']),r['failure']]
    n=sum(q*group[x,y,z,'trailing']for (x,y,z,k),q in group.items()if k=='leading')
    assert n==int(r['paired27'])and len(group)==54
    if r['profile']=='stack' and float(r['grade'])==.02 and r['failure']=='all':
        print('S55 2% stack direction, signed rise, paired /27',r['direction'],r['offset'],n)
print('S55 leading/trailing groups',len(summary))
src={r['study_table']:r['sha256']for r in a('inputs')}
for k,p in [('G57-elevator','elevator'),('G57-edges','edge_loads')]:
    print(k,'same bytes as S55 route evidence',hashlib.sha256((g/(p+'.csv')).read_bytes()).hexdigest()==src[k])
z=Counter()
for r in table(g/'edge_loads.csv'):
    z[int(r['dr']),float(r['h']),float(r['grade'])]+=int(r['within'])*int(r['whole_path_geometry'])
for r in table(g/'elevator.csv'):
    assert z[int(r['dr']),float(r['h']),float(r['grade'])]==int(r['consistent'])
prev={(int(r['direction']),float(r['height']),float(r['grade'])):int(r['consistent'])for r in a('ref_G57')}
print('G57 consistent rows vs S55 route table, changes only',[(k,prev[k],z[k])for k in sorted(prev)if prev[k]!=z[k]])
for grade in (0.,.02):
    for h in (6.35,12.7,-6.35,-12.7):
        print('G57 matched stop grade, car minus landing, board nose/tail, alight nose/tail counts of 80',grade,h,z[1,h,grade],z[-1,h,grade],z[1,-h,grade],z[-1,-h,grade])

"""R61. Verify independent dimensional and offline filament comparisons, never execute machine instructions."""
import csv,re,sys,math
from pathlib import Path
p,s,g=map(Path,sys.argv[1:])
def rows(p,k):return list(csv.DictReader((p/(k+'.csv')).open()))
parts=rows(p,'slices37')+rows(p,'edge_slice37')
t=m=0
for r in parts:
    m+=float(r['g'])
    a,b,c=map(int,re.findall('[0-9]+',r['estimated']))
    t+=a*3600+b*60+c
    gap=min(float(r['minX']),float(r['minY']),256-float(r['maxX']),256-float(r['maxY']))-.35
    assert abs(gap-float(r['edge_less_035']))<.0001 and max(float(r['height']),256-gap)<256
assert len(set(r['id'] for r in parts))==10
print(len(parts),'slices g, h m s, edge mm',round(m,2),t//3600,t//60%60,t%60,round(min(float(r['edge_less_035'])for r in parts),3))
a=rows(p,'gaze37')
for r in a:assert abs(math.hypot(float(r['x']),float(r['y']))-float(r['e']))<.000001
print('gaze max offset mm, peak arrest N',round(max(float(r['e'])for r in a if r['share']=='0.5'),6),round(max(float(r['peak_abs_N'])for r in rows(p,'arrest37')),2))
for model in ['M','D']:
    b={r['axis']:float(r['mm'])for r in rows(s/'out','datum')if r['model']==model}
    print(model,'extent mm',*[round(b[x]-b[x.upper()],3)for x in 'xyz'])
    for r in rows(s/'out','spare'):
        if r['model']!=model:continue
        w=float(r['clear_width'])
        a=math.radians(float(r['absolute_yaw']))
        low=math.cos(a)*b['Y']-math.sin(a)*b['x']
        high=math.cos(a)*b['y']+math.sin(a)*b['x']
        assert abs(float(r['axle_spare'])-(w/2-35+low))<.0001
        assert abs(float(r['shift_spare'])-((w-high+low)/2-35))<.0001
for inf in ['0','1.5','2.5']:
    z=[float(r['min_gap'])for r in rows(g/'results','bridge_envelope') if r['width']=='50'and r['center']=='231'and r['inflation']==inf]
    assert len(z)==8
    print('150x50 Y231 growth, source min',inf,min(z))


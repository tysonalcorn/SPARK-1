# SPDX-License-Identifier: MIT
"""Isolated N40 trial only. Retain exterior. All geometry mm. No power or movement release."""
from model import *
from itertools import product
P=R|{k:v for k,v in N.items() if meta[k]['lot']in ('guide','finish')}
sleeve={k:v for k,v in N.items()if k.startswith(('heel_','cheek_')) or k in ('cassette_floor','top','back')}
def add(k,v,mat,g=None):
    assert k not in N
    put(k,v,mat,'N40-only',g)
# 300 x 171 x 144 tolerance reservation from EE44. 1 mm and 2 mm larger than catalog maxima in X, Y.
add('N40_case',b(-100,-85.5,250,200,85.5,394),'pack',11100)
add('N40_rear',b(-105.5,-77,253,-100.5,77,390),'liner')
# Case installed before the lid, not after the gates. Replace the four local frame pads.
for z,y in [(249,279),(359,397)]:
    add('N40_travel_beam'+str(z),b(202.75,-93,z,205,93,y),'al')
    add('N40_endpad'+str(z),b(200,-77,z+2,202.75,77,y-2),'liner')
for s in (-1,1):
    add('N40_side'+str(s),band(-98,86.5,251,198,93,393,s),'liner')
    for x in (-78,55,158):
        add(f'N40_base{s}_{x}',band(x,8,242.5,x+36,78,250,s),'liner')
        add(f'N40_lid{s}_{x}',band(x,8,395,x+36,78,402.5,s),'liner')
for z in (259,374):
    for s in (-1,1):add(f'N40_button{z}_{s}',band(205,16,z-8,208,78,z+8,s),'liner')
add('N40_exit',b(200,-43,282,228,43,356),'TBD',85)
add('N40_SB50',b(228,-40.65,306,259,40.65,351),'TBD',108)
add('N40_PP45',b(228,-40,281,259,40,302),'TBD',51)
X={k:v for k,v in N.items()if k.startswith('N40_')}
body={k:v for k,v in N.items()if not k.startswith(('N40_','bumper_'))and meta[k]['lot']in ('keeper','cover')}
moving=sleeve|{k:v for k,v in X.items()if not k.startswith('N40_button')}
scene=P|body|sleeve;check=[];report=[]
def run(tag,k,v,obs):
    n=len(check);bad=hits(v,k,obs,tag,check)
    report.append(dict(test=tag,part=k,targets=len(obs),booleans=len(check)-n,clashes=len(bad),ids=' '.join(bad),release=0))
    if bad:print(tag,k,len(bad),' '.join(bad)[:57],flush=True)
for k,v in X.items():
    run('seat',k,v,scene)
    scene[k]=v
D=500
def stretch(v):
    x=bb(v)[0];dx=bb(v)[3]-x
    f=[u for u in v.Faces() if abs(bb(u)[0]-x)<1e-6 and abs(bb(u)[3]-x)<1e-6]
    assert len(f)==1 and abs(f[0].Area()*dx-v.Volume())<.001
    return cq.Solid.extrudeLinear(f[0].outerWire(),f[0].innerWires(),(D+dx,0,0))
for k,v in moving.items():run('forward continuous',k,stretch(v),P)
for n,shift in enumerate([.5,3.5,12]):
    run('free translation challenge '+str(shift),'N40_case',X['N40_case'].translate((shift,0,0)),{k:v for k,v in moving.items()if 'beam' in k})
# Compression ignored. Challenge each beam separately as simply supported in weak bending.
def cg(M):
    wt=sum(meta[k]['g']for k in M)
    return [wt/1e3]+[sum(meta[k]['g']*q.Center().toTuple()[a]for k,q in M.items())/wt for a in range(3)]
wt,x,y,z=cg(moving)
stats=[]
for thick,height,mult in product([2.25,4],[30,38],[1,3]):
    F=11.1*9.80665*mult
    I=height*thick**3/12
    stats.append(dict(t=thick,height=height,gravity=mult,F=F,simple_span=186,I=I,MPa=F*186*thick/8/I,mm=F*186**3/48/69000/I,moving_kg=wt,x=x,z=z,neutral=210-x,release=0))
# Hypothetical independent receiver. Its two separated channels occupy side projection from x216.
# A 2 mm lead ramp over 40 mm avoids the earlier square face. No vertical compliance or anchor assumed.
shoes={}
for s in [-1,1]:
    v=cq.Workplane('XZ').polyline([(216,217),(726,217),(726,241),(256,241),(216,239)]).close().extrude(32).val()
    for h in (0,.1,-.1):
        q=v.translate((0,76 if s==1 else -44,h))
        lab=f'shoe{s}_{h}'
        run('aligned ramp',lab,q,P)
        run('ramp floor sweep',lab,q,{'floor':stretch(sleeve['cassette_floor'])})
        if h==0:shoes[lab]=q
for k,v in moving.items():run('sloped receiver straight',k,stretch(v),shoes)
for k in ['N40_exit','N40_SB50','N40_PP45']:
    for dy in (-25,25):run('lead sensitivity '+str(dy),k,X[k].translate((0,dy,0)),{n:v for n,v in scene.items()if n not in ('N40_case','N40_exit','N40_SB50','N40_PP45')})
for k,v in {'power':b(228,-79,306,259,79,351),'charge':b(228,-77,281,259,77,302)}.items():
    run('disconnect range only',k,v,{s:q for s,q in scene.items()if s not in ('N40_SB50','N40_PP45')})
outcsv('N40-tests',report);outcsv('N40-pairs',check);outcsv('N40-weak-axis',stats)
outcsv('N40-substitute',[meta[k]for k in X])
trip=out/'N40-alternate.step'
ordered=moving|{k:v for k,v in X.items()if k not in moving}|{k:v for k,v in body.items() if meta[k]['lot']=='keeper'}|shoes
cq.Compound.makeCompound(list(ordered.values())).exportStep(str(trip))
test=cq.importers.importStep(str(trip)).val().Solids()
assert len(test)==len(ordered)
for a,v in zip(ordered.values(),test,strict=True):assert v.isValid() and abs(a.Volume()-v.Volume())<.1
with zipfile.ZipFile(out/'N40-alternate.zip','w',zipfile.ZIP_DEFLATED)as f:
    f.write(trip,trip.name);f.writestr('order.txt','\n'.join(ordered)+'\n')
trip.unlink()
print('Total,changed,moving,CG,station',len(scene),len(X),len(moving),cg(moving),cg({k:v for k,v in ordered.items()if k not in shoes}))
print('records',len(report),len(check),len(ordered),flush=True)


"""Orthographic study views rasterized directly from the S35 CAD. Pillow with DejaVu Sans."""
import cadquery as cq
import numpy as np
from pathlib import Path
import csv,sys,zipfile,io
Z=(0,0,1)
D=Path(sys.argv[1])
with open(D/'views.csv')as f:rows=list(csv.DictReader(f))
def group(tag):
    with zipfile.ZipFile(D/'structure.zip')as z:
        shapes=cq.Shape.importBrep(io.BytesIO(z.read(tag+'.brep'))).Solids()
    return dict(zip([k['id']for k in rows if k['view']==tag],shapes,strict=True))
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
W=2048
Hpx=1536
paper=(247,248,244)
ink='#112f48'
accent='#be4918'
muted='#46637b'
im=Image.new('RGB',(W,Hpx),paper)
pen=ImageDraw.Draw(im)
def title(x,y,t,n=24,c=ink,b=False):
    font=ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
    pen.text((x,y),t,font=font,fill=c)
def unit(v):return v/np.linalg.norm(v)
@lru_cache(None)
def mesh(q):
    v,f=q.tessellate(.12,.27)
    return np.array([n.toTuple()for n in v])[np.array(f)]
def render(parts,area,center,scale,pose):
    # Four samples per pixel. Larger signed depth wins, independent of assembly ordering.
    x,y,w,h=area
    img=np.full((2*h,2*w,3),paper,dtype=np.uint8)
    depth=np.full((2*h,2*w),-1e12)
    front=unit(np.array(pose,dtype=float))
    right=unit(np.cross(Z,front))
    v=np.array([right,np.cross(right,front),front]).T
    for k,q in parts.items():
        rgb=(147,177,193)
        if k.startswith(('gate_','tie','stemnut','forkbolt','podbolt','archbolt','wheelbolt')):rgb=(237,106,35)
        if k.startswith(('G25_','liner','stemdisc')):rgb=(40,64,87)
        if k.endswith('_tire'):rgb=(36,44,52)
        if k.startswith(('fork_','runner','arch_','pod_')):rgb=(51,103,141)
        if k.startswith('A60'):rgb=(240,222,178)
        if k.startswith(('portal_','fork_R','fork_L','arch_','pod_','runner_L','runner_R')):rgb=(125,155,177)
        if k.startswith(('cage_','datum_C','lock_M8')):rgb=(38,93,133)
        if k in ('rear_receiver','front_saddle'):rgb=(18,137,126)
        if k=='tongue':rgb=(243,133,47)
        if k.startswith(('shank','lock_','front_-','front_1','rear_1','rear_-','gatebolt','pin','keeper')):rgb=(40,54,65)
        if k in ('floor','hood','A30','drawbar','isolation'):rgb=(245,223,177)
        if k=='fork' or k.startswith(('face_','cap_','lead_')):rgb=(92,83,67)
        tri=(mesh(q)-center)@v*scale*2+[w,h,0]
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        for a,nv in zip(tri,n):
            if nv[2]>=-1e-7:continue
            lo,hi=np.ceil(a.min(axis=0)).astype(int),np.floor(a.max(axis=0)).astype(int)
            x0=max(lo[0],0)
            x1=min(hi[0]+1,2*w)
            y0=max(lo[1],0)
            y1=min(hi[1]+1,2*h)
            if x1<=x0 or y1<=y0:continue
            p,r,s=a[0],a[1]-a[0],a[2]-a[0]
            xx=np.arange(x0,x1)[None,:]-p[0]
            yy=np.arange(y0,y1)[:,None]-p[1]
            u=(xx*s[1]-yy*s[0])/nv[2]
            t=(yy*r[0]-xx*r[1])/nv[2]
            z=p[2]+u*r[2]+t*s[2]
            buf=depth[y0:y1,x0:x1]
            mask=(t>=-1e-7)&(u>=-1e-7)&(t+u<=1.0000001)&(z>buf)
            buf[mask]=z[mask]
            shade=.57+.61*max(0,np.dot(unit(nv),unit(np.array([.3,.78,-.55]))))
            img[y0:y1,x0:x1][mask]=np.clip(np.asarray(rgb)*shade,0,255)
    im.paste(Image.fromarray(img).resize((w,h),Image.Resampling.LANCZOS),(x,y))



a,b,c=[group(k)for k in ('entry','retained','delta')]
pen.rectangle((0,0,W,168),fill=ink)
title(68,30,'SPARK-1    /    SYSTEMS    /    S35',23,'#a6d9da',True)
title(65,73,'Keeping the battery supported during service',53,'white',True)
for x,r,t in [(66,'#178f85','Crossmembers'),(476,'#ea822e','Removable support'),(987,'#336986','Independent catches'),(1544,'#e7c88d','Battery cassette')]:
    pen.rectangle((x,200,x+38,224),fill=r)
    title(x+55,195,t,25,ink,True)
pen.line((64,250,1984,250),fill='#ccd6dd',width=2)
pen.line((900,278,900,1325),fill='#ccd6dd',width=2)
title(66,282,'01   Chassis attachment',33,ink,True)
title(66,338,'The rear socket takes uplift. The forward saddle',24,muted)
title(66,375,'carries weight and two screws retain the tongue.',24,muted)
base={k:q for k,q in a.items() if k in c or k.startswith(('portal','tiebolt','pod_','podbolt','fork_L','fork_R','forkbolt'))}
render(base,(44,426,830,842),(135,0,492),.84,(.75,-1.42,.78))
title(66,1285,'Battery, catch frame and skin hidden for clarity.',24,muted)
title(960,282,'02   Cassette seated',33,ink,True)
title(960,337,'The catch rails require their own anchored support.',24,muted)
def cut(d):
    return {k:q for k,q in d.items() if not k.startswith(('portal','pod','fork_L','fork_R','forkbolt','stem','wheel','tiebolt','trim_','J24','T9_L1'))}
render(cut(a),(946,386,1042,355),(230,0,283),1.17,(.42,-1.5,.73))
pen.line((952,780,1984,780),fill='#ccd6dd',width=2)
title(960,815,'03   At 405 mm withdrawal',33,ink,True)
title(960,866,'Two pairs of stops bound travel in the parked model.',24,muted)
render(cut(b),(946,915,1042,355),(246,0,283),1.17,(.42,-1.5,.73))
title(965,1283,'100 mm',21,muted,True)
pen.rectangle((1082,1292,1199,1298),fill=ink)
title(1232,1283,'Views 02 and 03 share the same scale.',21,muted)
pen.rectangle((0,1364,W,Hpx),fill='#e7edec')
title(64,1393,'DIGITAL STUDY ONLY',24,accent,True)
title(64,1443,'The support can flex into the catches. Alignment, impact loads and anchorage need proof before any physical use.',27,ink)
im.save(D/'service.png')

with open(D/'anchor-ids.csv')as f:anchors={r['id']:int(r['index'])-1 for r in csv.DictReader(f)}
shapes=cq.importers.importStep(str(D/'anchors.step')).val().Solids()
anch={k:shapes[i]for k,i in anchors.items()}
assert len(anch)==len(shapes)
# The two surrogate G36 datum blocks are replaced by the drilled S35 lands.
assembly={k:q for k,q in cut(b).items()if not k.startswith('datum_C')}|anch
im=Image.new('RGB',(W,Hpx),paper)
pen=ImageDraw.Draw(im)
pen.rectangle((0,0,W,168),fill=ink)
title(68,30,'SPARK-1    /    SYSTEMS    /    S35',23,'#a6d9da',True)
title(65,73,'Separate supports for the battery catch rails',53,'white',True)
title(64,229,'01   Standalone supports',34,ink,True)
title(64,290,'Each side has four socketed columns and four anchor screws.',24,muted)
render(anch,(64,355,960,706),(351,0,183),1.39,(.86,-1.5,.75))
title(1060,229,'02   With the removable tongue',34,ink,True)
title(1060,290,'The chassis is hidden. The cassette is shown 405 mm out.',24,muted)
render(assembly,(1048,355,971,706),(259,0,183),1.03,(.86,-1.5,.75))
pen.line((69,1090,W-69,1090),fill='#ccd6dd',width=2)
title(65,1145,'What carries the load',30,ink,True)
title(66,1210,'Orange central support   /   attached to the chassis',24,muted)
title(66,1254,'Blue catches   /   attached to separate steel bases',24,muted)
title(1060,1145,'What the CAD leaves open',30,ink,True)
title(1060,1210,'Bottom plates represent fixture interfaces only.',24,muted)
title(1060,1254,'No foundation, alignment system or restraint is qualified.',24,muted)
pen.rectangle((0,1364,W,Hpx),fill='#e7edec')
title(64,1393,'DIGITAL STUDY ONLY',24,accent,True)
title(64,1443,'Independent anchors, loading under a jam and control of the sliding cassette all require verification.',27,ink)
im.save(D/'stand.png')

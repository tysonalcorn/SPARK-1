"""Assembly review, same orientation in four panels. Z-buffer from the original preceding study."""
from PIL import Image,ImageDraw,ImageFont
from core import *
Z=(0,0,1)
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
        if k.startswith(('rib_','beam_','skid','post')):rgb=(149,177,192)
        if 'gusset' in k or k.startswith(('tab_',)):rgb=(11,78,106)
        if k.startswith(('F39','carrier_plate','bench_plate')):rgb=(39,68,95)
        if k.startswith(('J11','Fit_IO14')):rgb=(244,233,206)
        if k.startswith(('Fit_T8_',)):rgb=(91,134,163)
        if k.startswith(('D39','face_M5','spacer_M5','T9','floor_M5'))or 'bolt' in k or k.endswith('_M5'):rgb=(221,95,21)
        if k.startswith(('C39',)):rgb=(31,159,141)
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




def pane(i,heading,thing,center,scale,pose,note,detail):
    x,y=54+997*(i%2),166+647*(i//2)
    pen.line((x,y,x+938,y),fill=muted,width=2)
    title(x,y+17,heading,30,ink,True)
    render(thing,(x,y+64,940,437),center,scale,pose)
    title(x,y+517,note,23,accent,True)
    title(x,y+556,detail,21,muted)
    width=round(50*scale)
    pen.line((x+931-width,y+603,x+931,y+603),fill=ink,width=4)
    title(x+860-width,y+590,'50 mm',17,ink)

p=readin(D/'parts.csv',D/'Fixture39.zip')
g={r['id']:r['group']for r in read(D/'parts.csv')}
title(56,35,'SPARK-1    /    S39      •      STATIONARY TORSO     /     FIT REVIEW',39,ink,True)
title(56,92,'Eight full-size panels  •  Looking from the rear left  •  External restraint and table omitted  •  No physical release',25,muted)
base=[0,0,508]
pose=[-1,.63,.41]
def take(*a):return {k:v for k,v in p.items() if g[k]in a}
f=take('base','frame','bracket')
pane(0,'01     Plate, skids and open rails',f,base,.531,pose,'300 × 300 mm base   /   657 mm posts','Four outer holes reserve bench anchors. Fix the front lugs early.')
m={**f,**take('carrier','tab','mount','stop')}
pane(1,'02     Carrier and sixteen panel seats',m,base,.531,pose,'Fit recessed screws before the controller gauge.','Blue tabs support the panels. Each tab has two slot fasteners.')
q={k:v for k,v in m.items() if (bb(v)[2]<575 and bb(v)[5]>380)}
q.update({k:v.translate((-110,0,1)) for k,v in take('controller').items()if k.startswith('C39')})
pane(2,'03     Rear opening   /   detail',q,[-75,0,473],1.5,[-1,.46,.26],'Teal shows the unpowered size gauge, 110 mm back.','Keep the wiring corridor clear. Align to the plate before fastening.')
pane(3,'04     Two removable panel bands',p,base,.531,pose,'Four quarters per band   /   0.80 mm horizontal joint','No battery, wheels, head, arm, tray or live electronics on this stand.')
title(56,1480,'GEOMETRY REVIEW ONLY     /     SPARK-1     •     Socially Perceptive All-Purpose Robot Kit',21,muted,True)
im.save(D/'sequence.png')
im.resize((1024,768)).save(Path(sys.argv[1])/'proof.png')

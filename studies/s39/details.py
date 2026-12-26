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
title(56,35,'SPARK-1    /    S39      •      CONNECTIONS     /     FIT REVIEW',39,ink,True)
title(56,92,'Detail views from the assembled solids    •    Drawings for review only    •    Section cuts and axial separations shown',25,muted)
u={k:v for k,v in p.items()if g[k]=='carrier' and bb(v)[1]>0}
b={k:v for k,v in u.items() if k.startswith(('F39_rail','F39_lug','F39_slot','F39_foot'))}
part={}
for k,v in b.items():
    v=v.intersect(box(5,35,396,63,85,476))
    if k.startswith('F39_foot'):v=v.translate((0,0,8))
    if k.startswith('F39_lugbolt'):v=v.translate((0,0,22))
    if k.startswith('F39_rail'):v=v.translate((-23,0,0))
    part[k]=v
pane(0,'A     Front lug   /   exploded',part,[28,63,426],6.1,[-1,.6,.65],'M4 taps sit 9 mm to either side of the M5 axis.','Move the two taps off the transverse drill. The old single tap is gone.')
part={k:v for k,v in p.items() if k.startswith(('carrier_plate','face_M5','F39_column')) and bb(v)[4]>0}
part={k:v.intersect(box(-4,31,492,48,92,541))for k,v in part.items() if bb(v)[5]>492}
part={k:v.translate((-18,0,0))if k.startswith('face') else v for k,v in part.items()}
pane(1,'B     Rear-facing seat   /   upper left',part,[8,62,514],6,[-1,.84,.32],'M5 × 16    /    Ø10 head    /    3 mm key witness','Nominal 0.10 mm recess. Check the delivered taper and under-head radius.')
part={k:v for k,v in p.items()if 'U0_rear_L_0' in k}
part['post']=p['post-1_1'].intersect(box(-87,110,484,-47,148,526))
part['J11']=p['J11_SL_panel'].intersect(box(-80,160,484,-44,171,526))
split={}
for k,v in part.items():
    dy=0 if k=='post'or 'nut' in k else 40 if k.startswith(('J11','T9')) else 30 if k.startswith('spacer') else 18
    split[k]=v.translate((0,dy,0))
pane(2,'C     Panel seat   /   separated',split,[-62,162,505],6.1,[-1,.64,.33],'Rear M4 stud through the post. M3 enters from outside.','A pair of recessed M5 screws locates the tab against the slot face.')
section={}
for k,v in part.items():
    a=v.intersect(box(-98,102,478,-62,180,532))
    if len(a.Solids()):section[k]=a
pane(3,'D     Panel seat   /   center section',section,[-62,142,505],8,[1,0,0],'Z505    /    0.30 mm nominal radial stud clearance','The outer thread and the rear stud have a 4 mm solid divider.')
title(56,1480,'GEOMETRY REVIEW ONLY     /     SPARK-1     •     No supplier, torque or physical qualification',21,muted,True)
im.save(D/'details.png')
im.resize((1024,768)).save(Path(sys.argv[1])/'detail.png')

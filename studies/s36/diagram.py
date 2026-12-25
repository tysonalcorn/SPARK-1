"""Assembly review, same orientation in four panels. Z-buffer from the original preceding study."""
from PIL import Image,ImageDraw,ImageFont
from readback import *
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
        if k.startswith(('hook','hoopbolt','seat_','endbolt_','tiebolt','bush','T9_L1_leaf')):rgb=(242,116,35)
        if k.startswith(('tie-','tie1','angle','bridge','column','reserve','J24_return')):rgb=(24,87,122)
        if k.startswith(('mattress','pad','sidepad','nose_','tail_','endliner')):rgb=(43,58,69)
        if k.startswith(('sole',)):rgb=(11,149,135)
        if k=='N40':rgb=(246,175,87)
        if k=='S36_apron':rgb=(222,211,191)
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



with zipfile.ZipFile(D/'contact.zip')as z:
    fixtures=dict(zip([r['id']for r in read(D/'fixtures.csv')],cq.Shape.importBrep(io.BytesIO(z.read('contact.brep'))).Solids(),strict=True))
group={q['id']:q['group']for q in read(D/'hardware.csv')}
def combine(*args):
    return {k:q for k,q in body.items()if group.get(k)in args}
base=combine('core')
for k in ['portal_L','portal_R']:
    base[k]=body[k].intersect(cq.Solid.makeBox(500,400,123,(-250,-200,140)))
base.update({k:q for k,q in body.items()if k.startswith('tiebolt_')})
bay=base|combine('deck')
hoop=bay|combine('energy','fit liner','hoop')
cover=hoop|combine('shell')|{k:q for k,q in body.items()if k.startswith(('J24_returnR0','J24_returnL0','J24_returnR1','J24_returnL1','T9_L1_leaf_'))}
pen.rectangle((0,0,W,150),fill=ink)
title(48,25,'S36    /    Lower chassis and pack retention',46,'white',True)
title(48,92,'CAD sequence review     •     Same scale and orientation     •     Both side frames cut at Z263 for clarity',25,'#b2d5e8')
for x,y,tag,desc,parts,o in [
 (38,179,'01    External support interfaces','Teal feet, blue backup pads and orange hooks are contact gauges.',base|fixtures,110),
 (1042,179,'02    Deck access before enclosure','Four orange M6 seats reach metal ties through bored ribs and sleeves.',bay,208),
 (38,799,'03    Fixed envelope and bridges','Use a separate inert mass for review. Nuts need access from below.',hoop,288),
 (1042,799,'04    Front service cover','Four returns carry the panel. Connector and guard fit remain open.',cover,288)]:
    title(x+9,y,tag,32,ink,True)
    title(x+9,y+47,desc,23,muted)
    render(parts,(x+10,y+93,933,488),(35,0,o),1.29,(1,-1.45,.84))
pen.line((1024,180,1024,1402),fill='#bbcbd2',width=2)
pen.line((45,774,2000,774),fill='#bbcbd2',width=2)
pen.rectangle((0,1414,W,1536),fill=ink)
title(47,1435,'HOLD     /     No assembly or power release',30,'#ffad68',True)
title(47,1481,'Bench anchorage, independent capture, actual cells, lead dressing and cable isolation are outside this drawing.',23,'white')
im.save(D/'stages.png')
im.thumbnail((916,687))
im.save(Path(sys.argv[1])/'stages.jpg',quality=90)

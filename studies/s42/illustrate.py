"""Assembly review, same orientation in four panels. Z-buffer from the original preceding study."""
from PIL import Image,ImageDraw,ImageFont
from model import *
from functools import lru_cache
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
        if k.startswith(('end_','cap_','T_interface','nut_')):rgb=(30,59,90)
        if k.startswith(('bed_P','shoe_P')):rgb=(13,145,139)
        if k.startswith(('bed_S','shoe_S','T_')) and k!='T_interface':rgb=(233,122,42)
        if k.endswith('_nut')and not k.startswith('T_'):rgb=(13,145,139)
        if k in ('sample230','second230'):rgb=(135,170,193)
        if k.startswith(('stop_','caul','lower')):rgb=(204,144,81)
        if k.startswith(('upper','upright','arm','reach','stem','rail')):rgb=(190,66,30)
        if k in ('section_96','worktop'):rgb=(241,218,185) if k=='section_96' else (212,224,221)
        if k.startswith(('fit_','pad','nut_','F39_lug1','F39_lug-1')):rgb=(12,115,129)
        if k.startswith(('dog','under')):rgb=(0,136,116)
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
            shade=.64+.52*max(0,np.dot(unit(nv),unit(np.array([.3,.78,-.55]))))
            img[y0:y1,x0:x1][mask]=np.clip(np.asarray(rgb)*shade,0,255)
    im.paste(Image.fromarray(img).resize((w,h),Image.Resampling.LANCZOS),(x,y))




def panel(name,items,c,s,d,w=1140,h=680):
    global im
    im=Image.new('RGB',(w,h),paper)
    render(items,(0,0,w,h),c,s,d)
    im.save(D/(name+'.png'))
    print(name,len(items),flush=True)
def get(n):return readin(D/(n+'.csv'),D/(n+'.zip'))
def turn(a,i=1):
    q=a.rotate((0,0,0),(0,1,0),-90)
    return q if i==1 else q.rotate((0,0,0),(1,0,0),180)
def make():
    p={k:turn(v)for k,v in get('corner').items()}
    panel('joint',p,[-71,69,-6],2.04,[.32,1,1.6],1020,907)
    panel('cornerDetail',{k:v for k,v in p.items() if k in ('sample230','second230','gusset','a_M5','b_M5','a_nut','b_nut','worktop')},[-4,6,0],9,[-1,.6,.9],880,600)
    panel('seat',{k:v.rotate((0,0,0),(1,0,0),90).rotate((0,0,0),(0,0,1),90)for k,v in get('local').items()},[685,-62,124],3.4,[.18,-1,.89],1000,672)
    for i,d in [(1,'front'),(-1,'back')]:
        src=get(d)|get(d+'-dogs')
        frame={k:turn(v,i)for k,v in src.items()}
        if i==1:
            env={k:v for k,v in frame.items() if k not in face(1)}
            panel('assembled',env,[-536,0,8],1.52,[.18,-1,.91],1280,774)
            panel('whole',frame,[-560,0,12],1.05,[.18,-1,1.13],1360,886)
            panel('jaw',{k:v for k,v in env.items()if bb(v)[1]<50 and bb(v)[3]>-400},[-303,-143,-17],3.20,[-.98,-.55,.45],1040,760)
        panel(d,frame,[-536,0,8],1.52,[.18,-1,.91],1280,774)
if __name__=='__main__':make()


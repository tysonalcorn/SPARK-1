"""Section drawing from the redistributed change set only. Inert study."""
from shared import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch,Rectangle
from matplotlib.path import Path as Trace
stock=option()
ink='#142e45';accent='#b6481a';ice='#c8deea';navy='#547897';orange='#ed9057';teal='#45a59d'
fig=plt.figure(figsize=(16,9.2),facecolor='#fafaf8')
def txt(x,y,s,size=12,c=ink,b='normal'):
    fig.text(x,y,s,size=size,color=c,weight=b,va='top',fontname='DejaVu Sans')
def block(x,y,w,h,c):
    fig.add_artist(Rectangle((x,y),w,h,transform=fig.transFigure,facecolor=c,zorder=-1))
def draw(ax,y,x0,x1,z0,z1,items):
    face=cq.Face.makePlane(2000,2000,basePnt=(0,y,0),dir=(0,1,0))
    ax.set_xlim(x0,x1);ax.set_ylim(z0,z1);ax.set_aspect('equal');ax.axis('off')
    for k,c in items:
        cuts=stock[k].intersect(face).Faces()
        assert cuts,k
        for f in cuts:
            pieces=[]
            for j,w in enumerate([f.outerWire(),*f.innerWires()]):
                v,_=w.sample(.008)
                coords=np.array([(p.x,p.z)for p in v])
                x,z=coords.T
                if (sum(x*np.roll(z,-1)-z*np.roll(x,-1))>0)==(j>0):coords=coords[::-1]
                pieces.append(Trace(np.vstack([coords,coords[:1]]),closed=True))
            ax.add_patch(PathPatch(Trace.make_compound_path(*pieces),facecolor=c,edgecolor=ink,linewidth=.75))
def note(ax,tip,pos,s,align='left'):
    ax.annotate(s,xy=tip,xytext=pos,bbox=dict(facecolor='white',edgecolor='none',pad=1.6),ha=align,va='center',fontsize=10.3,color=ink,fontweight='medium',arrowprops=dict(arrowstyle='-',lw=.94,color='#223846',shrinkA=4,shrinkB=1))
    ax.plot(*tip,marker='o',ms=3,color=ink)
block(.045,.959,.91,.004,accent)
txt(.045,.936,'SPARK-1    /    S31                                      DIRECT SIDE PLATES    •    STUDY ONLY    /    mm',11,accent,'bold')
txt(.045,.889,'What replaces the split wheel carrier?',26,ink,'bold')
txt(.045,.831,'A pair of flat plates spans each wheel pod. Four large bolts cross each gap through steel sleeves. The outboard plate carries the motor.',12)
for x in [.045,.510]:block(x,.222,.446,.552,'white')
txt(.058,.755,'01    Motor mounting plate',17,ink,'bold')
txt(.058,.715,'Left wheel   /   section at Y 203   /   front to the right',10,accent,'bold')
txt(.523,.755,'02    Rear bolt and shell conflict',17,ink,'bold')
txt(.523,.715,'Left side   /   section at X −94   /   outboard to the right',10,accent,'bold')
a=fig.add_axes([.052,.235,.432,.45])
draw(a,203,-215,198,-28,226,[('D31_L_outer',ice)]+[(k,orange)for k in stock if k.startswith('D31_L_')and k.endswith('_screw')])
from matplotlib.patches import Circle
a.add_patch(Circle((-8,70.5),70.5,fill=False,ec=navy,linestyle='--',lw=1.45))
for x,z in stations:a.add_patch(Circle((x,z),9.7,fill=False,ec=accent,lw=1))
a.annotate('',xy=(94,192),xytext=(-94,192),arrowprops=dict(arrowstyle='<->',color=ink))
for x in [-94,94]:a.plot([x,x],[171,199],color=ink,lw=.7)
a.text(0,198,'188',ha='center',size=10.5,color=ink)
note(a,(-45,93),(-112,87),'Motor M8','right')
note(a,(43,124),(121,97),'Main M12')
note(a,(-182,155),(-145,119),'Caster block','right')
note(a,(56.5,42),(100,34),'Tire envelope')
a=fig.add_axes([.517,.235,.432,.45])
colors={'inner':teal,'outer':ice,'sleeve0':navy,'main0_nut':'#998370','main0_seat':ink,'main0_back':ink,'main0_screw':orange}
items=[]
for k,c in colors.items():
    k='D31_L_'+k
    stock[k]=stock[k].rotate((0,0,0),(0,0,1),-90)
    items.append((k,c))
stock['panel']=donor()['T8_L0_rear_L'].rotate((0,0,0),(0,0,1),-90)
draw(a,94,83,249,128,224,items+[('panel','#ce4137')])
note(a,(138,171),(106,194),'Inner plate','center')
note(a,(167,165.5),(169,189),'Steel sleeve','center')
note(a,(203,166),(222,186),'Outer plate','center')
note(a,(126,150),(97,137),'M12 nut','center')
note(a,(177,157),(178,137),'M12 × 100','center')
txt(.048,.196,'WHEEL CLEARANCE',11,accent,'bold')
txt(.048,.165,'The four motor holes stay in place. Two lower bolt heads\ntouch the maximum tire envelope on each side.',11.5)
txt(.514,.196,'REAR PANEL   /   RED',11,accent,'bold')
txt(.514,.165,'The retained lower panel cuts through the new hardware.\nThe same five conflicts occur on the opposite side.',11.5)
block(.045,.089,.91,.0012,navy)
txt(.045,.067,'REJECTED FOR BUILD    /    CAD sections at different scales. Threads simplified. Upper post bearing and support loss also fail.',10.6,ink,'bold')
fig.savefig(D/'direct.png',dpi=135)

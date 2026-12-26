"""Geometry and evidence figures. Matplotlib. No manufacturer illustrations."""
from mobility import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle,Circle
from matplotlib.lines import Line2D
import csv
def rows(name):return list(csv.DictReader((R/(name+'.csv')).open()))
navy='#17364a';teal='#087861';gold='#c7501a';light='#d8e8eb';steel='#386682'
def sheet(title):
    fig=plt.figure(figsize=(13,7),facecolor='white')
    fig.text(.04,.923,'SPARK-1     /     G42',color=teal,fontsize=13,fontweight='bold')
    fig.text(.04,.849,title,color=navy,fontsize=23,fontweight='bold')
    fig.text(.96,.923,'DIGITAL REVIEW     •     HOLD',color=gold,fontsize=11,fontweight='bold',ha='right')
    return fig
def txt(x,y,t,**kw):fig.text(x,y,t,fontsize=10.5,color=navy,**kw)
fig=sheet('A level test cell changes the mobility question')
A=fig.add_axes([.05,.34,.50,.44]);A.set_aspect('equal');A.set_xlim(-3.08,3.08);A.set_ylim(-1.6,1.6);A.axis('off')
A.add_patch(Rectangle((-3,-1.5),6,3,fc='#f4f7f8',ec=navy,lw=2))
r=1.22722663
for x in (-1,1):A.add_patch(Circle((x,0),r,fc=light,ec='none'))
A.add_patch(Rectangle((-1,-r),2,2*r,fc=light,ec='none'))
A.plot([-1,1],[0,0],ls='--',color=navy,lw=2)
for x in (-1,1):
    A.add_patch(Rectangle((x-.315,-.29),.63,.58,fc=teal,ec='white'))
    A.add_patch(Circle((x,.2645),.037,color=gold))
A.text(0,.3,'2 m straight',fontsize=11,color=navy,ha='center',fontweight='bold')
A.text(0,-.86,'Fault sweep allowance',color=steel,ha='center')
A.text(0,1.30,'6 × 3 m closed area',fontsize=10,ha='center',color=navy)
txt(.052,.28,'Teal boxes show the 630 × 580 mm study envelope.')
txt(.052,.229,'The blue band bounds a pivot and assumed drift only.')
txt(.052,.178,'It provides no person clearance or guaranteed stopping distance.')
L=fig.add_axes([.61,.35,.34,.39]); cases=[t for t in rows('restriction')if float(t['erosion'])==.04 and t['base']=='base worst']
v=[float(t['max_axis_accel'])for t in cases]
L.barh([3,2,1,0],v,color=[steel,steel,teal,teal],height=.54)
for i,(t,k) in enumerate(zip(cases,v)):
    L.text(.05,3-i,t['upper'],fontsize=10,color='white',va='center',fontweight='bold')
    L.text(k+.035,3-i,f'{k:.2f}',fontsize=10,va='center',color=navy)
L.axvline(2.4,color=gold,ls='--');L.text(2.37,3.54,'2.4',ha='right',color=gold)
L.set_xlim(0,2.54);L.set_ylim(-.45,3.85);L.set_yticks([]);L.spines[['top','left','right']].set_visible(False)
L.set_title('Acceleration at 20 mm residual edge margin',loc='left',fontsize=11,fontweight='bold',color=navy)
L.set_xlabel('Single-axis screen, m/s²',fontsize=10)
txt(.6,.22,'The taller the load, the less acceleration margin remains.')
txt(.6,.171,'The dashed line is a catalog maximum, not a stop rating.')
txt(.04,.058,'Assumptions include a 40 mm reduction in support on each edge, 411 mm base CG height and no applied arm force.')
fig.savefig('cell.png',dpi=125)
fig=sheet('A 16 mm change in workpiece location')
A=fig.add_axes([.035,.29,.57,.51]);A.set_aspect('equal');A.axis('off')
A.set_xlim(-23,1120);A.set_ylim(-395,395)
A.add_patch(Rectangle((-6.5,-359),1102,718,fc=light,ec=navy))
for i,j in product(range(-5,6),range(-3,4)):
    A.add_patch(Circle((544.5+96*i,96*j),10,fc='white',ec=steel,lw=.35))
for y in [-125,125]:A.add_patch(Rectangle((208,y-10),657,20,fc=navy))
for z in [218,415,855]:A.add_patch(Rectangle((z-10,-115),20,230,fc=navy))
for i,j in product((-1,1),repeat=2):
    A.plot([544.5+i*288,544.5+i*244],[192*j,125*j],lw=5,color=teal,solid_capstyle='round')
for y,z in [(-96,-96),(96,-96),(-96,192),(96,192),(0,-384),(0,-96)]:
    A.add_patch(Circle((544.5+z,y),13.49,fc=gold))
A.text(544.5,232,'657 × 270 mm lower ladder',color=navy,ha='center',fontweight='bold')
txt(.052,.215,'Teal spans indicate clamp locations. Orange circles mark stop gauges.')
txt(.052,.164,'Upper hardware omitted. Verify the actual hole grid and workpiece seating.')
L=fig.add_axes([.64,.32,.31,.42])
for scope,c in [('nominal',teal),('combined',steel),('stress',gold)]:
    k=[t for t in rows('phase') if t['condition']==scope and 526<=float(t['z0'])<=562]
    L.plot([float(t['z0'])for t in k],[float(t['min_mm'])for t in k],label=scope,color=c,lw=2)
L.axhline(0,ls=':',color=navy);L.axvline(544.5,ls='--',color=navy)
L.legend(frameon=False,fontsize=9);L.set_xlabel('Table grid center along Z (mm)');L.set_ylabel('Minimum hole to rail margin (mm)')
L.set_title('Continuous support sensitivity',color=navy,fontsize=12,fontweight='bold');L.spines[['top','right']].set_visible(False)
txt(.633,.17,'Combined margin at 544.5 mm is only 0.429 mm.')
txt(.04,.059,'This alignment screen does not rate a clamp, secure an upper rib or establish safe transfer. A continuously supported single layer comes first.')
fig.savefig('shop.png',dpi=125)

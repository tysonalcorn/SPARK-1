"""Orthographic extents from ordered solid records. No production dimensions."""
from pathlib import Path
import csv,hashlib,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
r=Path('results')
tower=Path(sys.argv[1])/'tower.csv'
assert hashlib.sha256(tower.read_bytes()).hexdigest()=='fb551b281f560124e77376ff85abbc3edd4a2a54cc51b368f00352b073709430'
def records(p):
    with p.open()as f:return list(csv.DictReader(f))
s=records(tower);c=records(r/'Cradle.csv');f=records(r/'Footing.csv')
navy='#162f45';mint='#007769';orange='#c9531c';light='#b0c2cd';gray='#415f74';cream='#f4f6f4';pink='#f5deca'
fig=plt.figure(figsize=(14,8),facecolor='white')
fig.text(.04,.929,'SPARK-1    /    G41',color=mint,fontsize=13,fontweight='bold')
fig.text(.04,.865,'Where the restraint loads go',color=navy,fontsize=24,fontweight='bold')
fig.text(.96,.928,'STATIONARY STUDY     •     HOLD',color=orange,fontsize=12,fontweight='bold',ha='right')
def ax(bounds,view):
    a=fig.add_axes(bounds);a.axis('off');a.set_aspect('equal')
    a.set_xlim(-310,310)
    a.set_ylim(*((95,950)if view==2 else(-230,230)))
    return a
A=ax([.026,.113,.343,.704],2);B=ax([.408,.373,.53,.438],1)
def rect(a,rows,pick,j,col,edge='white',z=1,lw=.6):
    for row in rows:
        k=row['id']
        if not pick(k,row):continue
        v=list(map(float,row['bounds'].split()))
        a.add_patch(Rectangle((v[0],v[j]),v[3]-v[0],v[j+3]-v[j],facecolor=col,edgecolor=edge,lw=lw,zorder=z))
for a,j in [(A,2),(B,1)]:
    rect(a,c,lambda k,t:k=='T_interface',j,light)
    rect(a,s,lambda k,t:k=='bench_plate',j,'#e7edf0',navy,2)
    rect(a,s,lambda k,t:t['group']=='frame' or k.startswith('skid'),j,navy,'white',3,.32)
    rect(a,c,lambda k,t:k.startswith('shear') or (j==2 and k.startswith(('jaw','yblock'))),j,orange,'white',4)
    rect(a,c,lambda k,t:k.startswith('leg'),j,mint,'white',4)
    rect(a,f,lambda k,t:k.startswith('rail'),j,'#9accc7',mint,2)
    rect(a,f,lambda k,t:k.startswith('face'),j,cream,mint,2)
rect(A,c,lambda k,t:k.startswith(('end','under','upper','Ytie')),2,mint,'white',5)
rect(A,f,lambda k,t:k.endswith(('bolt','nut')),2,gray,'white',6,.3)
for rows,pick,color,radius in [(f,lambda k:k.endswith('bolt'),mint,7),(s,lambda k:k.startswith('T_')and k.endswith('bolt'),navy,7),(c,lambda k:k.startswith(('base','Sx','Sy')),navy,3.2)]:
    for row in rows:
        if not pick(row['id']):continue
        x,y,_,X,Y,_=map(float,row['bounds'].split())
        B.add_patch(Circle(((x+X)/2,(y+Y)/2),radius,fc=color,ec='white',lw=.25,zorder=7))
A.text(0,924,'2 mm gaps at the upper ring',ha='center',fontsize=10,color=orange,fontweight='bold')
A.text(0,540,'S41',ha='center',fontsize=11,color=navy,fontweight='bold')
B.text(0,0,'300 × 300',ha='center',va='center',color=navy,fontsize=10,fontweight='bold')
B.text(0,210,'12 new side anchors    /    4 existing center anchors',ha='center',fontsize=10,color=gray)
fig.text(.198,.093,'FRONT    /    460 mm post centers',ha='center',color=navy,fontweight='bold',fontsize=11)
fig.text(.673,.361,'PLAN    /    564.4 mm across the rail pair',ha='center',color=navy,fontweight='bold',fontsize=11)
for i,(name,description,col)in enumerate([('Primary','S41 tower and local table. Independent substrate required.',navy),('Secondary','Twin bridges on separate rails. Lost support remains unqualified.',mint),('Contacts','Stops and jaws. A single M6 can exceed its proof load.',orange)]):
    y=.28-.061*i;fig.text(.416,y,name,color=col,fontsize=11,fontweight='bold')
    fig.text(.505,y,description,color=navy,fontsize=10.5)
fig.text(.04,.03,'CAD extents of selected solids only. Skin, heads, tooling and host structure omitted. No build or loading release.',color=gray,fontsize=10)
fig.savefig('footing.png',dpi=140)

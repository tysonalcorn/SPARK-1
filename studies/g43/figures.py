# SPDX-License-Identifier: MIT
"""Offline original engineering figures, independent of the numerical replay."""
from common import *
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.lines import Line2D
import numpy as np
blue='#122F49';teal='#007E80';amber='#B54311';gold='#F08A37';pale='#E6F0F3';dark='#354F63'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':pale,'text.color':blue,'axes.labelcolor':dark,'xtick.color':dark,'ytick.color':dark})
def title(fig,word,sub):
    fig.text(.045,.92,word,weight='bold',fontsize=18)
    fig.text(.045,.865,sub,fontsize=11,color=dark)
def make(p):
    p=Path(p)
    def load(n):return read((p/'results'/(n+'.csv')).read_bytes())
    fig=plt.figure(figsize=(12,6.2),facecolor='white')
    title(fig,'The extra payload fits on paper. Its height sets the limit.','Apollo 2.0  /  40 kg base + neck, three bare actuators, adapter and partial torso   •   digital comparison only')
    a=fig.add_axes([.1,.22,.41,.51]);a.grid(axis='x',color=pale);a.set_axisbelow(True)
    a.axvline(300,color=amber,linestyle='--');a.text(300,3.56,'Recommended limit',ha='center',color=amber,fontsize=9)
    for i,k in enumerate(['N60','N50','N40','none']):
        r=[row for row in load('installed_balance') if row['pack']==k and row['added_height']=='0']
        for col,delta,c in [('cg',.09,teal),('cg_if_extra5kg_800',-.11,blue)]:
            x=[float(m[col]) for m in r];a.plot(x,[i+delta]*2,color=c,lw=5,solid_capstyle='round')
            a.text(max(x)+1.9,i+delta,f'{min(x):.0f}–{max(x):.0f}',fontsize=8,va='center',color=c)
    a.set(xlim=(285,368),ylim=(-.58,3.45),yticks=range(4),yticklabels=['2,880 Wh','2,400 Wh','1,920 Wh','No pack'],xlabel='Combined CG height (mm)')
    a.legend([Line2D([],[],color=c,lw=4)for c in [teal,blue]],['Partial ledger','Plus 5 kg at 800 mm'],loc='upper center',ncol=2,bbox_to_anchor=(.5,-.19),frameon=False,fontsize=9)
    b=fig.add_axes([.603,.22,.35,.51]);b.set_axisbelow(True);b.grid(axis='y',color=pale);x=np.arange(3)
    for off,c,key in [(-.175,teal,'flat_count'),(.175,gold,'paired_lip_count')]:
        y=[]
        for d in [.55,.65,.75]:
            r=[q for q in load('support_match') if float(q['driven'])==d and q['ch']=='12' and q['extra']=='20' and q['df']=='1']
            y.append(sum(int(q[key])for q in r))
        b.bar(x+off,y,width=.33,color=c);[b.text(i+off,v+6,str(v),ha='center',color=dark,weight='bold') for i,v in enumerate(y)]
    b.set(xticks=x,xticklabels=['55%','65%','75%'],ylim=(0,296),xlabel='Weight carried by driven wheels',ylabel='Screened cases meeting conditions / 256')
    b.legend(['Level stop','Also 6.35 mm lip'],loc='upper center',ncol=2,bbox_to_anchor=(.5,-.19),frameon=False,fontsize=9)
    fig.text(.60,.795,'Separate alternative  /  95.24 kg modular layout',fontsize=11,weight='bold')
    fig.text(.045,.019,'Left bars exclude unlisted hardware. The right-hand counts assume ideal two-sided braking, μ = 0.35 and a passive leading caster.',fontsize=9,color=dark)
    fig.savefig(p/'comparison.png',dpi=155);plt.close(fig)
    fig=plt.figure(figsize=(12,6.2),facecolor='white')
    title(fig,'A shoulder fixes the gap without tightening onto the rail','S43 detached samples  /  G43 shop-only restraint study  •  no load rating, transfer or drilling release')
    a=fig.add_axes([.047,.13,.42,.65]);a.set(aspect='equal',xlim=(-49,285),ylim=(-37,289));a.axis('off')
    def rect(ax,x,y,w,h,c,stroke='none',**kwargs):ax.add_patch(Rectangle((x,y),w,h,facecolor=c,edgecolor=stroke,**kwargs))
    rect(a,-37,-27.4,304.8,304.8,pale);rect(a,0,0,230,20,blue);rect(a,0,20,20,230,blue)
    rect(a,19,19,21,31,teal);rect(a,52.35,-5,126,30,'none',amber,linewidth=1.8,linestyle='--')
    for x,y in [(24,10),(115,10),(205,10),(10,78),(10,145),(10,223)]:a.add_patch(Circle((x,y),8,fc=gold,ec='white'))
    a.text(42,226,'Corner coupon',weight='bold',fontsize=12)
    a.text(42,204,'Three retainers per loose rail',fontsize=10)
    a.text(42,181,'Only the lower rail is present\nin the panel coupon.',fontsize=10)
    a.annotate('Panel blocks this driver.\nFit the keeper first.',xy=(115,15),xytext=(70,100),arrowprops=dict(arrowstyle='->',color=amber),color=amber,fontsize=10)
    b=fig.add_axes([.515,.14,.46,.64]);b.set(aspect='equal',xlim=(-21,31),ylim=(-16.6,34));b.axis('off')
    rect(b,-18,-12.7,36,12.7,pale);rect(b,-3,-11.25,6,11.25,dark);rect(b,-4,0,8,25,dark);rect(b,-6.5,25,13,5.4,dark);rect(b,-2,28.4,4,2,'white')
    for s in [-1,1]:
        rect(b,4.7*s,0,5.3*s,20,blue);rect(b,4.2*s,21,3.8*s,4,gold)
    for x,y,t,y2 in [(6,27,'M6 × 1',31),(7,23,'16 × 8.4 × 4',25),(8,20.5,'1 mm float',19),(4,10,'Ø8 shoulder',11),(2,-8,'Tapped plate',-6)]:
        b.annotate(t,xy=(x,y),xytext=(13,y2),fontsize=10,arrowprops=dict(arrowstyle='-',color=dark),color=dark)
    b.text(-16,10,'20',rotation=90,va='center',weight='bold')
    b.text(-16,-6.3,'12.7',rotation=90,va='center',weight='bold')
    fig.text(.047,.075,'Plan  /  304.8 mm square bed',weight='bold');fig.text(.53,.075,'Section  /  dimensions in mm',weight='bold')
    fig.text(.047,.025,'Simplified solid lands and thread envelopes. The two specimens are separate. External containment and support remain mandatory engineering gates.',fontsize=9,color=dark)
    fig.savefig(p/'holder.png',dpi=155);plt.close(fig)
if __name__=='__main__':make(Path(__file__).parent)


# SPDX-License-Identifier: MIT
"""Plot the vendor-height comparison and the first-moment budget."""
from common import *
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
def run(out):
    rows=read((out/'results/hermes.csv').read_bytes())
    sel=[r for r in rows if r['head']=='L21'and float(r['z_mm'])==460 and float(r['unallocated_kg'])==10 and float(r['carried_kg'])==.5 and int(r['additional_control_kg'])==0]
    assert len(sel)==4
    head='#142e49';muted='#425972';green='#00776d';red='#ab4016';line='#dce8ec'
    fig=plt.figure(figsize=(11.6,5.5),facecolor='white')
    fig.text(.045,.911,'Hermes with the lighter neck still runs high',color=head,weight='bold',size=18)
    fig.text(.045,.843,'H5M11-R148V at Z103   /   L21   /   pack at Z460   /   10 kg unresolved at Z450   /   500 g at Z930',color=muted,size=11.3)
    a=fig.add_axes([.116,.234,.52,.49]);a.set_xlim(293,321);a.set_ylim(-.62,3.64)
    a.axvspan(293,300,color='#e9f6f2')
    a.axvline(300,lw=1.6,color=green,ls=(0,(3,2)));a.text(300,3.82,'300 mm guidance',ha='center',color=green,weight='bold',size=9)
    a.spines[['top','bottom','left','right']].set_visible(False)
    a.set_xticks(range(295,321,5));a.tick_params(axis='both',length=0,pad=8,colors=muted)
    a.grid(axis='x',color=line,alpha=.65);a.set_axisbelow(True)
    a.set_xlabel('Combined center of gravity above floor (mm)',color=muted,labelpad=10)
    a.set_yticks(range(4),['N60','B60','N50','N40'])
    b=fig.add_axes([.67,.234,.302,.49]);b.set_ylim(a.get_ylim());b.set_xlim(0,1);b.axis('off')
    for x,t in [(.14,'Total kg'),(.5,'Max base Z¹'),(.865,'Cut at Z940²')]:
        b.text(x,3.82,t,ha='center',color=head,weight='bold',size=9.4)
    for i,k in enumerate(['N60','B60','N50','N40']):
        r=next(r for r in sel if r['pack']==k)
        lo,hi=float(r['z_low']),float(r['z_high'])
        a.plot([lo,hi],[i,i],lw=5,c=head,solid_capstyle='round')
        a.plot(hi,i,marker='o',ms=8,color=red)
        for v,x,align,c in [(lo,lo-.65,'right',head),(hi,hi+.65,'left',red)]:a.text(x,i,f'{v:.1f}',va='center',ha=align,color=c,weight='bold',size=9,bbox=dict(pad=.05,facecolor='white',edgecolor='none'))
        b.plot([.01,.99],[i-.49]*2,color=line)
        for x,val in [(.14,r['total_kg']),(.5,r['max_base_z']),(.865,r['extra_cut_at_940_kg'])]:
            b.text(x,i,f'{float(val):.2f}',ha='center',va='center',size=11,color=head)
    fig.text(.045,.05,'Design bounds only.  ¹ Required maximum in mm at the high bound.  ² Additional equivalent kg removed at 940 mm with the base at Z103.',size=9.5,color=muted)
    fig.savefig(out/'hermes.png',dpi=155)
    plt.close(fig)
if __name__=='__main__':run(Path(__file__).resolve().parent)

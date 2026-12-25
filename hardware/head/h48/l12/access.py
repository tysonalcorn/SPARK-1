"""Offline L12 stay and crown installation gauges. No authority to assemble."""
from stay import *
from itertools import product

def audit(p,parts):
    sc=Scene(p)
    output=[]
    shell={k for k in p if k.startswith(('C7_blind_panel','H9_panel_','E5_fascia','S5_'))}
    rails={k for k in p if k.startswith('K10_rail_')}
    guard={k for k in p if k.startswith(('N9_','G2_')) and k!='N9_grommet'}
    assert len(rails)==2
    def check(test,q,omit,angle='',gap=0):
        skip=omit|{k}
        hits=sc.check(q,skip)
        pairs=[(p[j].distance(q),j)for j in sc.candidates(q,gap)if j not in skip]if gap else []
        d,j=min(pairs+[(gap,'limit')])
        output.append(dict(id=k,check=test,angle_deg=angle,hits=len(hits),
            interference_mm3=round(sum(hits.values()),6),blocked_by='|'.join(sorted(hits)),
            gap_mm=round(d,5)if gap else '',nearest=j if gap else ''))
    for k,q in parts.items():
        x,y=q.Center().toTuple()[:2]
        def shaft(r,a,b):return cz(r,a,b,x,y)
        if '_bar' in k:continue
        if '_M3_' not in k:
            upper='_top_'in k
            before=shell if upper else rails
            driver=shaft(2.1,984.71,1105)if upper else shaft(2.5,740,875.39)
            check('straight_final',driver,set())
            check('straight_stage',driver,before,gap=3)
            transit=shaft(4,984.701,1105)if upper else shaft(5,740,875.399)
            check('screw_transport',transit,before,gap=2)
            check('clearance_grip',shaft(15,1080,1160)if upper else shaft(15,720,780),before)
            for a in range(0,360,90):
                v=radians(a)
                check('seat_shift_0.1',q.translate((.10*cos(v),.10*sin(v),0)),
                      {'H12_bar_'+k.split('_',2)[2]},a)
            continue
        check('straight_final',shaft(1.9,875,977.69),set())
        check('straight_stage',shaft(1.9,875,977.69),guard)
        check('L_shank_final',shaft(1.60,951,977.69),set())
        check('L_shank_stage',shaft(1.60,951,977.69),guard,gap=3)
        check('L_shank_drop',shaft(1.6,937,977.69),guard,gap=3)
        check('cap_lift',shaft(2.84,965.70,980.699),guard,gap=1)
        check('body_lift',shaft(1.5,968.7,990.7),guard)
        nut='H9_skin_nut_'+k.split('_',2)[2]
        check('nut_socket_8',shaft(4,987.71,1015),{nut})
        check('long_tip_0.45',shaft(1.5,990.7,991.15),set())
        theta=degrees(atan2(y,x))
        def local(g,deg=0):
            return g.rotate((0,0,0),(0,0,1),theta+deg).translate((x,y,0))
        check('side_feed',local(box(-2.84,102.84,-2.84,2.84,965.7,978.7)),guard)
        check('L_side_feed',local(box(-1.6,190,-1.6,1.6,937.4,965.69)),guard)
        for a in range(-35,36,5):
            tip=local(cx(1.6,-1.6,90,951,0),a)
            if abs(a)<=30:check('L_handle_final',tip,set(),a)
            check('L_handle_stage',tip,guard,a)
        def sector(low,high,w,za,zb):
            i=low*cos(radians(35))-w
            j=high+w
            def half(u):return (u+w)*tan(radians(35))+w
            outline=[(i,-half(i)),(j,-half(j)),(j,half(j)),(i,half(i))]
            return local(cq.Workplane('XY').polyline(outline).close().extrude(zb-za).val().translate((0,0,za)))
        check('L_bend',local(box(-1.6,7,-6,6,935.4,958)),guard)
        check('L_sweep_bound',sector(0,90,1.6,935.4,952.6),guard,gap=1)
        check('pinch_grip_bound',sector(61,90,12,925,963),guard)
    emit(OUT/'access.csv',output)
    for name in dict.fromkeys(i['check']for i in output):
        subset=[i for i in output if i['check']==name]
        bad=[i for i in subset if i['hits']]
        print(name,len(bad),'of',len(subset),[i['blocked_by'] for i in bad[:2]],flush=True)

def sensitivity():
    trials=[]
    for name,d,pitch,L,G,D in [('cap',3,.5,10,7,2.4),('top',4,.7,12,4,12),('foot',5,.8,16,7.6,12)]:
        nut=name=='cap'
        for label,dl,dg,dd,tip,loss in [('ideal',0,0,0,0,0),('wide',.35,.30,.20,2,.50),('screen',.10,.10,.05,1,.25)]:
            for a,b,c in product((-1,1),repeat=3):
                length=L+a*dl
                grip=G+b*dg
                depth=D+c*dd
                gross=length-grip
                # First and last incomplete internal threads, external tip and
                # unusable length under head. Flat head length includes the cone.
                back=loss if nut else 1.5*pitch
                start=max(loss,(d/2+pitch if not nut else 2*pitch)-grip)
                full=max(0,min(depth-back,gross-tip*pitch)-start)
                trials.append(dict(kind=name,case=label,L=round(length,4),grip=round(grip,4),
                                   receiver=round(depth,4),gross=round(gross,4),usable=round(full,4),
                                   turns=round(full/pitch,4),tip_beyond=round(gross-depth,4),
                                   whole_pitch_beyond=int(gross-depth>=pitch)if nut else ''))
    emit(OUT/'access_threads.csv',trials)
    lands=rows(OUT/'lands.csv')
    cases=rows(HERE.parent/'l9/restraint/stay-loss.csv')
    result=[]
    for r in lands:
        cap=r['band']=='min_cap'
        for label in (['local_20N']if cap else ['touch','reverse']):
            load=20 if cap else max(float(a['max_tension_N'])for a in cases if a['case']==label)*2
            for clamp in ([0,100,500]if cap else [0,500,1500]):
                area=float(r['area_mm2'])
                result.append(dict(station=r['station'],land=r['band'],case=label,challenge_N=round(load,5),
                         trial_clamp_N=clamp,area_mm2=area,compression_comparison_MPa=round((clamp+load)/area,5)))
    emit(OUT/'access_pressure.csv',result)

def main():
    sensitivity()
    p,parts=parked(load_head()[0])
    assert len(p)==823 and len(parts)==28
    audit(p,parts)

if __name__=='__main__':main()

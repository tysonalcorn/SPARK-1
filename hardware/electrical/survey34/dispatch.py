"""Add G35 + L10-F design cases to the versioned energy sheet and compare power bounds."""
from survey import *
import sys

src=Path(sys.argv[1])
folder=Path(sys.argv[2]).resolve()
assert __debug__ and not folder.is_relative_to(ROOT)
folder.mkdir(parents=True,exist_ok=False)
profiles(folder)
swaps(folder)
limits(folder)
plan(folder)
guards(folder)
with (src/'integrated.csv').open() as f:
    rows=list(csv.DictReader(f))
with (folder/'mission.csv').open('a',newline='') as f:
    write=csv.writer(f,lineterminator='\n')
    results=[]
    aux=1.3/.85+5
    for kind in ('fixed','cassette','LT60'):
        ref='fixed' if kind=='LT60' else kind
        stamps=[r for r in rows if r['kind']==ref and r['duty']=='onestart' and float(r['aux_W'])>6]
        assert len(stamps)==48
        for r in stamps:
            index=int(r['G35_row0'])
            # Alternative fixed bay mass increment over S33, undo G35 fixed hardware change.
            kg=float(r['kg'])+(3.591666-.053065 if kind=='LT60' else 0)
            source={'fixed':1440,'cassette':720,'LT60':1536}[kind]
            pts=[('standby',116+aux,0),('roll',116+aux,85*kg/64.33761744),('contact',233.888589+aux,0),
                 ('overlap',233.888589+aux,85*kg/64.33761744)]
            for V in (24,25.6,29.4):
                for event,u,d in pts:
                    raw,i,v,b,h=dc(V,.205,.84,u,d)
                    amax=min(9.94,(V-23)/.205)
                    room=amax*(V-.205*amax)-u
                    ib=max(0,room)*.84/23.37
                    ceiling=ib*(23.37-.1*ib)
                    results.append([kind,index,kg,event,V,u,d,raw,i,v,h,room,room+u-i*v,ceiling,
                                    int(i<=9.94 and v>=23 and b>=22 and d<=85 and event!='overlap')])
            for name,n,e,j in ([('regularA',12,1,2),('regularB',12,2,1),('delayA',8,0,2),
                                ('delayBC',8,2,2),('delayBC30',8,2,2),('delayBC_export',8,2,2),
                                ('delayBC6',8,2,6),('delayBC30_export',8,2,2),('shortA30_export',6,0,1),
                                ('shortB30_export',6,2,2),('shortC30_export',6,3,1),('shortD30_export',6,2,2),
                                ('shortC230_export',6,3,2)] if kind=='cassette' else [('delayed',24,3,6),('export',24,3,6)]):
                suffix='G35_'+kind+'_'+str(index)+'_'+name
                reg=name.startswith('regular')
                a,w,t,data,drive=outing(n,e,j,kg,not reg,True,10 if reg else 30,True,
                                        transfer=60 if name.endswith('export') else 0,
                                        extra_wait=30 if ('30' in name) else 0,aux=aux,scanners=2)
                if name=='delayed' and kind=='fixed':
                    assert abs(float(r['Wh'])-w)<.0001
                cumulative=0
                for phase,num,s,mode,z,p,q,h in a:
                    cumulative+=q
                    write.writerow([round(x,6) if isinstance(x,float) else x for x in
                                  (suffix,kg,drive,phase,num,s,mode,z/60,p,q,h/60,cumulative,source,source*.75,
                                   source*.15,source*.6,source*.6-cumulative,0)])
                write.writerow([round(x,6) if isinstance(x,float) else x for x in
                                  (suffix,kg,drive,'TOTAL','','','all',t,w*60/t,w,sum(x[-1] for x in a)/60,w,
                                   source,source*.75,source*.15,source*.6,source*.6-w,0)])
dump(folder,'bus','type row0 kg mode E_V upper_W drive_W source_W A loaded_V converter_loss_W before_drive_W net_margin_W drive_ceiling_W dc_and_drive',results)
with (folder/'mission.csv').open() as f:
    sums=[r for r in csv.DictReader(f) if r['phase']=='TOTAL' and r['revision'].startswith('G35')]
assert len(sums)==816
summ=[]
for pack in ('fixed','cassette','LT60'):
    for q in sorted(set(r['revision'].split('_',3)[3] for r in sums if r['revision'].split('_')[1]==pack)):
        batch=[r for r in sums if r['revision'].split('_')[1]==pack and r['revision'].split('_',3)[3]==q]
        assert len(batch)==48
        pairs=[]
        for k in ['mass_kg','drive_W','Wh','remaining_Wh']:
            v=[float(r[k]) for r in batch]
            pairs.extend([min(v),max(v)])
        summ.append([pack,q,len(batch),batch[0]['minutes'],*pairs,sum(float(r['remaining_Wh'])>=0 for r in batch)])
dump(folder,'comparison','type profile n min kg_low kg_high drive_low_W drive_high_W min_Wh max_Wh margin_low_Wh margin_high_Wh energy_pass',summ)
assert not any(r[-1] for r in results if r[3] in ('roll','overlap'))
assert any(r[-1] for r in results if r[3]=='contact' and r[4]==29.4)
assert all(not r[-1] for r in results if r[4] in (24,25.6) and r[3]!='standby')
assert all(not r[-1] for r in results if r[4]==24 and r[3]=='standby')

# SPDX-License-Identifier: MIT
"""No hardware is selected. Opposed complete wheel reservations only."""
from core import *
def reserve(a=166,b=236):
    d={}
    for sx,sy in product([-1,1],repeat=2):
        x=-8+sx*a
        # +Y reference. 45 tread, 4.5 hub outboard and 133.3 axial body length.
        unit={'tread':cy(x,b-22.5,67.5,67.5,45),'head':cy(x,b+22.5,67.5,38,4.5),
              'reserve':box(x-63,b-110.8,5,126,88.3,130),
              'socket':box(x-24,b-98.5,135,48,54,12),
              'plug_path':box(x-25,b-109,147,50,99,43)}
        for k,w in unit.items():d[('F' if sx>0 else 'A')+('L'if sy>0 else 'R')+'_'+k]=w if sy>0 else w.mirror((0,1,0))
    return d
def bay():
    return {'N20':box(-145,-93,36,282,186,99),'N20_approach':box(-530,-93,36,667,186,99),'S44_B60':box(-107,-94.5,241,312,189,163),
      'alternative_B60_lower':box(-107,-94.5,199,312,189,163),
      'alt_service_sweep':box(-107,-96,199,660,192,163)}
def check():
    v=vehicle()
    old={k:t for k,t in v.items()if k.startswith(('G25_','G30_','K29_','B24_'))}
    assert len(old)==112,len(old)
    for k in old:del v[k]
    g={k:dims(t)for k,t in v.items()}
    info=[];detailed=[]
    for a,b in [(166,236),(150,236),(166,225),(166,246),(145,236),(166,256)]:
        drive=reserve(a,b)
        if b==236 and a==166:assembly('pod_space',drive)
        for k,t in drive.items():
            c=dims(t);n=0;hits=[]
            for j,m in v.items():
                if not bb(c,g[j]):continue
                n+=1;mm=intersect(t,m)
                if mm>1e-4:
                    hits.append(j)
                    detailed.append(dict(xhalf=a,yhalf=b,subject=k,id=j,mm3=mm))
            info.append(dict(xhalf=a,yhalf=b,subject=k,prior_removed=len(old),retained=len(v),narrow=n,hits=len(hits),
                width=2*b+54,side_gap_mm=269.5-b-27,center_clear_mm=2*(b-110.8),reserve_to_tray=241-c[5]))
        for key,r in bay().items():
            assert all(not bb(dims(r),dims(m))for m in drive.values())
        print('package',a,b,'flags',sum(i['hits']for i in info if i['xhalf']==a and i['yhalf']==b),flush=True)
    save('pods',info)
    if detailed:save('pod_flags',detailed)
    flags=[];summary=[]
    for key,t in bay().items():
        c=dims(t);n=0;hits=[]
        for j,m in v.items():
            if not bb(c,g[j]):continue
            n+=1;mm=intersect(t,m)
            if mm>1e-4:
                flags.append(dict(subject=key,id=j,mm3=mm));hits.append(j)
        summary.append(dict(subject=key,retained=len(v),narrow=n,hits=len(hits),B24=sum(j.startswith('B24')for j in hits)))
    save('low_bay',summary);save('bay_flags',flags)
    print(summary,flush=True)
if __name__=='__main__':check()

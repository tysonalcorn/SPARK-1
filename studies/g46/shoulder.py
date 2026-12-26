# SPDX-License-Identifier: MIT
from core import *
def ring(y,h,r,R):
    return cy(-12.6,y,930,R,h).cut(cy(-12.6,y-1,930,r,h+2))
def study():
    d=read_gauge('shoulder_zone')
    keep={k:q for k,q in d.items() if not k.startswith('G28_S_')}
    strip={k:q for k,q in keep.items() if not k.startswith(('G28_R_cup','G28_R_ring'))}
    rows=[]
    for od,L,pad in [(90,94.4,35),(110,103.8,42)]:
        name='HJ2_'+str(od)
        # Ø70 x12 outboard pilot on 90. Use a bracketing case gauge on 110, no flange claim.
        f=-311+L
        q={name+'_axis':ring(-311,12,9,pad).fuse(ring(-299,L-12,9,od/2))}
        compare('keep root',q,keep,rows)
        if od==90:
            q[name+'_socket']=ring(-299,83.4,45.5,51).fuse(ring(-215.6,9.8,33,51))
            # Torque disc with the original bearing station, 1.00 mm axial margin inside.
            q[name+'_disc']=ring(-319,8,18,37)
            marks=[]
            for count,rad,axis,depth,label in [(12,42,-299,10,'case'),(16,31,-311,6,'rotor')]:
                for i in range(count):
                    a=2*math.pi*i/count
                    marks.append(dict(interface=label,slot=i,x=-12.6+rad*cos(a),y=axis,z=930+rad*sin(a),diam=3,depth=depth))
            save('interface90',marks)
        assembly(name,q)
        compare('bare cavity',q,strip,rows,True)
    save('shoulder_fit',rows)
    effort=[]
    for r in sub('actuation'):
        for s,rated,fast,mass in [(80,30,None,1.17),(90,50,25,1.60),(110,84,42,2.60)]:
            joint=r['joint']
            delta=.10*9.80665*.075*1.5 if s>80 and joint=='S' else 0
            req=float(r['request'])+delta
            cap=rated if joint=='S' else float(r['rated'])
            high=fast if joint=='S' else None
            effort.append(dict(task=r['task'],payload=r['payload'],joint=joint,shoulder=s,mass=mass,
              Nm=req,rated=cap,margin=cap-req,at_fast='' if high is None else high-req,
              min_fraction=req/cap,arrest_5plus1_bound=6*req if joint=='S' and r['task']in ['level','tray']else ''))
    save('matrix',effort)
if __name__=='__main__':study()

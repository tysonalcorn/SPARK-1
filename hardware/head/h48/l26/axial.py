from fit import *
D=unpack('base')|unpack('link'); A=[]
motor=D['80H_hollow_interface'];seat=D['housing_seat']
# Analytical sweep. Consolidated shoulder and stem superset entire axial insertion
for e in [0,.005,.010,.015,.030,.1]:
    swept=cz(e,0,735,950,40).fuse(cz(e,0,950,962,29.995))
    H={k:v for k,v in D.items()if k in ('housing_seat','drilled_plate') or k.startswith('seat_M5')}
    A.append(check('bottom_'+str(e),swept,H))
for e in [0,.005,.010,.012,.020,.10]:
    q=cz(e,0,955,962,29.995)
    A.append(check('pilot_'+str(e),q,{'load_pilot':D['load_pilot']}))
for e in [0,.05,.1,.125,.15,.20]:
    q=cz(e,0,856.8,864.2,4.95)
    A.append(check('stub_'+str(e),q,{'sleeve':D['QS4_sleeve']}))
for e in [0,.1,.5,.84,.9,1]:
    q=cz(e,0,864.2,977,4.25)
    A.append(check('bundle_'+str(e),q,{'sleeve':D['QS4_sleeve']}))
save('approaches',A)

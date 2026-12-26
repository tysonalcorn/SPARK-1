"""Independent two-side balance at simultaneous trailing contact. Path argument is S54 out/."""
import csv,itertools,math,sys
from pathlib import Path
def read(n):return list(csv.DictReader((Path(sys.argv[1])/(n+'.csv')).open()))
r=next(i for i in read('mass') if i['kg_per_drive']=='5'and i['pose']=='park_test')
m,x,y,z,b,bx,bz=(float(r[k])for k in ('kg','x','y','z','beam','bx','bz'))
r=70.; Xf=176.;Xr=-202.;Y=236.;Xp=-45.;Zp=47.
def drop(h,gap):
    # Center where the two upper sill corners are equidistant from a circular wheel.
    d=math.hypot(h,gap)
    if math.sqrt(2*h*r-h*h)>=gap:return 0.
    return r-(h/2+gap*math.sqrt(r*r-(d/2)**2)/d)
def bisect(f,lo,hi):
    assert f(lo)<=0<=f(hi)
    for _ in range(38):
        mid=(lo+hi)/2
        if f(mid)>0:hi=mid
        else:lo=mid
    return (lo+hi)*.5
def sides(h,fall,grade,xerr,yerr,t,free=False,mu=.6):
    # F/R forces are expressed in slope axes, not tire coordinates.
    c=1-(h+fall)/r
    s=math.sqrt(1-c*c)
    W=m*9.80665/math.hypot(1,grade)
    d=.07+grade
    xr=Xr+s*r
    lever=Xf-xr
    shift=(z-r)*h/(Xf-Xr)
    ffront=W*(x+xerr-shift-(z-h)*d-xr)/lever
    wl=W*(1+(y+yerr)/Y)/2
    lf=((bx-Xp-(bz-Zp)*grade)*W*b/m+1000*t+(h-Zp)*d*wl+(Xp-xr)*wl)/lever
    pairs=[(ffront,W)] if free else [(lf,wl),(ffront-lf,W-wl)]
    # Rear tire has horizontal capacity (c*k-s)/(c+s*k) per vertical newton at k=mu/1.5.
    k=mu/1.5
    return [((d*v-a*k-(v-a)*(k*c-s)/(c+k*s)),a,v-a) for a,v in pairs]
grid=list(itertools.product((-24,0,24),(-24,0,24),(-2,0,2)))
def worst(h,f,g,free=False,mu=.6):
    return max((u,*q,j)for q in grid for j,(u,a,b0) in enumerate(sides(h,f,g,*q,free,mu)))
def root(h,gap,g):
    return worst(h,drop(h,gap),g)[0]
h=6.35;gap=31.75
for grade in [0,.02]:
    for name,f in [('circle',drop(h,gap)),('stack',r-math.sqrt(r*r-(gap/2)**2))]:
        demand,dx,dy,t,j=worst(h,f,grade)
        row,=[i for i in read('diameter') if i['diam']=='140'and i['model']==name and float(i['grade'])==grade]
        assert abs(f-float(row['drop']))<1e-6
        vals=[]
        for free in [False,True]:
            mu=bisect(lambda mu:-worst(h,f,grade,free,mu)[0],.05,1.1)
            assert abs(mu-float(row['free_rear_mu'if free else 'governing_rear_min_mu']))<.000015
            vals.append(mu)
        print('grade',grade,name,'drop %.5f mm, grip %.6f free %.6f, shortage %.3f N'%(f,*vals,demand), 'governing dx dy t side',dx,dy,t,'LR'[j])
        side=sides(h,f,grade,dx,dy,t)[j]
        print('  critical-side F/R ground verticals %.2f %.2f N'%(side[1],side[2]))
    crit=bisect(lambda a:worst(h,a,grade)[0],0,4)
    t,=[i for i in read('threshold') if i['diam']=='140' and float(i['grade'])==grade]
    assert float(t['last_all'])<=crit
    if grade==.02:assert crit<=float(t['first_fail'])
    print('all-phase LP bracket %.5f..%.5f mm'%(float(t['last_all']),float(t['first_fail'])))
    print('critical drop %.5f, extra over circle %.5f mm'%(crit,crit-drop(h,gap)))
    print('one change only, rigid vertical lip at fixed gap %.4f mm, gap at fixed lip %.4f mm'%(bisect(lambda h:root(h,gap,grade),6.35,10),bisect(lambda g:root(h,g,grade),31.75,60)))
g=.02
# Independent sensitivity to a change in loaded tread radius. Keep other geometry fixed as a screening bound.
def tread(new_r):
    global r
    r=new_r
    return root(h,gap,g)
end=bisect(lambda a:tread(70-a),0,6)
r=70.
print("critical effective radius %.4f mm if other dimensions unchanged"%(70-end))
print("grade at fixed lip and gap %.6f"%bisect(lambda t:root(h,gap,t),.02,.05))
print('Four-contact necessary traction check only. No deformable tire, diagonal edge, torque transient or service approval.')

"""Independent elevator stress comparisons. First argument is R59 report directory, defaults to this file's directory."""
import csv,math,sys
from pathlib import Path
P=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
def table(n):return list(csv.DictReader((P/n).open()))
M=table('pose59.csv')
GAP=31.75
R=70.
def extra(h,model):
    if model=='stack':return R-math.sqrt(R**2-(GAP/2)**2)
    if math.sqrt(h*(2*R-h))>=GAP:return 0.
    # Upper intersection of two radius-R circles at the edge corners
    L=math.hypot(GAP,h)
    return R-h/2-GAP*math.sqrt((R/L)**2-.25)
def force(row,h,grade,model,ahead,direction,stop):
    # In travel coordinates the trailing axle climbs last. The leading axle descends first.
    # d = requested opposing normalized effort. Downhill excludes rolling resistance credit.
    m,X,z=map(float,(row['kg'],row['x'],row['z']))
    front,back=(176.,-202.)if ahead else(202.,-176.)
    cg=X if ahead else -X
    phi=extra(h,model)
    c=1-(h+phi)/R;s=math.sqrt(1-c*c)
    pitch=(z-R)*h/378.
    if direction>0:
        d=grade+.07
        f=(front-(cg-24-pitch)+d*(z-h))/(378-R*s)
    else:
        d=grade+stop*math.hypot(1,grade)
        f=(cg+24+pitch-back+d*z)/(378-R*s)
    assert 0<f<1
    def balance(mu):
        k=mu/1.5
        return (1-f)*k+f*(k*c-s)/(c+k*s)-d
    a,b=0.,2.
    assert balance(a)<0<balance(b)
    for _ in range(45):
        j=(a+b)/2
        if balance(j)<0:a=j
        else:b=j
    return [b,-balance(.60)*m*9.80665/math.hypot(1,grade),f]
def generate():
    yield ['baseline','model','direction','signed_offset_mm','grade_in_travel','extra_stop_g','edge_axle_share','necessary_mu','shortfall_at_060_N','release']
    for row in M:
        for h in [6.35,12.7]:
            for model in ['stack','pair']:
                for g in (0.,.02):
                    for ahead in (1,0):
                        for d,stop in ((1,0.),(-1,0.),(-1,.05)):
                            mu,miss,f=force(row,h,g,model,ahead,d,stop)
                            if row['source']=='S53'and ahead and d>0 and model=='stack':
                                assert abs(mu-{(6.35,0):.587,(6.35,.02):.636,(12.7,0):.804,(12.7,.02):.864}[h,g])<.0015
                            yield [row['source'],model,'nose'if ahead else'tail',d*h,g*d,stop,round(f,6),round(mu,6),round(miss,3),0]
if __name__=='__main__':
    csv.writer(sys.stdout,lineterminator='\n').writerows(generate())


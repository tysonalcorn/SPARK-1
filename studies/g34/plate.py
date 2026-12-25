"""Original engineering diagram from the S30 plan boxes and study geometry."""
from model import bounds, rot, np


def draw(out):
    ink="#14364b"
    blue="#467191"
    teal="#08786e"
    rust="#b24a20"
    pale="#edf4f7"
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="784" viewBox="0 0 1440 784">',
       '<title>Stationary door checks on the parked SPARK-1 body</title>',
       '<rect width="1440" height="784" fill="white"/>']
    def text(x,y,t,size=18,color=ink,weight=500):
        s.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-weight="{weight}" font-size="{size}" fill="{color}">{t}</text>')
    def shape(raw,ink):
        pts=" ".join(f"{x:.2f},{y:.2f}" for x,y in raw)
        s.append(f'<polygon points="{pts}" fill="{ink}"/>')
    def circle(x,y,r,color):
        s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}"/>')
    def line(raw,color,w=4):
        pts=" ".join(f"{x:.2f},{y:.2f}" for x,y in raw)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{w}"/>')
    def quad(x,y,X,Y):
        return np.array([(x,y),(x,Y),(X,Y),(X,y)])
    def plan(fn):
        # Group rectangles with the same projection so no transparency is needed.
        boxes=sorted({tuple(round(x,3) for x in b[[0,1,3,4]]) for b in bounds.values()})
        # Black-box plan only. Interior boxes have no visual effect.
        for b in boxes:
            if not any(a!=b and a[0]<=b[0] and a[1]<=b[1] and a[2]>=b[2] and a[3]>=b[3] for a in boxes):
                shape(fn(quad(*b)),blue)
        shape(fn(quad(186,-334,348,-108)),teal)
    text(34,44,"SPARK-1   /   Door clearance",29,ink,700)
    text(140,84,"Parked boxes",18)
    text(420,84,"Tray",18)
    text(660,84,"Leaf",18)
    text(979,84,"Plan views   ·   Different scales",18)
    for x,col in [(101,blue),(380,teal),(620,rust)]:
        shape(quad(x,68,x+22,84),col)
    for i in range(3):
        x=26+466*i
        shape(quad(x,112,x+454,584),pale)
    for i,(x,y,deg) in enumerate(((450,587,7),(680,472,18))):
        origin=np.array((157+466*i,380))
        fn=lambda a:origin+np.array([.397,-.397])*a
        plan(fn)
        line(fn(np.array([(x,y),(x,y-900)])),"#adbfc7",2)
        sheet=quad(0,-900,40,0)@rot(-deg).T+np.array((x,y))
        shape(fn(sheet),rust)
        shape(fn(quad(-60,-830,-38,-710)@rot(-deg).T+np.array((x,y))),ink)
        circle(*fn(np.array((x,y))),7,ink)
        circle(*origin,4,"white")
        text(44+i*466,142,f"0{i+1}   Pull-side mock",19,ink,700)
        text(44+i*466,560,f"{deg}° pull",19,rust,700)
    text(976,142,"03   Existing door operator",19,ink,700)
    fn=lambda a:np.array([1198,319])+np.array([.117,-.117])*a
    shape(fn(quad(0,-1700,100,-450)),ink)
    shape(fn(quad(0,450,100,1170)),ink)
    shape(fn(quad(-900,450,0,490)),rust)
    line(fn(np.array([(-470,-800),(-1520,-800),(-1520,-18.15),(1350,-18.15)])),teal,4)
    for x in (-470,0):
        delta=np.array((x+8,-800 if x!=0 else -18.15))
        plan(lambda a:fn(a+delta))
    for p in ((-1520,-800),(-1520,-18.15),(1350,-18.15)):
        circle(*fn(np.array(p)),6,teal)
    circle(*fn(np.array((0,-1063))),6,rust)
    text(976,559,"Arm folded during travel",18,teal,700)
    for i,(a,b,c) in enumerate((
        ("Original approach","At 7° the leaf intersects the tray.","Removal moves contact to the wheel pod."),
        ("Shifted approach","At 18° the tray clears by at least 66 mm.","The fingers still lack a positive pull grip."),
        ("Only with verified opening","The 4.70 m detour needs two turns.","Open time and recovery remain unresolved."))):
        x=35+i*466
        text(x,628,a,21,ink,700)
        text(x,666,b,17)
        text(x,696,c,17)
    text(35,755,"G34    /    Digital fit only. No motion, assembly or site approval.",19,blue,600)
    s.append("</svg>")
    (out/"door-plan.svg").write_text("\n".join(s)+"\n")

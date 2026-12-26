"""X up, Y and Z in the support plane. Loose article alternatives only."""
from model import *
def corner():
    # Reuse the 96-pitch sample. Its top holes sit 67 and 163 from end.
    a=t['rib_-1_218'].translate((62,95,-228))
    for y in (47,143):a=a.cut(xc(-11,11,y,-10,4.6))
    b=rotfloor(t['rib_-1_218'].translate((62,115,-228)))
    m,n=setpair(10.65)
    g={'sample230':one(a),'second230':b,'gusset':envelope(),'a_M5':m,'b_M5':rotfloor(m),'a_nut':n,'b_nut':rotfloor(n)}
    work={'worktop':slab(-48.1,-10,-35,415,-35,415)}
    for label,centers in [('A',(75,186)),('B',(104,206))]:
        for j,y in enumerate(centers):
            bars={'caul':box(10,y-15,-20,13,y+15,0),'lower':box(-51.1,y-15,-26,-48.1,y+15,6),
                'armTop':box(13,y-12,-49,33,y+12,0),'armBot':box(-71.1,y-12,-49,-51.1,y+12,0),'rail':box(-76,y-8,-59,65,y+8,-49)}
            for k,v in bars.items():work[k+label+str(j)]=v if label=='A'else rotfloor(v).mirror('YZ')
    return g,work
def vol(u,v):return sum(abs(w.Volume()) for w in u.intersect(v).Solids())
if __name__=='__main__':
    g,w=corner()
    export('corner',g|w,g)
    T=[]
    for d in [10.50,10.55,10.56,10.60,10.65,11]:
        m,n=setpair(d)
        for yaw in (-7,-6.75,-6.5,-6,-3,0,3,6,6.5,6.75,7):
            n1=n.rotate((0,d,0),(0,d,1),yaw)
            for tag,rail in [('A',g['sample230']),('B',g['second230'])]:
                nut=n1 if tag=='A' else rotfloor(n1)
                v1=vol(nut,g['gusset']);v2=vol(nut,rail)
                T.append(dict(axis=d,yaw=yaw,side=tag,tab_mm3=round(v1,10),wall_mm3=round(v2,10),head_gap_wide_mm=round(d-10.5,5),reported_interference_1e_9=int(v1+v2>1e-9),release=0))
    save('angle-stack',T)
    S=[]
    # Driver and feed, stop on envelope contact. Full 80/20 nut is square proxy only.
    for a in ['a','b']:
        for length,d in [(33,4.8),(95,4.8),(34,12)]:
            s=5.64 if d<6 else 27.64
            v=cyl(0,10.65,s,s+length,d)
            test(S,'corner driver %d'%length,a,v if a=='a'else rotfloor(v),g|w)
    q=coupon()
    for k,v in q.items():
        if k.startswith(('T9','spacer_M5')) and not k.endswith('clip'):
            b=bb(v);x,z=(b[:3]+b[3:])[[0,2]]/2
            rest={n:y for n,y in q.items()if not n.startswith(('T9','section'))} if k.startswith('spacer')else q
            test(S,'bench seat tool',k,yc(b[4]+.01,290,x,z,5.6 if k.startswith('T9')else 9.5),rest)
    # Worktop and four jaw bodies remain outside this path. Clips and screws move with the section.
    for k,v in q.items():
        if k.startswith(('T9','section')):
            for j in [0,4.25,12,20]:
                test(S,'coupon against workholding',k+' '+str(j),v.translate((0,j,0)),{n:b for n,b in q.items()if n not in t and n!='sample230' and n!='section_96'})
    save('corner-tools',S)
    # Correlated end-datum vs length-driven through-locator error.
    pack=[]
    for cut,loc,skew in product([-.38,0,.38],[-.2,-.10,0,.1,.2],[-.04,0,.04]):
        for kind,e in [('common marked origin',loc+skew),('opposite end transfer',loc+skew+cut)]:
            pack.append(dict(cut=cut,pos_assumed=loc,squareness_projection=skew,origin=kind,offset=round(e,4),nominal_margin=round(.30-abs(e),5),release=0))
    save('end-datum',pack)
    for fn in ['corner-tools','corner-pairs']:print(fn,len(read(D/(fn+'.csv'))),sum(int(x['hits'])for x in read(D/(fn+'.csv'))))


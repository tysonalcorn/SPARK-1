from core import *
v=unpack('vehicle')
p=dict(zip(Path('rotary.txt').read_text().splitlines(),cq.Shape.importBrep('rotary.brep').Solids(),strict=True))
mk={r['id']:r['scope']for r in csv.DictReader(open('mass.csv'))}
idx={r['id']:r['group']for r in csv.DictReader(open('s43-zones.csv'))}
S={k:q for k,q in v.items()if idx.get(k)not in ('02-carriers','03-battery')}
rows=[];pairs=[]
def test(s,q,D):
    count=0;stats=[0,0,0,0];vs=0
    for k,w in D.items():
        if not overlap(bb(w),bb(q)):continue
        count+=1
        h=vol(q.intersect(w))
        if h<1e-5:continue
        i=0 if k in idx else (1 if k in mk else(2 if k.startswith(('motor','lower','upper','termination'))else 3))
        stats[i]+=1;vs+=h
        pairs.append(dict(case=s,id=k,mm3=round(h,6),zone=idx.get(k,['body','neck','cable','slip'][i]),release=0))
    rows.append(dict(case=s,bounds=brief(q),pairs=count,body=stats[0],neck=stats[1],cable=stats[2],slip=stats[3],hits=sum(stats),volume=round(vs,6),release=0))
    print(s,stats,round(vs,3))
# Exact EE43 reserve bodies.
tall,plug=cq.importers.importStep('ee43-narrow.step').val().Solids()
print(brief(tall),brief(plug))
assert abs(vol(tall)-185*160*310)<.1
for k,q in [('tall',tall),('plug',plug),('low',box(-155,155,-92.5,92.5,380,540))]:test(k,q,S|p)
# Alternative: protected pack flat with connector above it. Digital service reservation, requires EE confirmation.
for dx in [0,500,-500]:
    test('low connector sweep '+str(dx),box(-57+min(dx,0),57+max(dx,0),-26,26,555,583),S|p)
# Connector alone displaced in Y, no change to upright battery. Only as sensitivity for S44.
for dy in [-53,53,-70,70,48]:
    test('plug Y '+str(dy),plug.translate((0,dy,0)),S|p)
for pad in [2,4,5,8]:
    g=box(-57-pad,57+pad,22-pad,74+pad,800-pad,828+pad)
    test('plug Y 48 margin '+str(pad),g,S|p)
for angle in [-90,90]:
    a=(0,0,630)
    for k,q in [('whole',tall),('port',plug)]:
        gauge=q.rotate(a,(0,1,630),angle).translate((0,0,-170))
        test('EE43 RY '+str(angle)+' '+k,gauge,S|p)
        x,y,z,X,Y,Z=bb(gauge)
        if k=='port':
            for dx in [-500,500]:
                test('EE43 RY '+str(angle)+' port swept '+str(dx),box(x+min(dx,0),X+max(dx,0),y,Y,z,Z),S|p)
# Translate ENTIRE standing envelope, including rear tail. Misses diagnose rejected offset.
for dx in [-70,70]:
    for k,q in [('pkg',tall),('plug',plug)]:test(k+' X '+str(dx),q.translate((dx,0,0)),S|p)
# Nominal insertion of the shaft assembly with its lower two tabs. Does not prove flexible lead installation.
F={k:q for k,q in v.items() if k in idx or k.startswith(('stay','fork','Y_plate'))}
for dx in [0,.25,.35]:
    # Enclose driver up-center, slip ring and moving lower edge. Exact tabs swept vertically.
    q=cz(dx,0,788,1010,6.3).fuse(cz(dx,0,794,1010,17.5)).fuse(cz(dx,0,894,1010,23.45))
    for i in [-1,1]:
        tab=box(-4,4,*sym(i,12,21.5),792.5,1010)
        tab=bore(tab,0,20*i,791,1011,1.5).cut(box(-1.5,1.5,*sym(i,20,22),791,1011))
        q=q.fuse(tab.translate((dx,0,0)))
    test('axial insertion '+str(dx),q,F)
test('housing insertion',cz(0,0,873,1023,66),F)
# Actual annular cylinder outside the center, rejecting void false positives on a solid broad-phase plug.
for k in ('split-1','split1'):
    test('outer radial allowance '+k,ring(44.5,56,954,979.7),{k:v[k]})
save('bay',rows);save('bay-hits',pairs)

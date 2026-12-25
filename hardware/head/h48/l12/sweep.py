"""Check G36 stroke bounds against L12 instrumentation, excluding newly introduced timing risks."""
from sensors import *
from stay import parked,load_head

def run(src,ref,g):
    p,b,fixture,s,old,_=study(src,ref)
    p,b,st=merged(p,b)
    hashcheck(g/'station.zip','9687a0fd7013e5dfc8810e7debcb95ece929941226e51b1bd293c5a248bbbb35')
    with zipfile.ZipFile(g/'station.zip')as z:
        ids=[r['id']for r in csv.DictReader(z.read('station.csv').decode().splitlines())if r['view']=='at_dock']
        at=dict(zip(ids,solids(z,'at_dock'),strict=True))
    nav=Scene(st)
    draw={k:p[k]for k in s if s[k]=='swap'}|{k:v for k,v in fixture.items()if k!='support'}
    assert len(draw)==35
    runs=[]
    for key,origin in draw.items():
        q=at.get(key,origin)
        x,y,z,X,Y,Z=bb(q)
        vol=box(x,X+405,y,Y,z,Z)
        hits=nav.check(vol)
        ranks=sorted((vol.distance(st[i]),i)for i in nav.candidates(vol,160))
        assert ranks
        hw,which=min(r for r in ranks if not r[1].endswith('_panel'))
        gap,near=ranks[0]
        runs.append(dict(id=key,gap=round(gap,5),first=near,hardware_gap=round(hw,5),hardware=which,
                         hits=' '.join(sorted(hits)),changed_in_dock=round(at[key].Volume()-origin.Volume(),5)if key in at else ''))
    emit(OUT/'draw.csv',runs)
    gaps=[]
    for a in 'LR':
        for t,m in [('F','front'),('A','back')]:
            tag='J11_'+t+a
            bracket={k:q for k,q in st.items()if k.startswith(tag)}
            target=p['G25_'+a+'_'+m+'_sweep']
            mind,mate=min((q.distance(target),k)for k,q in bracket.items())
            gaps.append(dict(group=tag,nearest=mate,gap=round(mind,5)))
    emit(OUT/'caster.csv',gaps)
    print('caster',gaps,'draw',min(r['gap']for r in runs),min(r['hardware_gap']for r in runs))
    # Air gaps at downside of service cover, gates and all proposed hardware changes.
    witnesses=[]
    for k,q in p.items():
        if not (k=='T8_L1_leaf'or k.startswith('T9_L1_leaf_')or k in ['gate_L','gate_R']):continue
        x,y,z,X,Y,Z=bb(q)
        v=box(x,X+(520 if 'leaf'in k else 168),y,Y,z,Z)
        near=nav.candidates(v,125)
        d,mate=min([(v.distance(st[i]),i)for i in near]+[(125,'capped')])
        witnesses.append(dict(id=k,nearest=mate,gap=round(d,5),hits=' '.join(sorted(nav.check(v)))))
    emit(OUT/'cover.csv',witnesses)
    print('cover',min(r['gap']for r in witnesses))
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))

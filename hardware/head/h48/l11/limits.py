"""Stock head diameters, probe edges, and the three separate connector states."""
from pods import *
def check(src,ref):
    p,b,f,s,new,frame=study(src,ref)
    p,b,d=merged(p,b)
    scene=Scene(p,b)
    tests=[]
    # Flat cylinders overbound head chamfers. Nominal shaft alignment throughout.
    for r in rows(Q/'register.csv'):
        k=r['id']
        if r['group']not in ['M2','M3a','M3b']:continue
        x,y,z,X,Y,Z=b[k]
        i=np.argmax([X-x,Y-y,Z-z])
        side=1
        if 'rail'in k:side=-np.sign(y)
        elif 'shelf'in k:side=-1
        elif '_skin'in k:side=np.sign(y)
        elif '_fix'in k:
            tag=k[4:].split('_')[0]
            o,a,e=stations()[tag]
            head=place(cx(1.99,-1.56,.44,6.35 if k.endswith('1')else-6.35,3.302),(o,a,e))
        if '_fix'not in k:
            P=(b[k][:3]+b[k][3:])/2
            P[i]=b[k][i+3]if side==1 else b[k][i]
            head=cq.Solid.makeCylinder(2.84,3,tuple(P),tuple(-np.eye(3)[i]*side))
        hits=scene.check(head,{k})
        tests.append(dict(id=k,maximum_od=3.98 if '_fix'in k else 5.68,clashes=len(hits),
                          other=' '.join(sorted(hits)),mm3=round(sum(hits.values()),5)))
    print('Stock heads',len(tests),[t for t in tests if t['clashes']])
    emit(Q/'stock.csv',tests)
    leaf={k for k in p if k=='T8_L1_leaf'or k.startswith('T9_L1_leaf_')}
    gates={'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1'}
    base={k:q for k,q in p.items()if k not in leaf}
    opened=Scene(base|f,b)
    draw=Scene({k:q for k,q in base.items()if k not in gates and s.get(k)!='swap'}|{'support':f['support']},b)
    cases=[]
    for k in ['face_1','face_-1']:
        x,y,z,X,Y,Z=b[k]
        for extra in (0,3,6,10,15):
            for label,state,end in [('closed',scene,X),('approach',opened,325),('draw',draw,X+405)]:
                g=box(x,end,y-extra,Y+extra,z-extra,Z+extra)
                hits=state.check(g,{'face_1','face_-1','lead_1','lead_-1'})
                cases.append(dict(id=k,allowance=extra,stage=label,hits=len(hits),other=' '.join(sorted(hits)),mm3=round(sum(hits.values()),6)))
    emit(Q/'boot.csv',cases)
    print('Boot first fail',[(k,mode,min((r['allowance']for r in cases if r['id']==k and r['stage']==mode and r['hits']),default=None))for k in ['face_1','face_-1']for mode in ['closed','approach','draw']])
    cases=[]
    for name in ['FL','FR','AL','AR']:
        code='G25_'+name[-1]+('_front_sweep'if name[0]=='F'else'_back_sweep')
        cluster={k:q for k,q in d.items()if k.startswith('J11_'+name)}
        gap=sorted((q.distance(p[code]),k)for k,q in cluster.items())
        cases.append(dict(cluster=name,records=len(cluster),sweep=code,min_gap=round(gap[0][0],4),closest=gap[0][1]))
    emit(Q/'caster.csv',cases)
    print(cases)
if __name__=='__main__':check(*map(Path,sys.argv[1:3]))

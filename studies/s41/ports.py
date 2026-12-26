"""S41 assembly access challenge. A loose plate or unrestrained upright is never permitted."""
from tower import *
p=readin(D/'tower.csv',D/'tower.zip')
host=p['T_interface']
log=[]
for i,j in product([-1,1],repeat=2):
    host=host.cut(cyl(i*62,j*125,160,178,12)).Solids()[0]
for i,j in product([-1,1],repeat=2):
    x,y=i*62,j*125
    omit=f'floor_M5_{i}_{j}'
    for name,v in [('original',p['T_interface']),('port comparison',host)]:
        q={k:b for k,b in p.items() if k!=omit}
        q['T_interface']=v
        for label,d,z,Z in [('bit',6,115,177),('head entry',8.5,70,182),('shank',5,75,222)]:
            test(log,name+' '+label,omit,cyl(x,y,z,Z,d),q)
save('floor-access',log)
assert host.isValid()
write('alternate-port',{'port_comparison':host},{'port_comparison':'access study only'})
# R44 correct parents, no upstream assets included
a=read(Path('../s39-kit/results/presets.csv'))
for r in a[2:4]:r['source']=r['source'].replace('/OrcaFilamentLibrary/','/Flashforge/')
save('profile-urls',a)
# 32 locations. Concentric vs hole-centered under same physical bias.
t=[]
for k,v in p.items():
    if not k.startswith('spacer_M5_'):continue
    tab,sg=k[10:].rsplit('_',1)
    b=p['tab_'+tab]
    x,y,z=(bb(b)[:3]+bb(b)[3:])/2
    post=p[f'post{int(np.sign(x))}_{int(np.sign(y))}']
    for off,deg in [(0,0),(.05,.5),(.15,.9)]:
        w=b.rotate((x,y,z),(x,y+1,z),deg).translate((off,0,0))
        for rule,dx in [('post datum',0),('follows hole',off+np.sign(int(sg))*9.5*math.sin(math.radians(deg)))]:
            test(t,rule+' / '+str(off)+' / '+str(deg),k,v.translate((dx,0,0)),{'rail':post,'tab':w})
save('all-tabs',t)
for s in sorted(set(v['stage']for v in t)): print(s,sum(v['hits']>0 for v in t if v['stage']==s))


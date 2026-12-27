# SPDX-License-Identifier: MIT
"""Point-support loss and consistent accounting. Inputs G72 results, S68 study."""
import csv,math,sys
from pathlib import Path
G,S=map(Path,sys.argv[1:])
def rows(base,table):
    with (base/(table+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))

def close(a,b):assert abs(float(a)-float(b))<1.e-6,(a,b)
tally=rows(G,'score')
for r in rows(S,'interfaces/stop'):
    for col in r:
        if col not in ('profile','release'):
            close(sum(int(t[col]) for t in tally if t['profile']==r['profile']),r[col])
print('S68 transfer table matched G72 reference scores. These precede the six-bolt mass delta.')
ledger=rows(S,'interfaces/ledger')
host=next(r for r in ledger if r['role']=='retained host')
close(118.56114+4.61051+5.11419,host['mass_kg'])
b=next(r for r in ledger if r['configuration']=='EE72 B44')
base,j,s=rows(G,'price_mass')
close(b['mass_kg'],base['trial'])
for level in ['low','high']:close(b['USD_'+level],base['project_USD_'+level])
close(7.4+float(b['mass_kg']),next(r for r in ledger if r['configuration']=='G72')['mass_kg'])
print('S68 retained %.3f kg before changes, B44 %.3f kg before mount. Difference %.3f kg is between scopes.'%(float(host['mass_kg']),float(b['mass_kg']),float(b['mass_kg'])-float(host['mass_kg'])))
assigned={r['id']:float(r['mass_kg']) for r in rows(S,'in/moving')}
cuff=sum(float(r['solid_g']) for r in rows(S,'cuff/out/parts'))
close(1000*(assigned['elbow_cowl']+assigned['cuff_excess']),cuff)
print('Cuff %.3f g already represented. Difference from the 75 g cowl allowance %.3f g.'%(cuff,cuff-75))
for variant in 'AB':
    m=sum(float(r['g']) for r in rows(S,'out/tool_mass') if r['variant']==variant)
    print('Hand %s %.3f g local parts vs %.3f g jaw allowance. Remainder %.3f g is not a saving.'%(variant,m,1000*assigned['palm_jaws'],1000*assigned['palm_jaws']-m))
# Assume no other body support, longitudinal half pitch a, lateral half track b.
# Three remaining wheel-center points can balance a projected load only on their side
# of the diagonal joining the two adjacent corners. Opposite losses reverse this sign.
a,b=187,241.5
D=math.hypot(a,b)
for t in rows(G,'loaded'):
    if t['study']!='station':continue
    m,x,y=[float(t[k]) for k in ['kg','x','y']]
    for err in [0,24]:
        X=x+11+err
        Y=y-err
        assert abs(X)<a and abs(Y)<b
        d=[(s*b*X+n*a*Y)/D for s,n in [(1,1),(1,-1),(-1,1),(-1,-1)]]
        close(d[0],-d[3])
        close(d[1],-d[2])
        offset=d[1]
        assert max(d)==offset and offset>0
        # Minimum additional upward force at RF assuming ALL remaining weight on the fulcrum.
        N=m*9.80665*offset/(2*a*b/D)
        # Lower bound even allowing a support anywhere within the rectangular footprint.
        # +348 from parked shell origin, -346.7 towards the arm.
        shell=m*9.80665*offset/((348+11)*b/D+346.7*a/D)
        print('%s %s dx +%d dy -%d mm. RF loss outside %.3f mm, same-point reaction at least %.1f N, optimistic shell extreme %.1f N.'%(t['config'],t['name'],err,err,offset,N,shell))
print('Point contacts on level ground before any impact. A free tire is still a support. No force rating or body contact is credited.')

# SPDX-License-Identifier: MIT
"""Reconcile the same four wheel stations and signed article changes once.
Prior public basis amounts in USD from R68 S63 allocation and R73 L50 BOM50
and EE73 changes (source paths in the study index). No supplier quotations.
"""
import csv, sys
from decimal import Decimal as D
from pathlib import Path
g,s=map(Path,sys.argv[1:])
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
applied=read(s/'mount/mass.csv')
for r in applied:
    check=int(r['sign'])*D(r['mm3'])*D(r['rho_gcc'])/1_000_000
    assert abs(check-D(r['signed_kg']))<D('1e-8')
delta=sum(D(r['signed_kg']) for r in applied)
base=read(s/'out/ledger.csv')
fmts={r['term']:D(r['kg']) for r in base if r['term']!='EE73'}
assert abs(delta-fmts['mount'])<D('1e-8')
assert len(applied)==100
assert sum(r['sign']=='1' for r in applied)==62
scope={r['scope']:r for r in read(s/'mount/scope.csv')}
assert abs(delta-D(scope['changed_subset']['delta'])) < D('1e-8')
print(f"38 removed, 62 added, station mass difference {delta*1000:+.3f} g against P68")
print("Separate G73 comparison with B44, +301.814 g. These changes overlap.")
p=read(s/'mount/price.csv')
unknown=[r for r in p if r['low_USD']=='TBD']
assert len(unknown)==6
gcost=read(g/'results/BOM.csv')
t=next(r for r in read(s/'out/totals.csv')if r['scope']=='article')
for band,prior,materials,shop,tool in [('low','12984.56',555,1050,160),('high','15614.56',1282,3330,465)]:
    price=sum(D(r[band+'_USD']) for r in p if r[band+'_USD'] not in ('TBD','shared'))
    scopeLine=scope[band+'_partial']
    corner=sum(D(r['extended_'+band]) for r in gcost if r['currency']=='USD'
               and r['extended_'+band]!='TBD' and r['case']!='excluded alternative only')
    assert D(scopeLine['quantity_before'])+price==D(scopeLine['quantity_after'])==corner
    net=D(prior)-D('3913.71')+D('463.7729')+materials+shop+tool+price+D('3625.87')
    assert round(net,2)==D(t['USD_'+band])
    print(f"{band} USD {prior} base, -3913.71 old head, {materials+shop+463.7729:.2f} F50, {price:+.2f} mounting, {tool} tool, 3625.87 EE = {net:.2f}.")
    print(f"Of which {corner} is four stations excluding the shared CNY line.")
monitors=4*D('519.27')
assert monitors+2*D('565.51')==D('3208.10')
assert D('0.13546')*4 == next(D(r['kg'])for r in base if r['allocation']=='MM20x4')
print("The 109 open article rows break down as 39 carried + 37 stationary head + 21 panel + 6 mount + 6 tool.")
assert 39+37+21+len(unknown)+6==int(t['open_rows'])
print("Four monitors and two relays account for USD 3208.10 within EE. The panel has no proof of safety function.")
print("Prior EUR 3.70 retired. Retain GBP 15.12 and CNY 9116 once. Owner hours not priced here.")

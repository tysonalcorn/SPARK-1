# SPDX-License-Identifier: MIT
"""Recover the EE68 purchase references, exclusions and the unmatched S63 plate."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
Q,G,S,L=map(Path,sys.argv[1:])
def read(d,n):
    with (d/(n+'.csv')).open(newline='')as f:return list(csv.DictReader(f))
def keyed(d,n):
    a=read(d,n)
    b={r['id']:r for r in a}
    assert len(b)==len(a)
    return b
def amount(a,k,cc='USD'):
    return sum(D(r[k])for r in a if r['currency']==cc and r[k]not in ('TBD','open',''))
def close(a,b):assert abs(D(str(a))-D(str(b)))<D('.005'),(a,b)
a=keyed(Q,'mobile')
b=keyed(G,'coordinated')
assert len(a)==232 and a.keys()==b.keys()
for j,r in a.items():
    for k in ('currency','low','high'):
        assert r[k]==b[j][k] or (r[k]in ('TBD','open') and b[j][k]in ('TBD','open')),(j,r[k],b[j][k])
assert len([r for r in a.values()if r['bucket']=='open'])==85
p=[r for r in a.values()if r['bucket']=='purchase']
assert len(p)==106
print('G66 IDs and prices matched',len(a),'purchase USD / CNY',amount(p,'low'),amount(p,'low','CNY'))
z=read(Q,'owner')
print('Owner time scenario hours, not a paid lot',*[sum(int(r[k])for r in z)for k in ('hours_lo','hours_hi')])
cost=read(Q,'cost')
old=keyed(Q.parent/'basis','P_allocation')
final=keyed(S,'allocation')
for k,mode in [('low','lean'),('high','planning')]:
    sums={}
    for row in cost:
        if row['group'].startswith(('B45','G66 +')):continue
        selection=[r for r in a.values() if r['bucket']==row['group'] and r['currency']==row['cc']]
        assert len(selection)==int(row['n'])
        price=amount(selection,k,row['cc'])
        close(price,row[k])
        if row['cc']=='USD':sums[row['group']]=price
    close(sum(sums.values()),amount(a.values(),k))
    h=sum(sums[x]for x in ('shared machining','shop','PCBA preparation'))
    print(k,'USD stock minimum beyond item references',sums['stock minimum'],'material, print and consumables',sums['material']+sums['home']+sums['consumables'],'shop',h,'at 90/h',h/90)
    prev,curr=[[r for r in t.values()if r['pool']=='article']for t in (old,final)]
    ul,up=[amount(x,k)for x in (prev,curr)]
    close(up-ul,929)
    assert old['E-S'][k]=='TBD' and D(final['E-S'][k])==859
    close(D(final['E-E'][k])-D(old['E-E-G-E'][k]),70)
    for x in (prev,curr):close(amount(x,k,'CNY'),9116);close(amount(x,k,'EUR'),3.7)
    print('Previous P vs final P USD',ul,up,'open rows',*[sum(r[k]=='TBD' for r in x)for x in (prev,curr)])
    keep=[r for r in a.values()if r['group'] not in ('L44','head process','head labor')]
    l,=[r for r in read(L,'cost45') if r['case']==mode and r['option']=='moving']
    val=amount(keep,k)+D(l['partial_assembled'])
    close(val,next(r[k]for r in cost if r['group']=='B45 '+mode))
    neutral=amount(keep,k)+D(l['reference'])+D(l['material'])+90*D(l['paid_h'])
    print('B45 USD head-specific rate and burden / flat 90 ex head freight and tax / also resizing joints',val,neutral,neutral+130)
print('Purchase references exclude open lines and burden. Never add EE68 to the G66 lot.')


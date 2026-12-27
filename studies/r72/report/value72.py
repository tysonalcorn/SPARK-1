# SPDX-License-Identifier: MIT
"""Cross-study charge only like scopes. Keep unquoted work, labor and alternate currencies separate."""
import csv,sys
from pathlib import Path
from decimal import Decimal as D
g,s,e=map(Path,sys.argv[1:])
def rows(f,n):
    with (f/(n+'.csv')).open()as a:return list(csv.DictReader(a))
bill=rows(e,'bill')
for led in rows(e,'budget'):
    c=led['case']
    a=[q for q in bill if q['arch']==c]
    assert len(a)==int(led['rows'])==len({r['key']for r in a})
    known=[q for q in a if q['group']!='open']
    pending=len(a)-len(known)
    assert pending==int(led['open'])
    def amt(k,groups,cc='USD'):
        return sum(D(q[k])for q in known if q['cc']==cc and q['group']in groups)
    buy=amt('low',['purchase'])
    cny=amt('low',['purchase'],'CNY')
    assert D(led['bought'])==buy and cny==9116
    USD={q['group'] for q in known if q['cc']=='USD'}
    both=[];shop=[]
    for key,suffix in [('low',''),('high','_high')]:
        work=amt(key,['shared machining','shop','PCBA preparation'])
        whole=amt(key,USD)
        assert whole==D(led['USD_partial'+suffix]) and work==D(led['shop'+suffix])
        both.append(whole)
        shop.append(work)
    print('%s purchase USD %.2f + CNY %d, shop USD %d to %d included in USD partial %.2f to %.2f. Open/cross-ref %d.'%(c,buy,cny,*shop,*both,pending))
    if c=='B44':baseline=both
    if c=='A24':extra=both[0]-baseline[0]
    if c=='T51':print('T51 minus A24 at same shop assumptions USD %.2f.'%(both[0]-baseline[0]-extra))
parts=rows(g,'BOM')
m=[q for q in parts if q['group']=='installed']
assert {r['required']for r in m}=={'6','4'}
each=D(next(q['USD']for q in m if q['required']=='6'))/6
change=sum(D(q['USD'])for q in m)-8*each
assert change==D('131.84')
for row in rows(g,'costs'):
    low=row['band']=='lo'
    hours=sum(D(q['h_lo'if low else 'h_hi'])for q in rows(g,'labor'))
    labor=hours*(90 if low else 135)
    total=D(row['g70'])+change+labor+D(row['nose_labor'])
    assert labor==D(row['G71_labor'])and total==D(row['G71_partial'])
    print('G71 %s USD %.2f plus EUR %s. G71-specific work %.1f h, plus nose labor USD %s. Replace CNY drive.'%(row['band'],total,row['G71_EUR'],hours,row['nose_labor']))
print('G71 unpriced carry/delta lines',sum(q['group']in ('carry','delta') and q['USD']=='open'for q in parts))
tips=rows(s,'cost')
for q in rows(s,'tool_mass'):
    branch=q['branch']
    grams=sum(float(r['gram']) for r in rows(s,'tool_rows') if r['variant']==branch)
    assert abs(grams-float(q['grams_model']))<1e-6
    jobs=[r for r in tips if r['branch']in ('common',branch) and r['disposition']=='shop']
    lo,hi=[sum(float(r[k])for r in jobs)for k in ('shop_h_low','shop_h_high')]
    print('%s %.2f g, one-off work %.1f to %.1f h. Using only G71 rate scenarios adds USD %.2f to %.2f before stock and open costs.'%(branch,grams,lo,hi,90*lo,135*hi))
print('No complete vehicle total. Unknown prices stay open.')


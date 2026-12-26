"""Build scoped quantities. Never add these to vehicle procurement."""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from collections import Counter
import csv
def read(p):return list(csv.DictReader(open(p)))
def write(p,header,rows):
    with open(p,'w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
old=read('../s41/inventory.csv')
key={r['id']:r['lot'] for r in old if r['scope']=='U' and r['type']=='CAD'}
lots={r['id']:r for r in old if r['scope']=='U' and r['type']=='LOT'}
blanks={r['lot']:r for r in read('../s39/results/stock.csv')}
prices={'R1':'0.0131','R2':'1.31','R3':'0.90','S4':'0.37'}
sample={'sample230':'R1','second230':'R1','gusset':'R2','a_M5':'R3','b_M5':'R3','a_nut':'R3','b_nut':'R3','section_96':'S5'}
rows=[]; occurs=[];tot=Counter()
def add(k,l,desc,q,unit,rate,url,coverage):
    v=(D(q)*D(rate)).quantize(D('0.01'),rounding=ROUND_HALF_UP) if rate else None
    rows.append([k,l,desc,q,unit,rate or 'TBD',str(v)if v else 'TBD',coverage,url,0])
    if v:tot[k]+=v
for k,studies in [('Sample',('corner','local')),('Box',('front','back'))]:
    ids={}
    for study in studies:
        for r in read('results/'+study+'.csv'):
            if r['group']=='bench envelope':continue
            n=r['id']
            ids.setdefault(n,[]).append(study)
    assert len(ids)==(24 if k=='Sample' else 280)
    count=Counter()
    for n,s in sorted(ids.items()):
        l=sample.get(n,key.get(n))
        assert l,l
        count[l]+=1
        occurs.append([k,n,l,' + '.join(s),int(n in key),0])
    for l,num in sorted(count.items()):
        rec=lots[l];name=rec['detail'].split(' /')[0].split(', pair')[0]
        q=num;unit='each';scope='Gauge only. Source and dimensions open'
        if l=='R1':
            q=460 if k=='Sample'else 4*657+6*230+6*104
            unit='mm';name='20-2020'
            scope=('2 x 230 including one through-drilled sample' if k=='Sample'else '4 x 657, 6 x 230 and 6 x 104. Exclude heels')
        if l=='R3':
            assert num%2==0
            q=num//2;unit='set';scope='One bolt and one nut per set'
        if l=='R2':scope='One 14060 per corner'
        if l=='S4':scope='Outside R3. Includes 4 carrier nuts on Box only'
        if l in ['C4','S1']:scope='Machining only. Raw material in stock lot for Box. Sample blank yield TBD'
        if l=='S5':
            name='section_96'if k=='Sample'else '4 front and 4 rear skin parts'
            scope='PETG in print comparison only. No double charge for coupon'
        add(k,l,name,q,unit,prices.get(l),rec['basis'],scope)
        if l=='R1':
            add(k,'CUT','20-7005',num,'cut','3.00','https://8020.net/20-2020.html','Per supplier-cut length. Confirm current tolerances')
            add(k,'BORE','20-7069',2 if k=='Sample'else 16,'hole','3.00','https://8020.net/20-2020.html','Confirm custom 4.6 transverse hole datum and through depth')
            if k=='Box':
                add(k,'TAP','20-7063',4,'end','3.00','https://8020.net/20-2020.html','Future lower end allowance only. 22.23 vs 18 proxy. No fastener installed here')
        if l in ['C4','S1'] and k=='Box':
            b=blanks[l];add(k,l+'-STOCK',b['buy_reference'],1,'blank',b['reference_USD'],b['url'],'One stock length only, verify facing and saw yield')
    add(k,'QA','Dimensional report, capture, handling and inspection',1,'lot','','https://8020.net/8020-builds','Quote required. Supplier trial assembly for Box only if approved')
add('Small tooling','H1','EHKMICRO-2PK',2,'pair','10.97','https://www.homedepot.com/p/315618629','Reuse clamps on sample A')
add('Small tooling','H2','Separate cauls, fixed bench, hardware containment and secondary retention',1,'lot','','README.md','No supplied restraint rating')
add('Shared shop','M1','Festool MFT/3 Basic 500608',1,'table','745.00','https://www.rockler.com/festool-mft-3-basic-multifunction-table-500608','Comparison if purchased. Prefer verified available bench')
add('Shared shop','M2','KLI20-MFT-SET',2,'pair','46.95','https://www.penntoolco.com/bessey-table-clamp-with-ratcheting-lever-set-2-pieces-kli20-mft-set/','Confirm reach, range, thickness and lower locks')
add('Shared shop','M3','Veritas 05G4906',3,'pair','21.90','https://www.leevalley.com/en-us/shop/tools/workshop/workbenches/work-surfaces/70682-veritas-surface-dogs-20mm-post','No restraint rating')
add('Shared shop','M4','Underside locks, cauls, independent safety restraint and transfer',1,'lot','','README.md','Unqualified')
add('Print scenario','F1','PETG reference, one color',1,'scenario','43.98','../s41/README.md','Only if 13 plates chosen. Includes sample. Multicolor and failed builds excluded')
write('mapping.csv','scope cad_id lot views from_S41_id release',occurs)
write('scope.csv','scope lot item qty unit reference_USD partial_USD treatment basis release',rows)
assert tot=={'Sample':D('22.62'),'Box':D('308.72'),'Small tooling':D('21.94'),'Shared shop':D('904.60'),'Print scenario':D('43.98')},tot
print(len(occurs),len(rows),tot)
for f in ['corner-pairs','local-pairs','back-pairs','front-pairs','corner-tools','bench-stops']:
    assert all(int(r['hits'])==0 for r in read('results/'+f+'.csv'))
p=read('results/exchange.csv')
assert len(p)==643 and all(r['valid']=='1'and abs(float(r['mm_max']))<.01 and abs(float(r['volume_discrepancy']))<.1 for r in p)
print('Passed digital ledger and nominal peer-free checks. All physical gates held.')


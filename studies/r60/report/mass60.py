"""Reconcile the S55, G57, EE58 and L36 comparisons once. No hardware interactions."""
from pathlib import Path
from collections import Counter
from decimal import Decimal
from csv import DictReader
import math,sys
s,g,e,l=map(Path,sys.argv[1:])
def rows(p,f):return list(DictReader((p/(f+'.csv')).open()))
def close(x,y):assert abs(x-y)<1e-6,(x,y)
G={r['scenario']:float(r['kg'])for r in rows(g,'mass')}
E={(r['host'],r['head']):r for r in rows(e,'mass')}
L={r['head']:r for r in rows(l,'vehicle36')if r['host']=='S54K' and r['pose']=='park_test' and r['wd']=='5'}
M={r['name']:float(r['kg'])for r in rows(l,'moments36')}
swap=rows(s,'swaps')
tare=sum(float(t['kg'])for t in swap)
growth=sum(float(t['kg'])for t in swap if t['method']=='radius-sensitivity')
close(4*math.pi*(75**2-70**2)*44*1.25e-6,growth)
P={(r['head'],float(r['reverse'])):float(r['kg'])for r in rows(s,'cases')if r['pose']=='park_test' and r['drive']=='5'}
close(P['L32',0],float(L['F34']['reference'])+tare)
close(G['nominal']-G['no_growth_tire'],growth)
close(G['EE58_plus2'],float(E['G56','trimmed_link']['mm629_7'])+G['nominal']-G['G56R']+2.)
print('S55 changes versus S54K, including tire growth and G57B nominal growth difference',round(tare,6),round(growth,6),round(G['nominal']-G['G56R'],6))
print('S55 park reference L32, retained 367g, then substituted heads with EE58')
print('L32',round(P['L32',0],6),round(P['L32',.367],6))
for name in ('F34','light_link','A36_link','trimmed_link'):
    ref='light_link' if name=='A36_link' else name
    delta=M[name]-M[ref]
    close(P[ref,0]+delta,float(L[name]['kg'])+tare)
    close(P[ref,.367],P[ref,0]+.367)
    add=float(E['S54',ref]['modified_kg'])
    new=P[ref,.367]+delta+add
    close(new,float(L[name]['ee58_separate'])+tare)
    print(name,'head kg',round(M[name],6),'arithmetic only kg',round(new,6),'all-in wheel target at 110kg',round(5+(110+growth-new)/4,5))
print('G57B trimmed head with EE58 plus independent 2kg growth',round(G['EE58_plus2'],6))
# S55 occurrence map is a scoped register. Service rigs and optional spares are separate.
lots=rows(s,'lots')
body={r['id']for r in rows(s,'body')}
assigned={};items={}
for r in lots:
    assert int(r['release'])==0 and r['id']not in items
    items[r['id']]=r
    entries=r['occurrences'].split()
    assert int(r['mapped'])==len(entries)
    for k in entries:
        assert k in body and k not in assigned
        assigned[k]=r['id']
for curr in ('USD_group','GBP_group'):
    nums=[Decimal(r[curr])for r in lots if r[curr]!='TBD']
    print('S55 scoped prices only',curr,len(nums),sum(nums))
print('groups',len(lots),'mapped distinct',len(assigned),'outside map',len(body)-len(assigned),'unpriced',sum(r['USD_group']==r['GBP_group']=='TBD'for r in lots))
assert items['E-WH-S']['quantity']=='4 ea' and int(items['E-WH-S']['mapped'])==8
assert items['E-FMNT']['source']==items['E-CHOLDER']['source']
# Check both sides independently. Bare connector and harness access differ.
for scene in ('G56','S54'):
    t=[r for r in rows(e,'access') if r['scene']==scene and r['port']in ('charge_capped','U_XT60')]
    c=[r for r in t if r['stage']=='covered']
    assert all(int(r['n']) for r in c)and len(c)==6
    print(scene,'closed obstructed',len(c),'still blocked when open',[(r['side'],r['mm'],r['block'])for r in t if r['stage']=='open' and int(r['n'])])
pair=next(r for r in rows(e,'BOM') if r['id']=='B30Sp')
assert Decimal(pair['USD_reference'])*int(pair['qty'])==Decimal(pair['reference_total'])==Decimal(items['E-B30']['USD_group'])
print('spare pair only USD',pair['reference_total'],'tool D/U masses kg',E['S54','F34']['fixtureD_kg'],E['S54','F34']['fixtureU_kg'])
F=rows(s,'service')
for label in sorted({r['stage']for r in F}):
    poses=[r for r in F if r['stage']==label]
    print(label,'overlap',sum(int(r['hits'])>0 for r in poses),'/',len(poses))
for k in ('reference','fresh','shared','late'):
    for n in ('one','two'):
        q=[r for r in rows(s,'losses') if r['case']==k and r['class']==n and float(r['crush'])==2]
        print(k,n,'strikes/36',sum(float(r['metal_mm'])<0 for r in q),'max kN 2mm',round(max(float(r['linear2mmN'])for r in q)/1000,4))


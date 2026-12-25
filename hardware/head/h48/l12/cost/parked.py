"""Compare only the L12 stay substitution against parked K10, USD planning assumptions."""
import argparse
import csv
import io
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Keep assertions enabled')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--write', action='store_true')
args = parser.parse_args()

def read(file):
    with (HERE / file).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def emit(file, columns, rows):
    f=io.StringIO(newline='')
    w=csv.writer(f,lineterminator='\n')
    w.writerow(columns.split())
    for row in rows:
        assert len(row)==len(columns.split())
        w.writerow([round(v,6) if isinstance(v,float) else v for v in row])
    if args.write:
        (HERE/file).write_bytes(f.getvalue().encode())
    assert (HERE/file).read_bytes()==f.getvalue().encode(),file

def close(a,b):
    assert abs(a-b)<.001,(a,b)

def total(rows,key):
    return sum(float(x[key]) for x in rows)

old={r['code']:r for r in read('code.csv')}
index={r['line_id']:r for r in read('../../l10/order-index.csv')}
offers={c:r for r in read('../../l10/head-offers.csv') for c in r['line_ids'].split('|')}
new=read('../results/stays.csv')
batches=read('audit.csv')
neck=[r for r in read('../../l10/costmake/batches.csv') if r['batch'] in ('K10','K05')]
assert sorted(r['batch'] for r in neck)==['K05','K10']
f3,=[r for r in batches if r['batch']=='F3']
close(total(neck,'partial_USD'),969.74)
assert Counter(r['group'] for r in new)==dict(strut=4,top=4,foot=4,cap=16)
assert len({r['id'] for r in new})==28
removed=['B105','B106','B109','B171','B172','B175','B225']
drops=[id for r in new for id in r['drop'].split('|')]
assert len(set(drops))==len(drops)==56
assert sorted(drops)==sorted(id for c in removed for id in index['S30-'+c]['cad_ids'].split('|'))
# Verify the same assembly sequence as the L12 loader without importing any CAD code.
installed={r['id']:float(r['gram']) for r in read('../../l8/native/members.csv')}
for file in ('../../l9/cad/register.csv','../../l10/neck/register.csv'):
    for r in read(file):
        if r['replaces'] in installed:
            del installed[r['replaces']]
        installed[r['id']]=float(r['g'])
assert {'K10_rail_-1','K10_rail_1'}<=installed.keys()
assert all(id not in installed for id in old['N01']['cad_ids'].split('|'))
assert len([k for k in installed if k.startswith('N9_shim_')])==4
assert set(drops)<=installed.keys()
print('Stay CAD %.3f g removed, %.3f g installed'%(sum(installed[id] for id in drops),total(new,'g')))
for r in new:
    v=list(map(float,r['bounds'].split()))
    ext=[round(v[j+3]-v[j],4) for j in range(3)]
    assert ext==dict(strut=[12.7,12.7,97.7],top=[8,8,12],foot=[10,10,16],cap=[5.5,5.5,13])[r['group']]
bars=[r for r in new if r['group']=='strut']
pieces=len(bars)
pitch=97.7+3+3
stock_mm=24*25.4
assert stock_mm//pitch==5
print('Lot balance %.1f mm before rejects, %.1f mm after one retry'%(stock_mm-pieces*pitch,stock_mm-(pieces+1)*pitch))
material=9.12
metal=['B105','B106','B109']
delta=[]
removed_in=removed_out=released=0
for c in removed:
    line='S30-'+c
    qty=int(index[line]['quantity'])
    if c in metal:
        ci=float(old[c]['delete_usd'])
        ce=float(old[c]['external_rate_usd'])
        removed_in+=ci
        removed_out+=ce
        purchase=0
        unit='process'
        ref='code.csv'
        item=old[c]['item']
    else:
        pack=offers[line]
        assert int(pack['pack_qty'])==1
        unit=float(pack['pack_price_usd'])
        purchase=qty*unit
        ci=ce=0
        released+=purchase
        item=pack['mpn']
        ref='../../l10/head-offers.csv'
    delta.append([line,item,-qty,unit,-purchase,-ci,-ce,'removed',ref,index[line]['cad_ids']])
close(released,10.16)
close(removed_in,359.64212)
close(removed_out,496.22042)
allowance=sum(4*float(offers['S30-'+k]['pack_price_usd']) for k in ('B171','B172'))
close(allowance,8.48)
cap_offer=offers['S30-B204']
cap_price=float(cap_offer['pack_price_usd'])
close(cap_price,.06)
assert cap_offer['mpn']=='Bolt Depot 6380' and int(cap_offer['required_qty'])==6
assert int(offers['S30-B225']['required_qty'])-16==4

# One mirrored program set and one common vise, sequential paid attendance throughout.
def route(yield_rate=.9,setup_factor=1):
    cam=30*setup_factor/60
    fixture=30*setup_factor/60
    run=pieces*(4+4+5+2)/60/yield_rate
    finish=pieces*(3+6)/60/yield_rate
    occupied=fixture+run
    paid=cam+occupied+finish
    return [yield_rate,cam,fixture,run,finish,occupied,paid,45*occupied+28.25*1.35*paid,
            85*cam+75*(occupied+finish)]

normal=route()
ops=[['shared vise',*normal],['80 percent',*route(.8)],['double setup',*route(.9,2)]]
emit('stay-operations.csv','case yield cam_h fixture_h run_h finish_check_h occupied_h paid_h internal_usd external_usd',ops)
om='https://www.onlinemetals.com/en/buy/aluminum/0-5-aluminum-square-bar-6061-t6511-extruded/pid/1113'
accu='https://accu-components.com/us/countersunk-socket-head-screws/'
for g,mpn,unit,cash,ref,state in [
    ('strut','Online Metals 1113',material,material,om,'One 24 in lot plus machining'),
    ('top','SSK-M4-12-10.9-Z','TBD','TBD',accu+'495099-SSK-M4-12-10-9-Z','Unknown pack and price'),
    ('foot','SSK-M5-16-10.9-Z','TBD','TBD',accu+'495106-SSK-M5-16-10-9-Z','Unknown pack and price'),
    ('cap','Bolt Depot 6380',cap_price,16*cap_price,'https://boltdepot.com/Product-Details?product=6380','Increment from 6 to 22 pieces')]:
    ids=[r['id'] for r in new if r['group']==g]
    ci,ce=normal[-2:] if g=='strut' else (0,0)
    delta.append(['H12_'+g,mpn,len(ids),unit,cash,ci,ce,state,ref,'|'.join(ids)])
emit('stay-delta.csv','line item installed_qty_delta usd_per_order_unit purchase_delta_usd internal_process_delta_usd external_process_delta_usd basis source cad_ids',delta)
assert sum(r[2] for r in delta)==28-56
assert sum(r[4]=='TBD' for r in delta)==2
close(sum(r[4] for r in delta if r[4]!='TBD'),material+16*cap_price-released)

# Optional recalculated NOX basket. Keep B084 and all other bar stock users.
bar=[r for r in read('../../l10/costmake/blanks.csv') if r['batch']=='bar' and r['id'] not in drops]
length=total(bar,'reserve_y')
close(length,418.8502)
assert 12*25.4<length+6<=18*25.4
stay_group,=[r for r in read('groups.csv') if r['group']=='stays']
resize=float(stay_group['potential_bar_usd'])
close(resize,192.76-143.21)
close(float(stay_group['potential_plate_usd']),0)
rows=[]
for mode,field,credit,t in [('internal','grouped_usd',removed_in,-2),
                            ('external','published_rate_case_usd',removed_out,-1)]:
    s30=total(batches,field)
    rail=float(f3[field])
    parked=s30-rail+total(neck,'partial_USD')
    for label,*times in ops:
        for cut in [0,resize]:
            process=times[t]
            replacement_limit=credit+released+cut-material-cap_price*16-allowance
            screw_limit=replacement_limit+allowance-process
            delta_usd=process-replacement_limit
            partial=parked+delta_usd
            close(partial,parked-credit-released-cut+material+cap_price*16+allowance+process)
            rows.append([mode,label,s30,-rail,total(neck,'partial_USD'),parked,-credit,-released,-cut,
                         material,cap_price*16,process,allowance,delta_usd,partial,
                         replacement_limit,screw_limit,-delta_usd])
emit('parked.csv','basis case s30_usd remove_F3_usd K10_K05_usd old_parked_usd remove_process_usd remove_buys_usd bar_credit_usd new_bar_usd added_caps_usd new_process_usd unresolved_screw_allowance_usd stay_delta_usd new_parked_proxy_usd break_even_process_usd break_even_screw_lot_usd saving_usd',rows)
for row in rows:
    if row[1]=='shared vise':
        print('%s, bar delta %.2f, parked %.2f to %.2f, saving %.2f, screw lot ceiling %.2f'%
              (row[0],row[8],row[5],row[14],row[17],row[16]))

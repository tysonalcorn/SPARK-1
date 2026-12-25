"""Generate a local, non-additive comparison against a supplied public SPARK-1 project."""
import csv,sys,math,hashlib
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
dest=Path(__file__).resolve().parent
src=Path(sys.argv[1])
def read(p):
    with (src/p).open() as f:return list(csv.DictReader(f))
assert hashlib.sha256((src/'BOM.csv').read_bytes()).hexdigest()=='e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
B={r["line_id"]:r for r in read("BOM.csv")}
cad={r["id"]:r["bounds_mm"]for r in read("cad/parts.csv")}
occ=read("validation/bom-occurrences.csv")
def row(i):
    return 'S30-B'+str(i)
targets=set(k for k,r in B.items() if r["make_buy"]=="Buy" and r["scope"]=="Vehicle" and r["extended_price"]=="TBD" and k.startswith("S30-B") and 171<=int(k[5:])<=230)
details={}
orders=[]
def add(group,ids,sku,label,supplier,usd,unit,qty,link,limit='',origin=''):
    assert not set(map(row,ids))&set(details)
    need=sum(int(B[row(i)]["quantity"])for i in ids)
    reserved=int(B[origin]["quantity"])if origin else 0
    packs=math.ceil((need+reserved)/qty)
    if origin:assert int(B[origin]["order_count"])==packs
    orders.append(dict(group=("Insert pack" if supplier=="Filastruder" else "Prior pack" if origin else "Socket comparison" if limit else "Hex nut comparison"),scope="Comparison only" if not origin else "Prior pack",supplier=supplier,sku=sku,price_reference=label,
          line_ids="|".join(map(row,ids)),installed=need,prior_line=origin,prior_reserved=reserved,
          order_unit=unit,pieces_per_unit=qty,units_in_scenario=packs,unused_pieces=packs*qty-need-reserved,
          currency="USD",unit_price=usd,scenario_extension=f"{D(usd)*packs:.2f}",charge_to="Already in "+origin if origin else "Outside Vehicle",
          observed="2026-12-25",source=link))
    for i in ids:
        k=row(i)
        r=B[k]
        rec=[v for v in occ if v['line_id']==k]
        assert len(rec)==int(r['quantity'])
        obs=[list(map(float,cad[v['cad_id']].split())) for v in rec]
        if limit:
            # Two transverse diameters, or one axis-normal diameter for the tilted B207.
            ds=[sorted([round(a[j+3]-a[j],3)for j in range(3)]) for a in obs]
            assert all(d[0]==d[1] or i==207 for d in ds),(k,ds)
            width=min(d[0] for d in ds)
            delta=round(float(limit)-width,3)
            assert delta>0
            reason="Catalog maximum exceeds nominal CAD head. Check actual recess and tool."
            if i in (172,174,176):reason+=" Also different grade or finish."
            if i in (173,178,179,180,227,230):reason+=" Alternative supplier only."
            if i in (181,189):reason+=" Check OEM horn kit first."
        else:
            width=delta=''
            reason=group
        details[k]=(sku,width,limit,delta,reason)
data=[["4773",[213,224],"M3x0.5 A2 hex nut","0.07",""],["6362",[196],"M2x0.4x5 A2 socket cap","0.09","3.98"],["6363",[201,207],"M2x0.4x6 A2 socket cap","0.10","3.98"],["6369",[211],"M2.5x0.45x5 A2 socket cap","0.09","4.68"],["6370",[230],"M2.5x0.45x6 A2 socket cap","0.09","4.68"],["6378",[182,218],"M3x0.5x6 A2 socket cap","0.05","5.68"],["6379",[183,217],"M3x0.5x8 A2 socket cap","0.06","5.68"],["6381",[203],"M3x0.5x12 A2 socket cap","0.06","5.68"],["6382",[190,212],"M3x0.5x16 A2 socket cap","0.06","5.68"],["6395",[187],"M4x0.7x14 A2 socket cap","0.09","7.22"],["7362",[216,223],"M2x0.4 A2 hex nut","0.07",""],["13249",[181,189],"M3x0.5x6 black oxide 12.9 flat socket","0.15","6.72"],["13251",[176,214],"M3x0.5x10 black oxide 12.9 flat socket","0.17","6.72"],["13252",[174],"M3x0.5x12 black oxide 12.9 flat socket","0.17","6.72"],["13258",[172],"M4x0.7x10 black oxide 12.9 flat socket","0.17","8.96"],["22449",[222],"M2x0.4x10 A4 socket cap","0.18","3.98"],["22450",[191,215],"M2x0.4x12 A4 socket cap","0.19","3.98"],["22459",[180],"M2.5x0.45x10 A4 socket cap","0.16","4.68"],["22460",[179],"M2.5x0.45x12 A4 socket cap","0.20","4.68"],["22470",[173,178,204],"M3x0.5x10 A4 socket cap","0.12","5.68"],["22478",[227],"M3x0.5x45 A4 socket cap","0.33","5.68"],["22479",[188],"M3x0.5x50 A4 socket cap","0.40","5.68"]]
for sku,ids,label,price,d in data:
    category="Fastener comparison" if d else "Check nut locking, engagement, trap and wrench."
    add(category,ids,sku,label,'Bolt Depot',price,'ea',1,'https://boltdepot.com/Product-Details?product='+sku,d)
url="https://www.filastruder.com/collections/cnc-kitchen/products/"
for ids,name,price,slug in (
 ([197,202,209],'M2 x 3','11.50','heat-set-insert-m2-x-3-100-pieces'),
 ([199,208],'M2.5 x 4','11.50','gewindeeinsatz-threaded-insert-m2-5-standard-100-stk-pcs'),
 ([206],'M3 x 5.7','10.90','heat-set-insert-m3-x-5-7-100-pieces')):
    add('Check OD, pilot, boss, pull-out and thermal cycling on printed coupons.',ids,name,'CNC Kitchen brass insert '+name,'Filastruder',price,'pack',100,url+slug)
for i,source in [(185,"ME-14"),(192,"ME-22"),(193,"ME-19")]:
    r=B[source]
    add("Conditional reuse. Verify tool, grade, runout, grip and thread depth.",[i],r['part_reference'].split()[0],r['part_reference'].split(' mm')[0].split(' ',1)[1]+' mm socket 12.9','AFT Fasteners',r['unit_price'],'pack',int(r['pieces_per_order_unit']),r['evidence'],origin=source)
assert set(details)<=targets
cross=[]
for k in sorted(targets):
    r=B[k]
    sku,width,limit,delta,reason=details.get(k,('TBD','','','',r['basis_or_open_issue']))
    cross.append(dict(line_id=k,item=r["item"],quantity=r["quantity"],unit=r["unit"],reference_sku=sku,cad_head_mm=width,catalog_max_head_mm=limit,excess_diameter_mm=delta,restriction=reason,status='Hold'))
def write(f,records):
    with (dest/f).open("w",newline="") as stream:
        w=csv.DictWriter(stream,records[0],lineterminator="\n")
        w.writeheader();w.writerows(records)
write('price-comparison.csv',orders)
write('line-map.csv',cross)
def calc(oo):
    return len(oo),sum(len(t['line_ids'].split('|'))for t in oo),sum(t['installed']for t in oo),sum(D(t['scenario_extension'])for t in oo)
for s in ['Bolt Depot','Filastruder','AFT Fasteners']:
    print(s,calc([r for r in orders if r['supplier']==s]))
print("Outside Vehicle",calc([r for r in orders if not r['prior_line']]))
print("Scope",len(targets),"mapped",len(details),"held",sorted(targets-set(details)))
print("Discrepancy",sum(bool(r['excess_diameter_mm'])for r in cross))

# Four line replacements for price-only comparison. Maximum dimensions are
# checked to drawing display precision, not an interference tolerance.
updates=[]
for k in sorted(targets):
    sku=details.get(k,("TBD",))[0]
    if sku not in ["4773","7362"]:
        continue
    info=next(x for x in orders if x["sku"]==sku)
    af,h=(5.5,2.4) if sku=="4773" else (4.0,1.6)
    for rec in (r for r in occ if r["line_id"]==k):
        a=list(map(float,cad[rec["cad_id"]].split()))
        z,flat,corner=sorted(a[j+3]-a[j] for j in range(3))
        assert abs(z-h)<.002 and abs(flat-af)<.002 and abs(corner-2*af/math.sqrt(3))<.002
    rr=B[k].copy()
    rr.update(part_reference="Bolt Depot "+sku+" DIN 934 "+info["price_reference"],
              basis_or_open_issue=rr["basis_or_open_issue"]+f" Max AF {af} mm and height {h} mm. Nominal comparison only. Verify grade, capture, locking, tap, tool and tolerance stack.",
              status="Unqualified nut comparison",currency="USD",unit_price=info['unit_price'],
              extended_price=f"{D(rr['quantity'])*D(info['unit_price']):.2f}",reference_date=info['observed']+" snapshot",
              cost_basis="LIST",order_count=rr['quantity'],order_unit="ea",pieces_per_order_unit="1",evidence=info['source'])
    updates.append(rr)
assert len(updates)==4 and sum(D(r['extended_price'])for r in updates)==D('2.10')
write('nut-price-replacements.csv',updates)


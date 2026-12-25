"""Generate incremental comparisons only. Never modifies a project register."""
from pathlib import Path
import csv
from decimal import Decimal as D
import sys

here=Path(__file__).resolve().parent
root=here.parents[1]
keys=(root/"BOM.csv").read_text().splitlines()[0].split(",")
rows=[]

def line(key,name,spec,n=1,supply=None,issue="",source="results/carrier.csv",scope="Alternative",unit="ea"):
    col=[f"G35-{key}","Power",name,spec,n,unit,"Review","G35 only",issue,"studies/g35/"+source,
         "","TBD","TBD","TBD",scope,"TBD","TBD","TBD","TBD",0,"NEW"]
    if supply:
        url,value=supply
        col[6]="Buy"
        col[9:14]=[url,"USD",value,f"{D(value)*n:.2f}","2026-12-25 comparison"]
        col[15:19]=["Catalog",n,"ea",1]
    assert len(col)==len(keys)
    rows.append(col)

def both():
    for i,(part,old) in enumerate(zip(("L0","L1","R0","R1"),range(27,31)),1):
        line("J"+str(i),"Forward return "+part,"J24_return"+part,
             issue=f"Replaces FR-0{old} or S33 trimmed equivalent. No additive count.",
             source="results/changes.csv")
    line("SK","Removable front shield","Raised T8_L1_leaf",issue="Replaces S-T8_L1_leaf. Reuse 4 S30 captive screw and clip stations instead of shortened S33 gauges.",source="results/changes.csv")
    for k,n in [("arch",2),("liner",2),("runner",2),("gate",2)]:
        line("F"+k,"Fixed A60 "+k,"Fixed branch "+k,n,issue="Instead of like S33 parts. Fixed branch only.",source="results/changes.csv")
    for stem,item,n in [("A","lower arch",2),("G","slide liner",2),("FA","front pad",2),("RA","rear pad",2)]:
        line(stem,"Swap bay "+item,"A30 fixed "+item,n,issue="Vehicle side once per conversion. Reuse S33 runners and keyed gates. No A60 branch.")
    for key,name,n in [("S1","floor",1),("S2","hood",1),("S3","drawbar",1),
                       ("S4","split cap",2),("S5","isolation liner",1)]:
        line(key,"Cassette "+name,name,n,issue="Per loaded A30 cassette. Bend, insulation, support and retention proof open.")
    for key,name,part,n,price in [("10","M4x10 A2 socket","6393",6,"0.08"),
                                  ("16","M4x16 A2 socket","6396",6,"0.10"),
                                  ("N4","M4 nylon insert nut","4793",8,"0.08")]:
        line(key,name,"Bolt Depot "+part,n,("https://boltdepot.com/Product-Details?product="+part,price),
             "Per cassette. Diameter, grade, engagement, supplier max, torque and locking open. Not installed stock.")
    line("SP","Optional additional A30","ABL-024030P",2,
         ("https://www.aegisbattery.com/products/aegis-24v-30ah-lithium-ion-battery-pack-nmc-24v-lithium-battery","419.99"),
         "Two additional packs for three segment scenario. PWR-01 and compatible charger separate. Never parallel. Add two cassette kits.",scope="Spare")
    line("W1","Transfer bed","Independent external dock",scope="Fixture",issue="Supported workshop only. No anchor specification.")
    for k,spec in [("W2","fork"),("W3","pin"),("W4","keeper M3x16"),("W5","locking nut M3")]:
        line(k,"Service "+spec,spec,scope="Fixture",issue="Independent restraint fixture gauge. Not qualified.")
    assert len(rows)==len(set(r[0]for r in rows))
    return rows


if __name__=="__main__":
    with Path(sys.argv[1]).open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(keys)
        w.writerows(both())

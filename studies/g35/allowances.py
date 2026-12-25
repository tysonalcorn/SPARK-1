"""Incremental shop exposures. No overlap with the S30 register or plate plan."""
from pathlib import Path
import csv,sys

items=[
# label, basis, units, setup, operation/unit, quality check, rough blank xyz, proxy
("common","Four 4 mm web returns G35-J1 to J4",4,45,22,18,140,48,18,"7075"),
("common","One shield G35-SK pending fresh slice",1,15,0,12,0,0,0,"print"),
("swap bay","Two replacement arches G35-A",2,60,55,20,225,112,24,"7075"),
("swap bay","Guide pads and stops G35-G FA RA",6,20,6,10,0,0,0,"unknown"),
("one cartridge","G35-S1 base two bends",1,25,24,10,430,195,2,"sheet"),
("one cartridge","G35-S2 hood flanges and lead relief",1,30,36,12,285,360,2,"sheet"),
("one cartridge","G35-S3 drawbar manifold",1,75,150,25,193,85,98,"billet"),
("one cartridge","G35-S4 split caps",2,25,10,5,34,22,10,"billet"),
("one cartridge","G35-S5 pack insulation and closure",1,15,20,10,0,0,0,"unknown"),
("fixed bay","Replacement arches",2,60,55,20,225,169,24,"7075"),
("fixed bay","Two new runners",2,50,42,15,267,60,28,"billet"),
("fixed bay","Two keyed gates",2,50,34,18,60,28,18,"7075"),
("fixed bay","Revised liners",2,20,15,10,0,0,0,"unknown")]
plate=621.66/(25.4*304.8*914.4)


def generate():
    for scope,task,n,a,b,c,x,y,z,method in items:
        t=a+b*n+c
        m=None
        if method=="7075":
            m=n*x*y*25.4*plate/.8
        if method=="sheet":m=n*x*y*2*2.7e-6*16/.7
        if method=="billet":m=n*x*y*z*2.7e-6*25/.8
        yield dict(group=scope,operation=task,pieces=n,setup_min=a,operation_min_each=b,inspection_min=c,
                   total_min=t,low_USD=round(t*75/60,2),middle_USD=round(t*100/60,2),high_USD=round(t*150/60,2),
                   rough_mm=" x ".join(map(str,(x,y,z)))if x else "TBD",basis=method,
                   allocated_material_USD=round(m,2)if m is not None else "TBD",status="unquoted comparison")


if __name__=="__main__":
    rows=list(generate())
    with Path(sys.argv[1]).open("x",newline="")as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for s in dict.fromkeys(r["group"]for r in rows):
        print(s,*(round(sum(r[k]for r in rows if r["group"]==s and r[k]!="TBD"),2)for k in ["total_min","middle_USD","allocated_material_USD"]))

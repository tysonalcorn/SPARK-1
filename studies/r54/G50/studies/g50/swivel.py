# SPDX-License-Identifier: MIT
from core import *
def run():
    # LHD-ALEV 125K swivel comparison, 170 mm total. Each 40 mm tire shown collapsed
    # to ±20 mm from pair midplane for a conservative minimum keep-out. Actual fork
    # spacing and plug clearances unmodeled. Disjoint fork plate.
    w=xc # local offset toward -X when straight
    objects={
       'plate':cub(-222,-82,171,281,164,170),
       'inward':cy(-202,186,62.5,62.5,40),
       'outward':cy(-202,226,62.5,62.5,40)}
    assembly('swivel',objects)
    old=read_gauge("low");obs={k:t for k,t in old.items()if not k.startswith(('LA_','RA_','LF_','RF_'))}
    tests=[];rows=[]
    for R in [226,165]:
        for a in range(0,360,45):
            shift=R-226;A=(-152,226,0);B=(-152,226,1)
            o={k:(t if k=='plate'else t.rotate(A,B,a)).translate((0,shift,0))for k,t in objects.items()}
            n=len(rows)
            hits=compare(str((R,a)),o,obs,rows)
            c=cq.Compound.makeCompound(list(o.values()))
            tests.append(dict(pivot=R,heading=a,port_over=dims(c)[4]-283,aft_over=-282-dims(c)[0],bounds=ext(c),pairs=len(rows)-n,hits=len(hits),obstacles=' '.join(hits)))
    save('swivel_bounds',tests);save('swivel_hits',rows)
if __name__=='__main__':run()

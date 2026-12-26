# SPDX-License-Identifier: MIT
"""Rigid translated set. Re-use all guard-vs-fixed intersections, test seam pairs once."""
from guard import *
def run():
    allrows=data('guard_neighbors')
    s=[i for i in data('guard_path') if float(i['radial'])==0]
    assert len(s)==44
    quarters={'J23_shell'+str(i) for i in range(4)}
    n=[i for i in allrows if float(i['radial'])==0]
    travel=sorted(set(float(r['up'])for r in s))
    area=zipfile.ZipFile(io.BytesIO(package('L23').read('kit.zip')))
    q=models(package('L23').read('kit.zip'))
    q={k:t for k,t in q.items()if k in quarters}
    assert len(q)==4
    # Nominal stationary seam intersection is invariant for common translation.
    seams=[]
    for i,t in q.items():
        for j,f in q.items():
            if i<j:
                seams.append(dict(A=i,B=j,overlap=intersect(t,f),distance_mm=t.distance(f)))
    save('seam',seams)
    log=[]
    for z in travel:
        ext=[r for r in n if float(r['up'])==z and r['obstacle']not in quarters]
        coupled=[r for r in n if float(r['up'])==z and r['obstacle']in quarters]
        log.append(dict(z=z,parts=4,checked=len(ext),external_hits=sum(float(r['mm3'])>1e-4 for r in ext),isolated_seam_hits=sum(float(r['mm3'])>1e-4 for r in coupled),group_seam_hits=sum(r['overlap']>1e-4 for r in seams)))
    save('collar_lift',log)
    assembly('guard_set',{k:t.translate((0,0,120))for k,t in q.items()})
    c=cq.importers.importStep(str(out/'guard_set.step')).solids().vals()
    assert len(c)==4 and all(t.isValid() for t in c)
    print('external',sum(r['checked']for r in log),'min seam',min(r['distance_mm']for r in seams),'external hits',sum(r['external_hits']for r in log))
if __name__=='__main__':run()

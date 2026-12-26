# SPDX-License-Identifier: MIT
"""Physical quantities are screening results. No operating authority."""
from loadcase import *
from duty import duty
from zipfile import ZipFile
def verify():
    contacts=data('port_stages')
    assert len(contacts)==22 and sum(int(t['hit'])for t in contacts)==2
    assert not any(int(t['hit'])for t in data('staged_hits')+data('skin_fit')+data('revised_fit'))
    assert sum(float(t['thread_overlap']) for t in data('threads')if t['y']=='309')==0
    vv=data('vehicle');assert len(vv)==len({r['id']for r in vv})==2138
    print('Checking assembled solids')
    vehicle=read_gauge('vehicle')
    assert all(math.dist(dims(vehicle[r['id']]),tuple(map(float,r['bounds'].split())))<.01 for r in vv)
    rows=[]
    # At each side: 3 mm lateral bias to clear the insulated handle, with the lids and screws absent.
    gauge=cub(145,243,277,483,234,302)
    for tag,s in [('D',1),('U',-1)]:
        skip=[tag+'0XT60',tag+'0SB50',tag+'fore_cover',tag+'aft_cover']
        t=flip(gauge,s);d=dims(t)
        nums=[r['id'] for r in vv if r['id']not in skip and not r['id'].startswith(tag+'lid_M4')]
        near=[k for k in nums if bb(d,tuple(map(float,next(r['bounds']for r in vv if r['id']==k).split())),0)]
        rows.append(dict(test=tag+'_key3',count=len(nums),near=len(near),value=sum(intersect(t,vehicle[k])for k in near),units='mm3'))
    rows.append(dict(test='body labels',count=len(vv),near=0,value=len(vehicle),units='solids'))
    for m in ['A','box','pod','guard','guide','draw_lugs','ports']:
        ids=[r['id']for r in data(m) if r['id'] in vehicle]
        rows.append(dict(test='valid '+m,count=len(ids),near=0,value=sum(not vehicle[k].isValid()for k in ids),units='invalid'))
    assert all(t['value']==0 for t in rows if t['units']!='solids')
    save('qa',rows)
    print('verified digital only')
if __name__=='__main__':verify()

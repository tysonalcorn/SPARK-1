# SPDX-License-Identifier: MIT
from core import *
def compose():
    add=read_gauge('hardware')|read_gauge('covers')|read_gauge('keeper')
    v=read_gauge('remain')
    v.update(add)
    export('vehicle',v)
    # New inboard retention must be tool-accessible prior to the electronics, with the nominal body in place as a comparison.
    rows=[]
    keep=read_gauge('keeper')
    b=read_gauge('keeper_keys')
    places={r['id']:list(map(float,r['bounds'].split())) for r in data('vehicle')}
    near={k:v[k]for k,c in places.items()if c[2]<72 and c[5]>11 and c[0]<64 and c[3]>-10}
    compare('body',keep,{k:t for k,t in near.items()if k not in keep},rows)
    compare('after',b,near,rows)
    compare('early',b,{k:t for k,t in near.items()if k!='D24_exclusion'},rows)
    save('keeper_whole',rows)
    print('done',len(v))
if __name__=='__main__':compose()

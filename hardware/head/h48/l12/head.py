from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'l11'))
from pods import *
OUT=HERE/'results'
def load_head():
    folders=[('l8','native','C7B.zip','members.csv','installed'),('l9','cad','N9.zip','register.csv','parts'),('l10','neck','K10.zip','register.csv','parts')]
    parts={}
    mass={}
    for stage,sub,src,ledger,key in folders:
        loc=HERE.parent/stage/sub
        index=rows(loc/ledger)
        with zipfile.ZipFile(loc/src)as z:
            names=z.read(key+'.txt').decode().splitlines()
            assert names==[r['id']for r in index]
            for r,q in zip(index,solids(z,key),strict=True):
                k=r['id']
                repl=r.get('replaces','')
                if repl and repl in parts:del parts[repl]
                parts[k]=q
                mass[k]=float(r.get('gram',r.get('g',0)))
    print('head records',len(parts))
    return parts,mass

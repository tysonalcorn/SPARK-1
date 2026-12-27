# SPDX-License-Identifier: MIT
"""Read occurrence names only from original project model containers. No private replay inputs."""
from pathlib import Path
import sys,csv,hashlib
from zipfile import ZipFile
S,G=map(Path,sys.argv[1:])
with (G.parent/'basis'/'L43_delta.csv').open()as f:d=[r for r in csv.DictReader(f)if r['group']=='base']
retired={r['id']for r in d if float(r['kg'])<=0}
added={r['id']for r in d if float(r['kg'])>0}
for file in [G.parent/'basis'/'G64.zip',G/'G65.zip',*[S/('S62-'+p+'.zip') for p in ('UK','UR','CK','CR')]]:
 with ZipFile(file) as z:lst=z.read('order.txt').decode().splitlines()
 assert len(lst)==len(set(lst))
 n=len(retired.intersection(lst));m=len(added.intersection(lst))
 print(file.name,hashlib.sha256(file.read_bytes()).hexdigest(),len(lst),'former',n,'replacement',m)
 assert (n,m)==(101,0)


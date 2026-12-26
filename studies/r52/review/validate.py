"""Validate source and extracted file identities before reviewing."""
import csv,hashlib,zipfile
from pathlib import Path
digest=lambda b:hashlib.sha256(b).hexdigest()
r=list(csv.DictReader(Path('inputs.csv').read_text().splitlines()))
assert len(r)==585
for k in ('G48','S47','L26','EE49'):
 m=[t for t in r if t['study']==k]
 f=Path('../input',m[0]['archive'])
 assert digest(f.read_bytes())==m[0]['sha256']
 with zipfile.ZipFile(f) as z:
  assert len(z.infolist())==len(m) and set(z.namelist())=={t['member']for t in m}
  for t in m:
   b=z.read(t['member'])
   assert len(b)==int(t['bytes']) and digest(b)==t['member_sha256']
   assert b==Path('..',k,t['member']).read_bytes()
 print(k,len(m),m[0]['sha256'])

assert digest(Path('../EE48/hardware/electrical/ee48/EE48-exit.step').read_bytes())=='98b44efe8eea19c463685d966496e86e8b38fc18cfbd3e8b3bb67ea948a533bd'
print('EE48-exit.step exact prior public logical asset')

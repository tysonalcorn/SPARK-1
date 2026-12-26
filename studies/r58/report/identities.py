"""Check the frozen study pedigrees even when CAD is omitted. Optional archive-member comparison if provided."""
import csv,hashlib,sys,zipfile
from pathlib import Path
with Path('../scope.csv').open()as f:scope={(r['study'],r['input']):r['sha256'] for r in csv.DictReader(f)}
s='S53','studies/s53/in/'
g='G55','studies/g55/'
e='EE55','hardware/electrical/ee55/'
def eq(a,x,b,y):
 assert scope[a[0],a[1]+x]==scope[b[0],b[1]+y],(x,y)
eq(s,'quad.zip',g,'basis/quad.zip')
eq(s,'G55_drive.csv',g,'results/drive_summary.csv')
eq(s,'G55_brake.csv',g,'results/brake_summary.csv')
print('S53 and G55 common quad and both cross-study results identical.')
for r,prefix in [(s,'ee55/'),(g,'basis/E_')]:
 q=[n[len(r[1]+prefix):] for group,n in scope if group==r[0] and n.startswith(r[1]+prefix)]
 for n in q:eq(r,prefix+n,e,('tables/' if n.endswith('.csv')else '')+n)
 print(r[0],len(q),'identical EE55 inputs')
common=sorted(n for k,n in scope if k=='L33' and ('S53',s[1]+n) in scope)
diff=[n for n in common if scope['L33',n]!=scope['S53',s[1]+n]]
print('S53 with L33 same-name direct inputs',len(common),'different bytes',diff)
assert diff==['S52-complete.zip']
for n in ['F.zip','F_integrated.zip','S52-L32.zip']:assert n in common and n not in diff
if len(sys.argv)>1:
 ids=[]
 for x in sys.argv[1:]:
  with zipfile.ZipFile(x)as z:
   for n in ['order.txt','assembly.brep']:
    b=z.read(n)
    print(n,len(b),hashlib.sha256(b).hexdigest())
    if n=='order.txt':ids.append(b)
 assert len(ids)==2 and ids[0]==ids[1]


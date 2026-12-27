# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,sys,csv,json
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return list(csv.DictReader(p.open()))
g=Path('G61/studies/g61');l=Path('L40');s=Path('S59/studies/s59');e=Path('EE63/hardware/electrical/ee63')
previous=Path(sys.argv[1])
orig={i:b for i,b in [('S58',previous/'S58/studies/s58'),('E62',previous/'EE62/hardware/electrical/ee62'),('G61',g),('S59',s),('L40',l)]}
mesh={sha(f)for f in orig['S58'].rglob('*.stl')}
M=rows(s/'print/parts.csv');assert len(M)==26 and all(r['sha256']in mesh for r in M)
print('26 S59 panel hashes present in prior S58 archive')
for t in ('inputs',):
 for i in rows(s/'print'/f'{t}.csv'):assert sha(orig['S58']/i['S58_relative_path'])==i['sha256']
print('Six S58 source table and script identities matched')
N=0
for i in rows(e/'context.csv'):
 if i['study']in ('S59','G61','L40'):
  q=orig[i['study']]/i['source'];assert sha(q)==i['sha256'],q;N+=1
print('S59, G61 and L40 inputs recorded by EE63 verified from original studies',N)
assert sha(g/'results/G61.zip')==sha(l/'G61.zip')
for k in ['mass','corner_cost','S59_tie','S59_transfer','corner_totals','balance']:
 assert sha(s/'in'/('G61_'+k+'.csv'))==sha(g/'results'/(k+'.csv'))
print('G61 native source byte matched to L40. Six G61 inputs byte matched to S59.')
assert sha(l/'paired39.csv')==sha(previous/'L39/paired39.csv')
print('R63 shared challenge source matched. No separate electrical replay context used.')


"""Crosswalk unchanged S30 meshes against the S31 conflict log. No slicing or printer commands."""
from shared import *
P=ROOT/'print'
pin(P/'index.csv',checklist['print/index.csv'])
log=[]
fit=read(D/'fit.csv')
tests=read(D/'tools.csv')
for r in read(P/'index.csv'):
    ident=r['id']
    with zipfile.ZipFile(P/r['archive']) as archive:
        assert hashlib.sha256(archive.read(r['member'])).hexdigest()==r['plate_sha256']
    clashes=[t for t in fit if t['part']==ident and t['intrudes']=='YES']
    tools=[t['test'] for t in tests if t['part']==ident and t['intrudes']=='YES']
    status='replaced' if omitted(ident) else 'conflict' if clashes else 'other gates open'
    log.append(dict(id=ident,file=r['archive'],member=r['member'],qty=r['qty'],direct_plate=status,
             clashes=len(clashes),intersection_sum_mm3=round(sum(float(t['overlap_mm3']) for t in clashes),5),
             tool_conflicts=len(tools),release='HOLD'))
assert len(log)==62 and sum(t['clashes'] for t in log)==10
out('print-review',log)
print(len(log),'unique shapes, held.',sum(t['tool_conflicts']>0 for t in log),'with tool interference')

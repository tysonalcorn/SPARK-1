"""Run the evidence from frozen archives in the stated order. No hardware access."""
from pathlib import Path
import sys,csv,subprocess,tempfile,hashlib
from collections import Counter
d=Path(__file__).resolve().parent
def read(folder,k):return list(csv.DictReader((folder/(k+'.csv')).open()))
def audit(x):
 r=read(x,'geometry')
 assert Counter(a['status']for a in r)=={'match':1949,'replace':36,'install':75}
 for k in ('axial','g46_space','offset_space'):
    grid=[v for v in read(x,k)if v['mode']=='intact']
    assert len(grid)==10 and sum(int(t['grid'])for t in grid)==22831114 and all(int(t['free'])==0 for t in grid)
 assert len(read(x,'g46_energy'))==276 and len(read(x,'g46_continuation'))==192
 assert all(r['release']=='0'for f in x.glob('*.csv')for r in read(x,f.stem))
 assert len([a for a in read(d/'snapshot','installed') if int(a['hit']) and a['label']=='driver vs lower'])==8
 for mode,val in [('warm',39.6325871),('stress',39.1853154)]:
    pt=next(t for t in read(x,'g46_peak')if t['load']==mode and t['ocv']=='42' and t['nominal_or_growth_coil_W']=='14')
    assert abs(float(pt['weak'])-val)<.00001
 print('Verified',len(list(x.glob('*.csv'))),'tables and',sum(len(read(x,p.stem))for p in x.glob('*.csv')),'rows')
audit(d/'tables')
if len(sys.argv)>1:
 assert len(sys.argv)==5
 with tempfile.TemporaryDirectory()as f:
    x=Path(f)
    for script in ('check','model','charge','mount','brake','offset'):
        subprocess.run([sys.executable,'-B',str(d/(script+'.py')),str(x),*sys.argv[1:]],check=True)
    audit(x)
    for p in (d/'tables').glob('*.csv'):assert p.read_bytes()==(x/p.name).read_bytes(),p.name
    print('Replay matches every result byte')

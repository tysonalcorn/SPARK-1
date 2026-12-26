"""S51 brake release duty applied to EE53 without counting EE53 backup twice. No hardware approval."""
from contextlib import redirect_stdout
import io
with redirect_stdout(io.StringIO()):
 from rails import *
from pathlib import Path
d=Path('../EE53/hardware/electrical/ee53/tables')
window={3,6,7,8,9,13,15}
s=samples[0]
h=sum(t[0] for i,t in enumerate(s)if i in window)/3600
assert h==1.85 and h*40==74
# EE53's aggregated row covers the existing pair. Treat a separate middle pair as incremental.
if (d/'components.csv').is_file():
 sel=[t for t in read('components')if tuple(t[k]for k in ['case','mode','route','n','j','rail','load'])==('wired','stress','mixed3','1','1','D','brake coils')]
 assert len(sel)==1 and float(sel[0]['Wh'])==74
print('three-hour proxy, original brake allowance Wh and inferred hours, extra pair W',40*h,h,35.2)
for eta in (.85,.82):
 for case in ['none','when moving','continuous']:
  plus=35.2/eta if case!='none' else 0
  q=[(t,u,v+(plus if i in window or case=='continuous' else 0)) for i,(t,u,v) in enumerate(s)]
  charge,_,first,_,_=integrate(q,True)
  burst=dc(1.25*charge[1],peak[1]+plus)
  print(eta,case,'D Ah, additional Wh, D reserved burst V, reserve time min',*fmt((charge[1],plus*(3 if case=='continuous'else h),burst)),None if first is None else round(first[0],3))
print('gross constant 40V model incremental at 85% continuous and motion-only Ah',fmt((35.2*3/.85/40,35.2*h/.85/40)))
minX=71.59022418243819
print('ideal lateral centering, max CG height at sill X using either front loss, mm',round(10*(37.5+(222-24)*138.5/458-24-minX),4))

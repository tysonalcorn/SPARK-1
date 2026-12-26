"""Cross-check the overlapping L28 / S49F / EE51 comparison boundaries."""
from pathlib import Path
import csv,math,re
def rows(path):return list(csv.DictReader(Path(path).open()))
pair=rows('../S49F/studies/s49/out/combined.csv')
extra=float(re.search('case mass delta g ([0-9.]+)',Path('head.txt').read_text()).group(1))/1000
for k in pair:
 if k['head']!='yaw comparison' or float(k['module_kg'])!=5:continue
 m=float(k['kg'])+extra
 print(k['electrical'],'case sensitivity kg',round(m,6),'at 110 kg per unit cap', round(5+(110-m)/4,6))
# L28 resistive model and 85% drive conversion. This compares L28 terminal demand and excludes upstream losses.
c=rows('../L28/copper.csv')
for t in c:
 T,K,R=(float(t[i]) for i in ('torque','Kt','Rll'))
 w=(1.5*R*(T/K)**2+T*math.pi/30)/.85
 assert abs(w+83.4-float(t['simultaneous_pick_W']))<1e-6
 assert abs(w+9.3-float(t['hold_rail_W']))<1e-6
for torque in sorted(set(float(t['torque'])for t in c)):
 a=[t for t in c if float(t['torque'])==torque]
 print('Nm',torque,'L28 hot released and pickup maxima W',*[round(max(float(t[k])for t in a),3)for k in ('hold_rail_W','simultaneous_pick_W')])
print('pickup coil-only increment J over 140 ms',round((83.4-9.3)*.14,3))
print('EE51 modeled yaw + coil W',95+12.4)
phases=rows('../EE51/hardware/electrical/ee51/tables/phases.csv')
for plan in ['mixed3','mixed4','survey']:
 k=[r for r in phases if r['case']=='shared'and r['mode']=='stress' and r['route']==plan and r['n']=='1']
 print(plan,'seconds',sum(float(r['s'])for r in k),'yaw on s',sum(float(r['s'])for r in k if int(r['on'])))


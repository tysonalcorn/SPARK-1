# SPDX-License-Identifier: MIT
"""Compare substitutions. Values are study envelopes, not complete, integrated or weighed builds."""
from pathlib import Path
from math import isclose
import sys,csv
g,s,e=map(Path,sys.argv[1:])
def rows(p,t):
    with (p/(t+'.csv')).open()as f:return list(csv.DictReader(f))
def near(a,b):assert isclose(float(a),b,abs_tol=.000002),(a,b)
gross=next(r for r in rows(g,'gross') if r['pose']=='park' and float(r['each'])==.45)
weights=[float(x['kg']) for x in rows(g,'weights')]
old=-sum(min(0,x)for x in weights)
new=sum(max(0,x)for x in weights)
near(gross['cradle'],new-old)
nose=float(gross['nose4'])
base=float(gross['G70'])
model=base+new-old+nose
near(gross['kg'],model)
m={r['id']:float(r['kg'])for r in rows(e,'matrix')}
near(m['G71mass'],model)
print('G70 %.4f kg less %.4f removed plus %.4f replacements and %.4f register yields %.4f kg.'%(base,old,new,nose,model))
delta=float(rows(g,'key')[0]['four_mass_delta'])
print('Separate open key correction on four stations changes %.3f g. Already-integrated claim excluded.'%(1000*delta))
for r in rows(s,'tool_mass'):
    existing=float(r['no_hand_credit_kg'])-float(r['conditional_kg'])
    print('S67 %s existing hand credit %.2f g. Substitution only %+.2f g. Full extra %.2f g.'%(r['branch'],1000*existing,float(r['grams_model'])-1000*existing,float(r['grams_model'])))
near(m['L48tool']-m['L48'],float(rows(s,'tool_mass')[0]['grams_model'])/1000)
parts={r['name']:float(r['kg'])for r in rows(e,'provisions')}
near(m['A24']-m['B44'],sum(parts.values()))
print('A24 %.4f kg on tray including pack. Total %.4f kg above B44.'%(parts['tray'],sum(parts.values())))
growth=m['B44']+7.4
print('B44 electrical %.4f kg. With 7.400 kg G71 growth provision %.4f kg. Increment %.4f kg.'%(m['B44'],growth,model-growth))
# R71 EE71 table stagger_moment.csv row at dx=26 mm. The A24 frame already carries the change.
stagger=.02713932
print('Constant host substitution only. G71 with A24 %.3f kg or T51 %.3f kg before and %.3f kg after stagger. No combined fit assumed.'%(model+m['A24']-m['B44'],model+m['T51']-m['B44'],model+m['T51']-m['B44']+stagger))

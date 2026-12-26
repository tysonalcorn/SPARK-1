"""Original R49 ledger cross-check and static reactions. No operational use."""
from cad import *
import numpy as np
def block(m,x,y,z):return float(m)*np.array([1,float(x),float(y),float(z)])
def row(r):return block(r['kg'],r['x'],r['y'],r['z'])
curr={r['id']:r for r in table('centres.csv')}
prev={r['id']:r for r in table('L22-centres.csv')}
kit=model('kit.zip')
def vec(r):return block(float(r['g'])/1e3,r['x'],r['y'],r['z'])
parts={}
for k,t in kit.items():
 density=1.27 if 'shell'in k else 2.7 if 'boss'in k else 7.85
 parts[k]=block(vol(t)*density*1e-6,*t.Center().toTuple())
 assert np.allclose(parts[k],vec(curr[k]),atol=1e-6)
assert len(prev)==710 and len(curr)==658 and len(set(prev)-set(curr))==68 and set(curr)-set(prev)==set(kit)
old=sum(map(vec,prev.values()))
new=sum(parts.values())+sum(vec(prev[n])for n in set(prev)&set(curr))
assert np.allclose(new,sum(map(vec,curr.values())),atol=1e-6)
print('Mass and centroid mm',new[0],new[1:]/new[0],'kit kg',sum(parts.values())[0], 'difference kg',new[0]-old[0])
def key(r):return tuple(r[k]for k in ('model','pack','level','pose','load','prop_kg'))
ref={key(r):row(r)for r in table('mix45/cases.csv')}
assert len(ref)==360
al=table('allowance.csv')
err=[]
for r in table('integration.csv'):
 lev=r['level'];band=r['band']
 t=ref[key(r)]-old+new
 if band!='same':t-=block(.50,0,0,940)
 if band=='schedule':
  for i in al:t+=block(i[lev+'_kg'],0,0,i['z'])
  t-=block({'low':.05,'mid':.15,'high':.30}[lev],0,0,600)
 err.append(abs(t-row(r)))
 if band=='schedule' and r['model']=='OEM'and lev=='mid'and r['load']=='common'and r['pose'] in ('park','button1371.6'):print(key(r),t[0],t[3]/t[0])
print(len(err),'cases, maximum mass and moment error in kg and kg mm',np.max(err,axis=0))
assert len(err)==1080 and max(e[0]for e in err)<1e-6
for lev in ['low','mid','high']:
 print(lev,'head without brake',new[0]+sum(float(i[lev+'_kg'])for i in al if i['group']!='drive_protection'))
# Rotating load is distinct from the installed head mass. Max yaw and overturning are separate sign combinations.
for r in table('L22-bearing.csv'):
 if r['part']!='CRBS808VUU':continue
 m,h,g=map(float,[r['kg'],r['z_cg'],r['axial_g']])
 H=m*4.5*9.80665
 F=m*g*9.80665
 M=math.sqrt(2)*((h-968.2)*H/1000+.05*F)
 static=math.sqrt(2)*H+2*M/.088+.44*F
 ratio=15500/(3*static)
 assert abs(ratio-float(r['fs']))<1e-6
 if g==5.5 and m==3.8:print('3.8 kg at Z',h,'bearing screen',ratio,'kg at screen 3',ratio*m/3,'separate yaw',H*.1)
# Two bolt tension couple. The guard crest at 978.4 is above both screws.
tension=50*(978.4-901)/(916-901)
print('50 N single sector load, upper bolt, N',tension,'seat MPa',tension/(math.pi*(3.55**2-2.4**2)))
print('50 N applies moment after losing high/low screw (N m)',50*.0774,50*.0624)
W=6.810599389*9.80665
h=.3652
print('Unanchored 300 mm table, eccentric 70.71mm toward push, force at tip screen', W*(.15-.05*math.sqrt(2))/h)
print('50 N push and eccentric gravity (Nm)',50*h+W*.05*math.sqrt(2),'vs centered restoring',.15*W)


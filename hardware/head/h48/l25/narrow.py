"""Overlay only D upper changes, preserving drive and 20 Ah upper dispatch."""
from ledger import *
D=[]
for r in read('EE-D_totals'):
 if float(r['hub_adjust'])!=0:continue
 H=part(r,'total_kg')
 for key,x in [('G46 source D',H),('L25 panel',H+change),('trial +.35 kg',H+change+swing+vec(.35,0,0,919))]:D.append(out(r['shoulder']+' '+key,x))
save('D-mass',D)
d={(r['demand'],r['route'],int(r['n']),int(r['j']),int(float(r['OC'])),float(r['R'])):r for r in read('EE-D_energy') if int(r['growth'])==3}
M=[]
for p in rows:
 if p['open_V']!=42:continue
 for e,r in [(44,.44),(48,.44),(51.2,.44),(48,.54)]:
    q=d[p['mode'],p['route'],p['n'],p['j'],int(e),r]
    if p['id']=='EE47':assert abs(p['U_Ah']-float(q['U_H20_Ah']))<1e-5
    u=p['U_Ah'];g=float(q['D_Ah'])
    M.append(dict(id=p['id'],mode=p['mode'],route=p['route'],n=p['n'],leg=p['j'],U_Ah=u,D_Ah=g,OC_D=e,R_D=r,OC_U=42,U_H20=12-u,D_SC9=5.4-g,D_adverse7=4.2-g,drive_Vmin=q['min_drive_V'],heel_V=q['least_module_V_if_0p5V_weaker'],upper_Vmin=p['Vmin'],release=0))
save('D-legs',M)
print('D legs',len(M))

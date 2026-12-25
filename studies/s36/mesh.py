"""Group triangles by visibility and finish for Blender. Never modifies a body."""
from readback import *
import gzip,json
h=Path(sys.argv[1])/'hardware/head/h48'
colors={r['id']:r['sRGB']for r in read(h/'l8/native/members.csv')}
iv='F6EDD9'
nv='173661'
dk='162333'
orange='FA6423'
teal='216377'
silver='AEC6D6'
def layers(k):
    omit=k in ('D24_exclusion','N40_keepout')or k.startswith('G25_')and k.endswith(('_sweep','_tool'))
    trim=k.startswith(('T8_','T9_','P9_','W9_','S9_','S36_apron','R9_','TR_hatch','V25_','S5_','C7_','R5_','H9_panel','H9_lid','Fit_','trim_','IO14_S_skin','N9_door','N9_rivet','N9_fixed','N9_insert','N9_cap'))or k.startswith('J11_') and ('skin'in k or k.endswith('_panel'))
    c=silver
    if k in colors:c=colors[k]
    elif trim:
        c=iv
        if any(t in k for t in ('_dark','slot','brow','socket','cap','rim','keel','target','door','hub','inlay','sweep','line','insert','clip','_tab','screw','M3','shield','_cover','fixed','T9_')):c=nv
        if any(t in k for t in ('_band','inset','_lip','stripe','flash','halo','slash','heel_tab','_line','chevron','_rivet')):c=orange
    elif k.startswith(('G28_','C24','E25_','J11_','G23_','C30','H27','J24','L_','IO14_','yoke','T26','T29','R28','J25','P6','T28')):c=teal
    elif k.startswith(('tire','rotor','pod_','hub','ports','Depth','Laser','C24S','G25','mattress','sidepad','J2_','H8','M6_','N-','N6','N9','D3','F125','F-125','K10','E5','AD','G9','DV','S25','C24F','C24S')):c=dk
    elif k.startswith(('nut','bush','endbolt','hoopbolt','pan36','N40','S25','stemnut','tiebolt','forkbolt','seat','podbolt','endliner')):c=orange
    if k.startswith(('R5_panel','H9_panel','H9_S04_visor'))and k not in colors:c=iv
    if k.startswith('S5_'):c=nv
    if k.startswith('G28_')and k.endswith('gauge'):c='406578'
    if k.startswith('G28_')and '_M'in k:c=silver
    if k.startswith(('G23_palm','TR_pan','H27_finger')):c=nv
    if k.startswith('S25_')and 'cable'in k:c=orange
    if k=='TR_pan':c=iv
    if k.startswith('tire'):c='232932'
    return ('hidden' if omit else 'cover' if trim else 'all'),c.strip('#')
groups={}
log=[]
for k,q in body.items():
    layer,c=layers(k)
    log.append(dict(id=k,visibility=layer,sRGB=c))
    if layer=='hidden':continue
    v,t=q.tessellate(.16,.21)
    verts,tris=groups.setdefault(layer+'_'+c,([],[]))
    n=len(verts)
    verts.extend([tuple(round(s/1000,7)for s in pt.toTuple())for pt in v])
    tris.extend([(i+n,j+n,b+n)for i,j,b in t])
save('appearance',log)
with gzip.open(sys.argv[2],'wt',compresslevel=2)as f:json.dump(groups,f,separators=(',',':'))

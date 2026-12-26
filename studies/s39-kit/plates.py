"""Read offline Orca summary and deposited bounds for the S39 geometry. Never written to a machine."""
import sys,csv,re,math,zipfile,hashlib
from pathlib import Path
import collections
def hx(b):return hashlib.sha256(b).hexdigest()
def fields(r):return list(csv.DictReader(open(r)))
def parse(path):
    blob=path.read_bytes()
    rows=blob.decode().splitlines()
    config=dict(x[2:].split(' = ',1) for x in rows if x.startswith('; ') and ' = ' in x)
    for k,v in {'printer_settings_id':'Flashforge Creator 5 Pro 0.4 nozzle','filament_settings_id':'"Flashforge PETG Pro @FF C5P"','print_settings_id':'0.20mm Standard @FF C5','brim_width':'8','brim_type':'outer_only','curr_bed_type':'Textured PEI Plate','enable_prime_tower':'0','printable_area':'0x0,256x0,256x256,0x256','printable_height':'256','support_type':'normal(auto)','enable_support':'0' if path.parent.name.startswith('practice') else '1','enable_arc_fitting':'disabled'}.items():
        assert config[k]==v,(k,config[k],v)
    assert 'M140 S85' in rows and 'M83' in rows and 'M82' not in rows
    assert {r.split()[0] for r in rows if re.match(r'^T\d',r)}=={'T0'}
    f='Custom'
    L=x=y=z=0
    x1=y1=999
    x2=y2=z2=wmax=0
    e=collections.Counter()
    for line in rows:
        if line.startswith(';TYPE:'):f=line[6:];continue
        if line.startswith(';WIDTH:'):wmax=max(wmax,float(line[7:]));continue
        if line.startswith(';LAYER_CHANGE'):L+=1;continue
        if not line.startswith(('G1 ','G0 ','G2 ','G3 ','G91','G92')):continue
        if L and f!='Custom':assert line.startswith(('G0 ','G1 ')),line
        if not line.startswith(('G1 ','G0 ')):continue
        ax={s[0]:float(s[1:]) for s in line.partition(';')[0].split()[1:] if s[0] in 'XYZE'}
        X,Y,Z=ax.get('X',x),ax.get('Y',y),ax.get('Z',z)
        if L and f!='Custom' and ax.get('E',0)>0 and (X!=x or Y!=y):
            x1,y1,x2,y2=min(x1,x,X),min(y1,y,Y),max(x2,x,X),max(y2,y,Y)
            z2=max(z2,Z)
            e[f]+=ax['E']
        x,y,z=X,Y,Z
    assert wmax<1 and e['Brim']>0 and z2<=256 and L>0
    support=(e['Support']+e['Support interface'])
    secs=sum(int(n)*k for n,k in zip(re.findall(r'(\d+)[dhms]',rows[0]),[86400,3600,60,1]))
    density=math.pi*(1.75/2)**2*1.27/1000
    assert secs>0 and min(x1,y1,256-x2,256-y2)>0.5
    return dict(layers=L,seconds=secs,total_g=float(config['filament used [g]']),support_xy_g=round(support*density,2),brim_xy_g=round(e['Brim']*density,2),xy_minmax_mm=f'{x1} {y1} {x2} {y2}',edge_after_half_mm=round(min(x1,y1,256-x2,256-y2)-.5,3),max_deposited_z=z2,largest_width_tag=round(wmax,5),tool='T0',support='auto' if config['enable_support']=='1' else 'off',prime_tower='off',release=0)
def scan(d):
    result=[]
    for run,file in [('textured','../s39/results/skin.zip'),('vertical','results/upright.zip')]:
        z=zipfile.ZipFile(file)
        for r in fields('../s39/results/skin.csv'):
            name=r['id']+'.stl'
            if name not in z.namelist():continue
            h=hx(z.read(name))
            assert h==hx((d/('stl' if run=='textured' else 'ortho')/name).read_bytes())
            p=d/run/r['id']/'plate_1.gcode'
            item=dict(id=r['id'],up=r['up'] if run=='textured' else '+Z',mesh_sha256=h,**parse(p))
            result.append(item)
    z=zipfile.ZipFile('results/sections.zip')
    for r in fields('results/sections.csv'):
        key=r['id']
        assert r['sha256']==hx(z.read(key+'.stl'))==hx((d/'ortho'/(key+'.stl')).read_bytes())
        result.append(dict(id=key,up='+Z',mesh_sha256=r['sha256'],**parse(d/'vertical'/key/'plate_1.gcode')))
    assert len(result)==21
    return result
if __name__=='__main__':
    rows=scan(Path(sys.argv[1]))
    target=Path('results/plates.csv')
    if target.exists() and len(fields(target))==21:
        assert fields(target)==[{k:str(v) for k,v in a.items()} for a in rows]
    else:
        with open(target,'w') as o:
            w=csv.DictWriter(o,rows[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    for batch in (rows[:2],rows[2:10],rows[10:18],rows[18:]):
        print([sum(x[k]for x in batch) for k in ('total_g','seconds','support_xy_g')],min(x['edge_after_half_mm'] for x in batch))


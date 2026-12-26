# SPDX-License-Identifier: MIT
import bpy,math,numpy as np,sys,pickle,io,zipfile,csv
from pathlib import Path
from mathutils import Vector
from functools import lru_cache
path,source,prefix,sz,samples,mode=sys.argv[sys.argv.index('--')+1:]
p=Path(path);l=zipfile.ZipFile(source)
def lib(f,c):return {r['id']:r[c]for r in csv.DictReader(io.StringIO(l.read(f).decode()))}
pal=lib('palette.csv','rgb');hp=lib('colors.csv','sRGB')
nav='192C4A';orange='FA6919';iv='F4E9D6';dark='101929'
def paint(k,gr):
    a=k.split('-',1)[1]if k[0].isdigit()else k
    for items,h in [(('H9_panel','R5_panel','C7_blind_panel','E5_fascia','S5_upper'),'sectors'),(('H9_GV_opal',),'halo'),(('H9_IR_front_bezel',),'iris'),(('H9_IR_lens',),dark),(('H9_IR_lip','H9_S04_visor','P6_cup'),nav),(('H9_cheek_rim','H9_Halo_rim_bead','H9_Integral_antenna_cap'),orange),(('N9_fixed','N9_door'),'collar'),(('D14_',),orange if 'accent'in a else 'grill'),(('G25_',),'1A1E26'),(('G23_palm',),'hand'),(('G28_',),'465A6D'if 'case'in a or 'out'in a else nav),(('T26_','TR_pan','T29_yoke'),nav),(('T9_','H8_','P9_','cowl_M','bezel'),'405365'),(('trim_forearm',),'forearm'),(('trim_tray',),'tray'),(('cowl_',),'fairing'),(('B60_volume','top','cheek_-1','cheek_1','cassette_floor','back'),'226E73'),(('stay_L','stay_R','keeper_','runner_'),'C36B29'),(('H9_GL_guard_PC',),'FBFBFB')]:
        if a.startswith(items):return h
    return hp.get(a,'73838C')if gr=='neck'else pal.get(a,'9DAEB7')
def layer(k,g):
    if k.split('-')[0]in ('1847','1850','1853'):return 'skip'
    if k[0].isdigit() and int(k.split('-')[0])in [1654,1786,1788,1790,1792,1794,1796,1798,1800]:return 'analysis'
    if g in ('08-shell','cover','finish')or k.startswith(('H9_panel','H9_skin','H9_lid','H9_cheek','N9_fixed','N9_door','R5_','C7_blind','E5_fascia','S5_','H12_','H9_register'))or '-V25_'in k or '-R9_'in k:return 'skin'
    return 'chassis'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=int(samples);S.cycles.use_denoising=False;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transmission_bounces=4;S.cycles.sample_clamp_indirect=2;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.075;S.cycles.adaptive_min_samples=5
S.render.resolution_x=int(int(sz)*.78);S.render.resolution_y=int(sz);S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=bpy.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.25,.28,.32,1)
@lru_cache(None)
def make(h):
    m=bpy.data.materials.new(h);m.use_nodes=True;n=m.node_tree.nodes;link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    def setv(u,v):
        if isinstance(v,bpy.types.NodeSocket):link(v,u)
        elif isinstance(v,str):u.default_value=(*tuple((int(v[j:j+2],16)/255.)**2.2 for j in (0,2,4)),1)
        else:u.default_value=v
    def op(key,a,b=1):
        t=n.new('ShaderNodeMath');t.operation=key;setv(t.inputs[0],a);setv(t.inputs[1],b);return t.outputs[0]
    def mix(a,b,t):
        k=n.new('ShaderNodeMixRGB');setv(k.inputs[0],t);setv(k.inputs[1],a);setv(k.inputs[2],b);return k.outputs[0]
    def span(v,a,b):return op('MULTIPLY',op('GREATER_THAN',v,a),op('LESS_THAN',v,b))
    def mul(x,y):return op('MULTIPLY',x,y)
    def add(x,y):return op('ADD',x,y)
    xyz=n.new('ShaderNodeSeparateXYZ');link(n.new('ShaderNodeNewGeometry').outputs['Position'],xyz.inputs[0]);x,y,z=[mul(k,1000)for k in xyz.outputs]
    val=h
    if h=='sectors':
        a=mul(op('ARCTAN2',y,x),180/math.pi)
        val=mix(iv,nav,add(add(span(a,-145,-66),span(a,-38,36)),span(a,66,145)))
        val=mix(val,orange,add(span(a,-104,-88),add(span(a,-38,-18),span(a,76,98))))
        val=mix(iv,val,span(z,1064,1130))
        val=mix(val,nav,mul(span(z,994,1007),span(a,-122,-76)))
    if h=='collar':val=mix(mix(dark,nav,span(z,920,957)),orange,span(z,918,924))
    if h=='grill':
        val=mix(nav,iv,span(z,40,61))
        for zc in [82,101,120,139]:val=mix(val,'0C1726',mul(span(z,zc,zc+6),span(op('ABSOLUTE',y),40,115)))
    if h=='fairing':
        ny=op('ABSOLUTE',y)
        val=mix(iv,nav,span(z,289,293))
        val=mix(val,orange,mul(span(x,269.03,271),span(z,248,286)))
        val=mix(val,nav,mul(span(x,269.01,271),add(span(z,226,249),span(z,305,359))))
        val=mix(val,nav,span(z,203,219))
    if h=='tray':val=mix(orange,nav,add(span(x,0,345.6),add(span(y,-325,-309),span(y,-140,-102))))
    if h=='forearm':
        d=add(mul(add(x,145.72475),.98480775),mul(add(z,-644.51305),.17364818))
        val=mix(iv,nav,span(y,-238.6,-219));val=mix(val,orange,add(span(d,96,107),span(d,111,115)))
    if h=='hand':val=mix(mix(iv,nav,add(span(z,581,618),span(z,650,678))),orange,span(z,636,642))
    if h in ('halo','iris'):
        a=add(z,-1054.7);r=op('SQRT',add(mul(y,y),mul(a,a)))
        val=mix('D34403','FF9A09',op('GREATER_THAN',op('SINE',mul(op('ARCTAN2',a,y),32)),-.8))
        if h=='iris':val=mix('101A28','FF6106',op('GREATER_THAN',r,16.5))
        setv(bs.inputs['Emission Color'],val);setv(bs.inputs['Emission Strength'],4.5 if h=='halo'else 1.65)
    if h=='FBFBFB':
        bs.inputs['Transmission Weight'].default_value=1;bs.inputs['IOR'].default_value=1.49
    setv(bs.inputs['Base Color'],val);bs.inputs['Metallic'].default_value=.52 if h in ['405365','9DAEB7','96A6B0'] else .1
    bs.inputs['Roughness'].default_value=.06 if h=='FBFBFB'else .325
    return m
data={};records=[]
for file in ('body','cover'):
    with open(p/(file+'.pkl'),'rb')as f:
        while True:
            try:k,g,v,faces=pickle.load(f)
            except EOFError:break
            flag=layer(k,g)
            if flag=='skip':continue
            tint=paint(k,g);records.append([k,g,flag,tint])
            if flag=='analysis' and mode!='analysis':continue
            if len(faces):data.setdefault((flag,tint),[]).append((v,faces))
with open(p/'finish.csv','w')as f:
    w=csv.writer(f);w.writerow(['id','group','visibility','finish']);w.writerows(records)
print('CAD',len(records),len(data),flush=True)
for (flag,h),arr in data.items():
    points=[];tris=[];offset=0
    for v,t in arr:points.append(v*.001);tris.append(t+offset);offset+=len(v)
    pts=np.concatenate(points);tri=np.concatenate(tris)
    me=bpy.data.meshes.new(h)
    me.vertices.add(len(pts));me.vertices.foreach_set('co',pts.ravel())
    me.loops.add(tri.size);me.loops.foreach_set('vertex_index',tri.ravel());me.polygons.add(len(tri));me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype=np.int32))
    me.update(calc_edges=True);obj=bpy.data.objects.new(flag+h,me);S.collection.objects.link(obj)
    me.materials.append(make(h))
def lightat(loc,power,size,color):
    la=bpy.data.lights.new('softbox','AREA');la.energy=power;la.shape='DISK';la.size=size;la.color=color
    ob=bpy.data.objects.new('softbox',la);S.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,0,.6))-ob.location).to_track_quat('-Z','Y').to_euler()
lightat((1.4,-1.3,2.8),82,1.9,(1,.93,.82));lightat((.7,2.0,1.45),72,2.0,(.88,.94,1));lightat((-1.4,-.8,1.9),130,1.45,(1,.86,.7));lightat((1.8,-.9,.55),15,1.2,(1,.96,.94))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0001));bpy.context.object.data.materials.append(make('D6C6BD'))
cam=bpy.data.cameras.new('Matched orthographic pair');cam.type='ORTHO'
S.camera=bpy.data.objects.new('camera',cam);S.collection.objects.link(S.camera)
def camera(t,v,d):
    cam.ortho_scale=d;S.camera.location=Vector(t)+Vector(v)*3;S.camera.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
camera((.022,-.018,.591),(1,-.78,.245),1.45)
for label in (['skin','frame'] if mode=='both' else [mode]):
    if label=='frame':
        for ob in S.objects:
            if ob.name.startswith('skin'):ob.hide_render=True
    if label=='detail':camera((.164,-.139,.468),(1,-.72,.53),.72)
    if label=='portrait':camera((.013,-.062,.974),(1,-.76,.24),.723)
    S.render.filepath=str((p/(prefix+'-'+label+'.png')).resolve());bpy.ops.render.render(write_still=True)


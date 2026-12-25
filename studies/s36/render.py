"""Blender 4.3 CPU render. Pass a mesh bundle and a temporary output directory."""
import bpy as b,sys,gzip,json
from mathutils import Vector
from pathlib import Path
mesh,folder=sys.argv[-2:]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=20
s.cycles.use_denoising=False
s.cycles.max_bounces=4
s.render.resolution_percentage=100
s.render.resolution_x=960
s.render.resolution_y=1320
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Studio')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.61,.72,.92,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
def material(key):
    m=b.data.materials.new(key)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    rgb=tuple((i/255)**2.2 for i in bytes.fromhex(key))+(1,)
    p.inputs['Base Color'].default_value=rgb
    p.inputs['Roughness'].default_value=.35
    if key in ('AEC6D6','9BAFBF','406578','216377'):
        p.inputs['Metallic'].default_value=.52
    if rgb[0]>.70 and rgb[1]<.32:
        p.inputs['Emission Color'].default_value=rgb
        p.inputs['Emission Strength'].default_value=.18
    return m
with gzip.open(mesh,'rt')as f:
    for k,(v,t) in json.load(f).items():
        a=b.data.meshes.new(k)
        a.from_pydata(v,[],t)
        obj=b.data.objects.new(k,a)
        s.collection.objects.link(obj)
        a.materials.append(material(k.split('_')[1]))
        # Render only. The lens is clear, the opal is shown amber and the two shell colors are a trim proposal.
        if k.endswith(('FAF6E9','F1E5D1')):
            transparent=material('DFEDFF')
            nodes=transparent.node_tree.nodes
            trans=nodes.new('ShaderNodeBsdfTransparent')
            mix=nodes.new('ShaderNodeMixShader')
            mix.inputs[0].default_value=.965
            links=transparent.node_tree.links
            links.new(nodes['Principled BSDF'].outputs[0],mix.inputs[1])
            links.new(trans.outputs[0],mix.inputs[2])
            links.new(mix.outputs[0],nodes['Material Output'].inputs[0])
            def band(key):
                c=material(key)
                n=c.node_tree.nodes
                links=c.node_tree.links
                p=n['Principled BSDF']
                p.inputs['Emission Strength'].default_value=0.
                geo=n.new('ShaderNodeNewGeometry')
                separate=n.new('ShaderNodeSeparateXYZ')
                links.new(geo.outputs['Position'],separate.inputs[0])
                gate=n.new('ShaderNodeMath')
                gate.operation='GREATER_THAN'
                links.new(separate.outputs['Z'],gate.inputs[0])
                gate.inputs[1].default_value=1.069
                rgb=n.new('ShaderNodeMixRGB')
                rgb.inputs[1].default_value=(.88,.79,.65,1)
                rgb.inputs[2].default_value=p.inputs['Base Color'].default_value
                links.new(gate.outputs[0],rgb.inputs[0])
                links.new(rgb.outputs[0],p.inputs[0])
                return c
            for m in [transparent,material('FF8422'),band('173661'),band('FA6724')]:
                a.materials.append(m)
            import math
            for poly in a.polygons:
                x,y,z=poly.center
                r=math.hypot(y,z-1.0545)
                if k.endswith('FAF6E9')and .183<x<.194 and r<.057:
                    poly.material_index=1
                if k.endswith('F1E5D1'):
                    if .175<x<.179 and r<.041:
                        poly.material_index=2
                    if 1.012<z<1.134 and math.hypot(x,y)>.073 and x<.144:
                        phi=math.degrees(math.atan2(y,x))
                        poly.material_index=4 if -73<phi<-51 or 51<phi<73 else 3
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
b.context.object.data.materials.append(material('A6BACD'))
def look(obj,aim=(0,0,.61)):
    obj.rotation_euler=(Vector(aim)-obj.location).to_track_quat('-Z','Y').to_euler()
for pos,energy,size,color in [((1.3,-1.1,2.8),62,1.45,(1,.92,.79)),((-1,.9,2.1),78,1.3,(.81,.91,1)),((1.2,1.5,1.5),29,1.1,(.85,.95,1)),((-.45,-1,.7),10,.8,(.7,.85,1))]:
    b.ops.object.light_add(type='AREA',location=pos)
    a=b.context.object
    a.data.energy=energy
    a.data.size=size
    a.data.color=color
    look(a)
b.ops.object.camera_add(location=(2.6,-2.24,1.44))
cam=b.context.object
s.camera=cam
look(cam,(.018,-.028,.595))
cam.data.type='ORTHO'
cam.data.ortho_scale=1.51
for k in ('shell','core'):
    for obj in s.objects:
        if obj.name.startswith('cover_'):obj.hide_render=k=='core'
    s.render.filepath=str((Path(folder)/(k+'.png')).resolve())
    b.ops.render.render(write_still=True)

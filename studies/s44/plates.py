# SPDX-License-Identifier: MIT
"""CAD plate projections from the same mesh cache as the studio pair."""
from pathlib import Path
import sys,csv,pickle,zipfile,numpy as np,tempfile,os
cache=Path(sys.argv[1]);src=zipfile.ZipFile(sys.argv[2])
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import subprocess,ctypes,math

with tempfile.TemporaryDirectory()as t:
    source=Path(t)/'raster.cpp';source.write_bytes(src.read('raster.cpp'))
    so=str(Path(t)/'render.so')
    subprocess.check_call(['g++','-std=c++17','-O3','-fPIC','-shared',str(source),'-o',so])
    lib=ctypes.CDLL(so)
I,P=ctypes.c_int,ctypes.c_void_p
lib.fill_mesh.argtypes=[I,I,I,P,I,P,P]
lib.fill_mesh.restype=None

def tone(k):return colors[k]
def draw(items,v,c,scale,w,h,color=tone):
    scale*=2;w*=2;h*=2
    e=np.asarray(v,float);e/=np.linalg.norm(e)
    a=np.cross((0,0,1),e);a/=np.linalg.norm(a)
    mat=np.array([a,np.cross(a,e),e],dtype='f').T*scale
    b=np.full((h,w),-1e6,dtype='f');px=np.zeros((h,w,3),dtype='uint8')
    for k,q in items.items():
        if k.endswith('H9_GL_guard_PC'):continue
        verts,idx=q
        if not len(idx):continue
        pos=(verts-np.asarray(c))@mat+[w/2,h/2,0]
        triangles=np.ascontiguousarray(pos[idx],dtype='f')
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    bg=(241,245,245)
    mask=b>-9e5
    px[~mask]=bg
    for delta,axis in [(2,0),(-2,0),(2,1),(-2,1)]:
        other=np.roll(b,delta,axis)
        bound=(other-b>18*scale)&mask
        px[bound]=(px[bound]*.86).astype('uint8')
    return Image.fromarray(px).resize((w//2,h//2),Image.Resampling.LANCZOS)
def text(d,x,y,label,size=26,bold=False,fill='#123149',anchor='la'):
    d.text((x,y),label,font=ImageFont.truetype('DejaVuSans'+('-Bold'if bold else '')+'.ttf',size),fill=fill,anchor=anchor)

data={};colors={};layers={}
for item in csv.DictReader((cache/'finish.csv').open()):
    k=item['id']
    layers[k]=item['visibility']
    try:colors[k]=int(item['finish'],16)
    except ValueError:colors[k]=0xEDE1CB
bay={};D=Path('results')
for n in ['body','cover']:
    with (cache/(n+'.pkl')).open('rb')as f:
        while True:
            try:k,g,v,i=pickle.load(f)
            except EOFError:break
            if k not in layers:continue
            data[k]=v,i
            if g=='guide':colors[k]=0x337B92
            if g=='cover':colors[k]=0xEBE2D1
            if g=='keeper':colors[k]=0xf38b37
            if g=='protected volume':colors[k]=0x863E27
            if g=='cassette':colors[k]=0x30908E if k!='B60_volume'else 0xC7922C
            if n=='cover' and g!='finish':bay[k]=g
assert len(data)==1975
for j in range(4):
    d={};dx=130 if j==3 else 0
    for k,g in bay.items():
        if g not in (['guide'],['guide','cassette'],['guide','cassette','protected volume','keeper'],['guide','cassette','protected volume','keeper','cover'])[j]:continue
        if j==1 and (k in ['cheek_-1','top']or 'pad_'in k):continue
        v,i=data[k]
        d[k]=(v+[dx if g=='cover'else 0,0,0],i)
    draw(d,[1,-1,.65],[60+dx*.68,0,316],1.88 if j!=3 else 1.64,948,772).save(D/('bay%d.png'%j))
lower={k:(v,i)for k,(v,i)in data.items() if v[:,2].min()<170 and v[:,2].max()<380}
for k in lower:
    if layers[k]=='analysis':colors[k]=0xe66525
draw(lower,[1,-.78,.28],[10,0,145],1.2,1100,680).save(D/'envelopes.png')


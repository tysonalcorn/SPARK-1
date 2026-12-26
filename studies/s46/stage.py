# SPDX-License-Identifier: MIT
"""Freeze matched IDs, retire the early rotor and four early J24 leaves. The first assembly is archived as parts/carried.zip."""
from pre import *
pins={
 'drivers.brep':'0bb52bbda77b5dd837e606d126a5f6c66409a80aee547ca852b4b5ed9cbd784e',
 'drivers.csv':'2ed8bc4f114f08169abc77e7e22f21bb513a0d695699d9b916c544a928d6f90e',
 'vehicle.brep':'3eb136045f3d4b337837d3309f56af7f7e233905463ed66e7a0ecc3bdc7ac944',
 'vehicle.csv':'7f0441f230c1c3a5278d111713941fdd6b3a0986932780be56cf6421f9e06c9b',
 'panel.brep':'7a24ac1481e3fe6dbdf0b82e24fbc4810727f355bab0d601b3dc083aed7c6b2e',
 'panel.csv':'551a4183714882e2079822d91877c71e7b658c66049d76ab922a430963e21060',
 'joint.zip':'04184dc9c54ccff3357e81e1288eb95106be9449d3edb7e30a4e44885482bbed'}
for f,h in pins.items():assert hashlib.sha256((src/f).read_bytes()).hexdigest()==h,f
D=source('vehicle')
assert len(D)==2010
save(Path('parts/drivers.zip'),source('drivers'))
save(Path('parts/carried.zip'),D)
M=source('panel')
assert len(M)==28
L=load((src/'joint.zip').read_bytes())
M['rotor']=L['rotor']
save(Path('parts/insert.zip'),M)
p={k:s for k,s in D.items() if bbox(s)[2]<=224}
save(Path('../../work/bottom.zip'),p)
print(len(p),len(M),flush=True)
for i in range(4):del D['J24_door'+str(i)]
D.update(M)
save(Path('parts/platform.zip'),D)
assert len(D)==2034
bad=verify(D,M,'upper-change')
print('check',bad[:8])

# SPDX-License-Identifier: MIT
from common import *
src=Path('../../work/inputs')
def source(k):
 return dict(zip([r['id']for r in read((src/(k+'.csv')).read_bytes())],cq.Shape.importBrep(str(src/(k+'.brep'))).Solids(),strict=True))
if __name__=='__main__':
 A=source('vehicle')
 D={norm(k):v for k,v in load((src/'joint.zip').read_bytes()).items()}
 print(len(A),len(D))
 change=[k for k in D if k in A and (math.dist(bbox(A[k]),bbox(D[k]))>.0001 or abs(A[k].Volume()-D[k].Volume())>.0001)]
 print('delta',change[:20],len(change))
 for k in ['W9_R_nose_door','W9_R_tail_door','W9_R_nose_crown','W9_R_tail_crown','W9_R_mid_door']:
  s=A[k]
  print(k)
  f=max((t for t in s.Faces() if bbox(t)[4]-bbox(t)[1]<.0001),key=lambda t:t.Area())
  for e in f.outerWire().Edges():
   print(e.geomType(),[(round(v.X,1),round(v.Z,1))for v in e.Vertices()],round(e.Length(),2))

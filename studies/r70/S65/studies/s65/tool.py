# SPDX-License-Identifier: MIT
"""SPARK-1 S65. Synthetic articulated contact study. Geometry in millimetres."""
from core import *
from math import cos,sin,radians
from functools import lru_cache
C=84.;L=100.
park=(-113,12,-74)
old=('G23_bridge','G44_body','G44_cheek','G44_adapter','G46_hi','G46_lo')
P='G28_P_output'
def X(x,r,l):return cyl(x,0,0,r,l,(1,0,0))
def Z(z,r,l):return cyl(0,0,z,r,l)
def y(x,y,z,r,l):return cyl(x,y,z,r,l,(0,1,0))
def ring(s,r,h,r0,fx):return fx(s,r,h).cut(fx(s-.1,r0,h+.2))
def flip(q,t):return q if t==1 else q.mirror('XY')
def category(k):
 if k.startswith(('W_','D_','Y_pin','Y_head','Y_lock','Y_spacer')):return 'fixed'
 if k.startswith(('A_','Y_brg','R_pin','R_lock','R_spacer')):return 'yaw'
 if k.startswith(('J_','liner_')):return 'jaw'
 return 'roll'
def mkcar():
 # yaw center at X=0. W is existing wrist plate. +Y points towards the torso.
 blank=y(0,-49.5,0,21.5,5.6).fuse(box(0,-49.5,-17.5,49,-43.9,17.5)).clean()
 for i in range(12):
  angle=radians(1+30*i)
  blank=blank.cut(y(17.75*cos(angle),-50,17.75*sin(angle),1.45,7))
 blank=blank.cut(y(0,-50,0,5.4,7))
 parts={'W_plate':blank.translate((-C,0,0))}
 for k in ['W_plate','D_yoke']:
  q=parts.get(k,box(32-C,-43.9,-16,54-C,12,16))
  for t in (1,-1):
   q=q.cut(y(39-C,-51,t*9,2.25 if k=='W_plate'else 2,18))
  parts[k]=q
 q=parts['D_yoke']
 for t in (1,-1):
  ear=box(-34,-13,13.5,0,13,20).fuse(Z(13.5,13,6.5)).cut(Z(13,5.05,8))
  q=q.fuse(flip(ear,t))
  parts['D_M4_'+str(t)]=y(39-C,-49.5,9*t,2,16).fuse(y(39-C,-53.5,9*t,3.5,4)).cut(y(39-C,-53.6,9*t,1.5,2.1))
  parts['Y_spacer'+str(t)]=flip(ring(13,6.7,.5,5.1,Z),t)
 parts['D_yoke']=q.clean()
 parts['Y_pin']=Z(-25,5,45).fuse(Z(20,8,4)).cut(Z(21,3,4))
 parts['Y_lock']=ring(-25,8,5,5,Z)
 # two 10 x 19 x 5 bearings on each axis. Inner spacers are separate.
 q=ring(-13,14,26,7.4,Z).cut(Z(-13.1,9.5,5.1),Z(8,9.5,5.1))
 for i,z in enumerate((-13,8)):parts['Y_brg'+str(i)]=ring(z,9.5,5,5,Z)
 parts['Y_spacer_mid']=ring(-8,6.7,16,5.1,Z)
 parts['A_stub']=q.fuse(X(10,7,7),X(17,5,31)).clean()
 parts['R_lock']=ring(43,7,5,5,X)
 for i,x in enumerate((17,38)):parts['R_brg'+str(i)]=ring(x,9.5,5,5,X)
 parts['R_spacer']=ring(22,6.7,16,5.1,X)
 q=ring(17,12,26,7.4,X).cut(X(16.9,9.5,5.1),X(38,9.5,5.1))
 # cup over terminal nut with frontal tool port
 q=q.fuse(ring(42,12,8,9.6,X)).clean()
 base=box(50,-17,-38,55,17,38).cut(X(49,8.5,7))
 for t in (-1,1):
  parts['T_padpin'+str(t)]=X(50,1.5,15).translate((0,0,t*35)).fuse(X(47,2.7,3).translate((0,0,t*35))).cut(X(46.8,1.2,1.7).translate((0,0,t*35)))
  base=base.cut(X(49,1.7,8).translate((0,0,t*35)))
 parts['T_cup']=q.fuse(base).clean()
 return parts
def make(base,bar=False):
 p=dict(base)
 # detachable open-spring comparison insert and pad comparison insert on two screws
 if bar:
  q=box(55,-17,-38,69,17,38)
  q=q.fuse(box(69,-6,-20,96,6,20),box(96,-18,-28,99,18,28)).clean()
  for t in [-1,1]:q=q.cut(X(54,1.5,12).translate((0,0,t*35)))
  p['B_pusher']=q
  p['B_face']=box(99,-18,-28,100,18,28)
  return p
 for t in [-1,1]:
  q=box(55,-17,33,72,17,38).fuse(box(55,-17,0,58.5,17,33),box(58.5,-5.3,0,74,5.3,10)).clean()
  # M3 seat and solid pilot proxy
  q=q.cut(X(54,1.5,12).translate((0,0,35)),Z(-1,1.1,12).translate((70,0,0)))
  for u in [-1,1]:q=q.cut(cyl(64,11*u,32,2,7))
  p['F_end'+str(t)]=flip(q,t)
  # sliding shoe, 13 mm finished internal radius, 5 mm throat at rest
  a=box(59,-16,10,74,16,20).fuse(box(74,-10,10,88,10,20),box(85,-10,5,115,10,20)).clean()
  a=a.cut(y(L,-11,0,14.5,22))
  for u in [-1,1]:a=a.cut(cyl(64,11*u,9,2.1,12))
  a=a.cut(Z(0,1,14).translate((70,0,8)))
  p['J_slide'+str(t)]=flip(a,t)
  p['liner_'+str(t)]=flip(y(L,-10,0,14.5,20).cut(y(L,-11,0,13,22)).intersect(box(84,-11,5,116,11,21)),t)
  p['F_post'+str(t)]=cyl(64,11*t,-42,2,80).fuse(cyl(64,11*t,38,3.5,4)).cut(cyl(64,11*t,40,1.5,3))
  p['F_nut'+str(t)]=ring(-42,3.7,4,2,Z).translate((64,11*t,0))
  p['F_springGauge'+str(t)]=ring(-10,4.7,20,2.3,Z).translate((64,11*t,0))
 p['F_frame']=p.pop('F_end1').fuse(p.pop('F_end-1')).clean()
 return p
def posed(p,yaw=0,roll=0,gap=0):
 out={}
 for k,v in p.items():
  q=v;grp0=category(k)
  if grp0=='jaw':q=q.translate((0,0,(-gap if k.endswith('-1')else gap)))
  if grp0 in ['jaw','roll']:q=q.rotate((0,0,0),(1,0,0),roll)
  if grp0!='fixed':q=q.rotate((0,0,0),(0,0,1),yaw)
  out[k]=q.translate((C,0,0))
 return out
def inspect(q):
 B={k:b(s)for k,s in q.items()};hits=[];checks=0
 for k,n in itertools.combinations(q,2):
  if not near(B[k],B[n]):continue
  checks+=1;a=common(q[k],q[n])
  if a>.001:hits.append((k,n,round(a,5)))
 return checks,hits
def setgap(Q,g):
 r=Q.copy()
 for k in Q:
  if 'spring' in k:r[k]=ring(-10-g,4.7,20+2*g,2.3,Z).translate((64,11*(-1 if k.endswith('-1') else 1),0))
 return r

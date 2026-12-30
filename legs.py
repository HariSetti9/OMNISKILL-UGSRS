from pathlib import Path
import numpy as np, mujoco as mj
from math import *
root=Path(__file__).resolve().parent/'data'
def elu(x):return np.where(x>=0,x,np.expm1(np.minimum(x,0)))
def sig(x):return 1/(1+np.exp(-np.clip(x,-40,40)))
alpha=.4
class Legs:
 def __init__(self,k,m,d):
  self.d=d;self.h=k=='h1'
  self.order=slice(None) if self.h else [3,4,5,0,1,2,9,10,11,6,7,8]
  with np.load(root/k/'weights.npz') as z:self.w=[z[f'arr_{j}'] for j in range(len(z.files))]
  self.hidden=self.cell=np.zeros(64,np.float32)
  if self.h:
   self.kp=np.array([150,150,150,200,40]*2);self.kd=np.array([2,2,2,4,2]*2)
   self.zero=np.array([0.,0,-.1,.3,-.2]*2);self.scale=.25
  else:
   self.kp=20;self.kd=.5;self.zero=np.array([0.,.8,-1.5]*4);self.scale=np.array([.125,.25,.25]*4)
   d.qpos[2]=.315;d.qpos[7:]=self.zero
   m.dof_damping[6:]=.01;m.dof_frictionloss[6:]=.0
  self.act=np.zeros(m.nu);self.target=self.zero.copy();self.filtered=self.target.copy();self.u=np.zeros(3)
 def tick(self,i,cmd):
  d=self.d
  if alpha<1 and self.h:
   self.u+=.022*(np.asarray(cmd)-self.u);cmd=self.u
  if i%10==0 and i>0:
   w,x,y,z=d.qpos[3:7]
   g=[2*(w*y-z*x),-2*(z*y+w*x),1-2*(w*w+z*z)]
   obs=np.concatenate((d.qvel[3:6]*.25,g,np.array(cmd)*([2,2,.25] if self.h else [1,1,1]),d.qpos[7:][self.order]-self.zero,d.qvel[6:][self.order]*.05,self.act)).astype('f')
   if self.h:
    X,B,Y,C,U,V,J,K=self.w
    a=(i%400)*tau/400
    gates=U@np.append(obs,np.array([sin(a),cos(a)],'f'))+V@self.hidden+J+K
    I,F,G,O=gates.reshape(4,64)
    self.cell=sig(F)*self.cell+sig(I)*np.tanh(G)
    self.hidden=sig(O)*np.tanh(self.cell)
    self.act=Y@elu(X@self.hidden+B)+C
   else:
    for j in range(0,8,2):
     obs=self.w[j]@obs+self.w[j+1]
     if j<6:obs=elu(obs)
    self.act=obs
   self.target=self.zero+self.scale*self.act[self.order]
  self.filtered+=(alpha if self.h else 1.)*(self.target-self.filtered)
  d.ctrl[:]=self.kp*(self.filtered-d.qpos[7:])-self.kd*d.qvel[6:]

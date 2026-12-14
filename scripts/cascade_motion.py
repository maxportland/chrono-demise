"""Run with Cascadeur's script server on a freshly imported SK_SaddleRex.fbx."""
from math import sin, cos, pi, sqrt, acos, atan2, hypot
from pycsc.general import fbx
import json,os
base=os.path.expanduser('~/projects/chrono-demise')
mode=ARGS.get("clip","Walk")
N=32 if mode=="Walk" else 96
rig=json.load(open(base+'/Source/joints.json'))
bind={k:np.array(v[1],float) for k,v in rig.items()}
objs={str(o.name):o for o in ps.get_scene_objects() if str(o.name) in rig}
assert len(objs)==len(rig)
C=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
S=.55
ori={k:o.Transform.global_rotation.get(0).to_rotation_matrix().astype(float) for k,o in objs.items()}
loc0=objs['pelvis'].Transform.local_position.get(0).copy()
assert np.linalg.norm(objs['foot_L'].Transform.global_position.get(0)-C@bind['foot_L']*S)<.01
def rx(u):
 return np.array([[1.,0,0],[0,cos(u),-sin(u)],[0,sin(u),cos(u)]])
def ry(u):
 return np.array([[cos(u),0,sin(u)],[0,1.,0],[-sin(u),0,cos(u)]])
def rz(u):
 return np.array([[cos(u),-sin(u),0],[sin(u),cos(u),0],[0,0,1.]])
def ease(x):
 u=min(1,max(0,x));return u*u*(3-2*u)
def yz(v):return atan2(v[1],-v[2])
def length(v):return float(np.linalg.norm(v))
def pose(t):
 w=2*pi*t
 D={'root':np.eye(3)}
 if mode=='Walk':
  side=sin(w-.26)
  bounce=-cos(2*w-.98)
  shift=np.array([16*side,2.6*sin(2*w-.15),-14+6.5*bounce])
  D['pelvis']=rz(-.076*cos(w-.4))@ry(-.048*side)@rx(.017*sin(2*w))
  D['chest']=rz(-.033*sin(w-.28))@ry(-.043*sin(w-.7))@rx(.024*sin(2*w-.95))
  D['neck']=rz(-.034*sin(w-1.4))@rx(.023*sin(2*w-1.75))
  D['head']=rz(.013*sin(w+.26))@ry(.018*sin(w-.8))@rx(.027*sin(2*w-2.6))
  for i in range(5):
   D['tail%02d'%(i+1)]=rz((.10+.043*i)*sin(w-.48*i+.24))@rx((.027+.012*i)*sin(2*w-.72*i-.9))
 else:
  shift=np.array([3.5*sin(w),1.5*cos(w),-6+2.3*sin(w-.3)])
  D['pelvis']=ry(.009*sin(w))
  D['chest']=ry(.014*sin(w-.65))@rx(-.018*sin(w))
  D['neck']=rz(.021*sin(w-.7))@rx(-.018*sin(w-1))
  D['head']=rz(.048*sin(w-.94))@ry(.03*sin(w+.3))@rx(.043*cos(w-.94))
  for i in range(5):
   D['tail%02d'%(i+1)]=rz((.044+.026*i)*sin(w-.49*i))@rx(.022*cos(2*w-.68*i))
 targets={}
 for side,phase,sgn in [('_L',0,1),('_R',.5,-1)]:
  u=(t+phase)%1
  thigh,shin,hock,foot=['%s%s'%(b,side) for b in ('thigh','shin','hock','foot')]
  h,k,r,q=[bind[b] for b in (thigh,shin,hock,foot)]
  H=bind['pelvis']+shift+D['pelvis']@(h-bind['pelvis'])
  A=length(k-h);B=length(r-k);L=length(q-r)
  if mode=='Walk':
   stance=.60; stride=268.
   p=max(0,(u-stance)/(1-stance))
   # A flat pad moves backward at a constant ground speed. Unload on the toes before lift.
   lift=sin(pi*p)**2
   y=-12+stride*(u-stance*.5-ease(p))
   rock=.235*(ease((u-.485)/.145)-ease((u-.63)/.24))-.135*sin(pi*ease((u-.82)/.18))
   z=q[2]+(0 if sgn>0 else -.0)+48*lift+59*max(0,sin(rock))+29*max(0,-sin(rock))
   target=np.array([q[0]+sgn*7*lift,y,z])
   phi=.40+.225*cos(2*pi*(u-.05))+.36*sin(2*pi*p)*lift
   D[foot]=rx(rock)
   arm=.12*cos(2*pi*u-.4)
  else:
   target=q.copy();phi=-yz(q-r)+.025*sin(w)
   D[foot]=np.eye(3);arm=.041*sin(w+phase*1.7)
  D['arm'+side]=D['chest']@rx(arm)
  D['claw'+side]=D['chest']@rx(arm*1.1+.058*sin(w+phase*2*pi-1.1))
  # Solve in the leg's vertical plane. Constrain the toe first, then bend the knee forward.
  m=target-H
  roll=atan2(-m[0],-m[2])
  V=ry(roll)
  m=V.T@m
  F=np.array([0,-L*sin(phi),-L*cos(phi)])
  M=m-F
  d=length(M)
  assert abs(A-B)<d<A+B, (side,t,d,A+B)
  ang=yz(M)-acos((d*d+A*A-B*B)/(2*A*d))
  K=np.array([0,A*sin(ang),-A*cos(ang)])
  D[thigh]=V@rx(ang-yz(k-h))
  D[shin]=V@rx(yz(M-K)-yz(r-k))
  D[hock]=V@rx(-phi-yz(q-r))
  targets[foot]=C@target*S
 return shift,D,targets
poses=[pose(i/N) for i in range(N+1)]
layers=set(scene.layers_viewer().layer_id_by_obj_id(o.handle) for o in objs.values())
def key(p):
 me=p.me.handle;le=me.layers_editor()
 for l in layers:le.set_section(csc.layers.layer.Section(),N,l)
 me.fit_animation_size_by_layers()
 for frame,(shift,D,targets) in enumerate(poses):
  for l in layers:le.set_fixed_interpolation_or_key_if_need(l,frame,True)
  for name,o in objs.items():
   if name=='root':continue
   par=rig[name][0]
   R=ori[par].T@C@D[par].T@D[name]@C.T@ori[name]
   o.Transform.local_rotation.set(csc.math.Rotation.from_rotation_matrix(R.astype(np.float32)),frames=frame)
  objs['pelvis'].Transform.local_position.set((loc0+ori['root'].T@C@shift*S).astype(np.float32),frames=frame)
  p.su.run_update(None,frame)
ps.edit('Saddle Rex | '+mode+' cycle',key)
b=view.animation_boundary();b.last_frame=N;b.last_visible_frame=N
scene.set_current_frame(0)
errors=[length(objs[name].Transform.global_position.get(i)-tar) for i,data in enumerate(poses) for name,tar in data[2].items()]
result=[ps.get_animation_size(),len(layers),max(errors),[objs['foot_L'].Transform.global_position.get(i).tolist() for i in range(0,N+1,4)]]

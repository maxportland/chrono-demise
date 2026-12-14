"""Author the Run and LandRun takes on a freshly imported Saddle Rex rig in Cascadeur."""
from math import sin, cos, pi, sqrt, acos, atan2, hypot
from pycsc.general import fbx
import json,os
base=os.path.expanduser('~/projects/chrono-demise')
mode=ARGS.get("clip","Run")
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
def curve(f,*points):
 # Cubic Hermite interpolation with horizontal tangents at extremes.
 if f<=points[0][0]:return points[0][1]
 if f>=points[-1][0]:return points[-1][1]
 def slope(i):
  if i in (0,len(points)-1):return 0.
  t,y=points[i];tl,yl=points[i-1];tr,yr=points[i+1]
  a=(y-yl)/(t-tl);b=(yr-y)/(tr-t)
  return 2*a*b/(a+b) if a*b>0 else 0.
 i=next(i for i in range(len(points)-1) if f<=points[i+1][0])
 x,a=points[i];y,b=points[i+1]
 u=(f-x)/(y-x)
 return a+(b-a)*ease(u)+(y-x)*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
def solve(D,shift,side,target,phi):
 thigh,shin,hock,foot=[x+side for x in ['thigh','shin','hock','foot']]
 h,k,r,q=[bind[x] for x in [thigh,shin,hock,foot]]
 H=bind['pelvis']+shift+D['pelvis']@(h-bind['pelvis'])
 A,B,L=length(k-h),length(r-k),length(q-r)
 m=target-H; V=ry(atan2(-m[0],-m[2]));m=V.T@m
 M=m-np.array([0,-L*sin(phi),-L*cos(phi)])
 d=length(M)
 assert abs(A-B)<d<A+B,(take,side,d,A+B,target.tolist())
 ang=yz(M)-acos((d*d+A*A-B*B)/(2*A*d))
 K=np.array([0,A*sin(ang),-A*cos(ang)])
 D[thigh]=V@rx(ang-yz(k-h))
 D[shin]=V@rx(yz(M-K)-yz(r-k))
 D[hock]=V@rx(-phi-yz(q-r))
 return C@target*S
def mixrot(a,b,x):
 u,_,v=np.linalg.svd(a*(1-x)+b*x)
 return u@v

# 2.8 m per stride in 20 frames. Offset contact so mid-stance on each leg
# coincides with the walk when both players are in Unreal's sync group.
N=20 if mode=='Run' else 14
take=mode
def pose(t):
 f=round(t*N)
 land=mode=='LandRun'
 cycle=f/20 if land else t-.1
 w=2*pi*cycle
 load=cos(2*w-2.02)
 lateral=cos(w-1.10)
 shift=np.array([11*lateral, -4+4*sin(2*w-.25),-19.-19*load])
 D={'root':np.eye(3)}
 D['pelvis']=rz(-.129*cos(w-.10))@ry(-.06*lateral)@rx(.065+.029*sin(2*w-.12))
 D['chest']=rz(.069*cos(w-.40))@ry(-.062*cos(w-1.53))@rx(.149+.041*sin(2*w-.57))
 D['neck']=rz(.048*cos(w-.94))@ry(-.03*sin(w-.3))@rx(.190+.049*sin(2*w-1.26))
 D['head']=rz(-.028*sin(w-.6))@ry(.031*cos(w))@rx(.01+.037*sin(2*w-2.10))
 for i in range(5):
  D['tail%02d'%(i+1)]=rz(-(.129+.033*i)*cos(w-.46*i-.29))@rx(.102+.058*sin(2*w-i*.74-.76))
 if land:
  # Recoil into the lead leg, and damp the pitch wave down the tail.
  a=ease(f/7)
  shift=shift*a+(1-a)*np.array([0.,0.,curve(f,(0,0),(3,-61),(7,-20))])
  for bone in D:
   if bone=='root':continue
   pitch=curve(f,(0,.075),(3,.176),(7,.105))
   if bone=='head':pitch=curve(f,(0,-.045),(4,.089),(7,.025))
   if bone.startswith('tail'):pitch=curve(f,(0,.085),(4,-.11),(7,.03))
   D[bone]=mixrot(rx(pitch),D[bone],a)
 targets={}
 for side,ph,s in [('_L',0.,1),('_R',.5,-1)]:
  u=(cycle+ph)%1.0
  stance=.39
  p=max(0,(u-stance)/(1-stance))
  stride=280/.55
  lift=sin(pi*p)**2
  foot='foot'+side
  q=bind[foot]
  # Loaded toes roll into push-off, then the shin folds under the body.
  y=-10+stride*(u-stance*.5-ease(p))
  roll=.69*(ease((u-.26)/.235)-ease((u-.51)/.31))-.20*sin(pi*ease((u-.77)/.23))
  z=27+87*lift+60*max(0,sin(roll))+28*max(0,-sin(roll))
  target=np.array([q[0]+s*(11*lift-4),y,z])
  phi=.38+.27*cos(2*pi*(u-.02))+.29*lift
  if land:
   a=ease(f/7)
   v=np.array([q[0],-53. if s==1 else 36.,27.])
   if s==1:
    target[1]+=(-53+10+stride*stance/2)*(1-a)
    target[0]=q[0]-4*a
    phi=(.46+.235*sin(pi*f/7))*(1-a)+phi*a
   else:
    b=ease(f/5)
    target=v*(1-b)+target*b
    roll*=b
    phi=.28*(1-b)+phi*b
  D[foot]=rx(roll)
  swing=.30*cos(2*pi*u-.31)
  D['arm'+side]=D['chest']@ry(-s*.105)@rx(swing+.04)
  D['claw'+side]=D['chest']@rx(.35*cos(2*pi*u-.87)-.13)
  if land:
   for prefix in ('arm','claw'):
    D[prefix+side]=mixrot(rx(-.11 if prefix=='arm' else -.20),D[prefix+side],ease(f/6))
  targets[foot]=solve(D,shift,side,target,phi)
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
ps.edit('Saddle Rex | '+mode+' take',key)
b=view.animation_boundary();b.last_frame=N;b.last_visible_frame=N
scene.set_current_frame(0)
errors=[length(objs[name].Transform.global_position.get(i)-tar) for i,data in enumerate(poses) for name,tar in data[2].items()]
result=[view.name(),mode,ps.get_animation_size(),max(errors)]

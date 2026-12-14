"""Key the three jump takes in fresh Cascadeur scenes on the Saddle Rex rig."""
from math import sin, cos, pi, sqrt, acos, atan2, hypot
from pycsc.general import fbx
import json,os
base=os.path.expanduser('~/projects/chrono-demise')
mode=ARGS.get("clip","Jump")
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
take=mode
mode='Walk'
walk=pose
N={'Jump':30,'Land':14,'LandStride':14}[take]
mode=take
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
def jump_pose(t):
 global mode
 f=round(N*t)
 air=take=='Jump';stride=take=='LandStride'
 T=f if air else f+30
 def channel(*p):return curve(T,*p)
 # The root is stationary. CharacterMovement supplies the ballistic trajectory.
 pitch=channel((0,.052),(3,-.075),(8,-.176),(16,-.058),(24,.106),(30,.075),(34,.148),(40,-.031),(44,.0))
 twist=channel((0,0),(6,-.024),(16,.064),(28,-.03),(33,-.019),(44,0))
 down=channel((0,-27),(3,7),(7,11),(16,-3),(22,-8),(29,1),(30,0),(33,-55),(34,-57),(37,-26),(40,-1),(44,-6))
 shift=np.array([4*sin(pi*T/30) if air else -4*sin(pi*f/14),channel((0,5),(5,-5),(18,5),(30,0),(34,10),(43,0)),down])
 D={'root':np.eye(3)}
 D['pelvis']=rz(twist)@ry(.48*twist)@rx(.68*pitch)
 D['chest']=rz(-twist*.43)@rx(pitch)
 D['neck']=rz(-twist*.86)@rx(channel((0,.024),(5,-.182),(11,-.108),(19,.081),(26,.16),(30,.053),(35,.19),(41,-.038),(44,.0)))
 D['head']=rz(-twist*.65)@ry(twist*.6)@rx(channel((0,.045),(6,-.112),(13,-.024),(20,.066),(25,.115),(30,-.045),(35,.12),(41,-.05),(44,.0)))
 for i in range(5):
  # Lag travels down the five tail joints. Reverse the whip after contact.
  lag=T-.82*i
  tail=curve(lag,(0,.01),(5,-.16),(14,.028),(23,.224),(30,.038),(34,-.115),(39,.035),(44,0))
  D['tail%02d'%(i+1)]=rz(-twist*(1+.45*i))@rx(tail*(.78+.21*i))
 targets={}
 if stride:
  mode='Walk'
  ws,wd,wt=walk((f*155/138.1875)/32.)
  mode=take
  r=ease(f/11)
  shift=shift*(1-r)+ws*r
  for name in D:
   if name=='root':continue
   ax=(1-r)*D[name]+r*wd[name]
   a,_,b=np.linalg.svd(ax);D[name]=a@b
 for side,sgn in [('_L',1),('_R',-1)]:
  lead=sgn==1
  foot='foot'+side; q=bind[foot];h=bind['hock'+side]
  rest=-yz(q-h)
  arm=channel((0,.1),(5,.24),(13,-.28),(19,-.24),(27,-.44),(32,.075),(35,.21),(41,-.072),(44,0))
  D['arm'+side]=D['chest']@ry(-sgn*abs(arm)*.28)@rx(arm)
  D['claw'+side]=D['chest']@rx(1.45*arm+.12*sin(T*pi/10))
  if air:
   # Stagger the feet to keep the silhouette readable through the apex.
   if lead:
    y=channel((0,-32),(4,-5),(9,-21),(15,-70),(21,-101),(26,-83),(30,-53))
    dz=channel((0,0),(3,9),(6,39),(14,105),(18,101),(24,44),(28,5),(30,0))
    rock=channel((0,0),(5,.46),(14,.33),(22,-.17),(26,-.12),(30,0))
    phi=channel((0,.55),(4,.18),(12,.66),(17,.87),(25,.65),(30,.46))
   else:
    y=channel((0,46),(5,76),(11,112),(16,88),(23,19),(28,25),(30,36))
    dz=channel((0,0),(4,12),(9,65),(16,88),(22,57),(27,17),(30,0))
    rock=channel((0,0),(5,.5),(11,.87),(17,.64),(25,.24),(30,0))
    phi=channel((0,.32),(4,-.065),(12,.22),(18,.51),(24,.39),(30,.28))
   target=np.array([q[0]+sgn*14*sin(pi*t)**2,y,q[2]+dz])
   D[foot]=rx(rock)
  else:
   start=-53 if lead else 36
   target=q.copy()
   target[1]=start+(q[1]-start)*ease((f-6)/8)
   phi=curve(f,(0,.46 if lead else .28),(3,.74 if lead else .55),(9,rest-.025),(14,rest))
   D[foot]=np.eye(3)
   if stride:
    # Slide the contact pad backward by the exact distance the capsule advances.
    u=f*155/138.1875/32+(0 if lead else .5)
    target=C.T@wt[foot]/S
    target[1]+=((start+92.4) if lead else (start-41.6))*(1-ease(f/8))
    phi=(1-r)*phi+r*(.40+.225*cos(2*pi*(u-.05))+.36*sin(2*pi*max(0,(u-.6)/.4))*sin(pi*max(0,(u-.6)/.4))**2)
    D[foot]=wd[foot]
    for name in ('arm'+side,'claw'+side):
     a,_,b=np.linalg.svd((1-r)*D[name]+r*wd[name]);D[name]=a@b
  targets[foot]=solve(D,shift,side,target,phi)
 return shift,D,targets
pose=jump_pose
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

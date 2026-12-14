"""Prepare the robot's custom right-arm layer using the mounted bind pose."""
import json,os,sys
from scipy.spatial.transform import Rotation
sys.path.insert(0,os.environ['RSC'])
from pose import *
ref=json.load(open(os.environ['TMPX']+'/ref.json'))
P,D=body()
B=np.diag([1.,-1.,1.])
def angles(m):
 z,y,x=Rotation.from_matrix(m).as_euler("ZYX",degrees=True)
 return np.round([-x,-y,z],6).tolist()
# The side mount follows the robot's right thigh, so the prop tilts with the stride.
dockpos=A(-38.5,36.,254.0)
# X along the casing, Z perpendicular to it facing forward.
front=unit(A(-.684,.185,-.72))
right=unit(np.cross(A(-.1,.99,.18),front))
dock=np.stack([front,right,np.cross(front,right)],1)
thigh=Rotation.from_quat(ref['pilot_thigh_R'][1]).as_matrix()
dockt=thigh.T@(dockpos-np.array(ref['pilot_thigh_R'][0]))
hold=A(3.95,-2.80,-13.15)
def pose_mats(high):
 a='pilot_arm_R';b='pilot_fore_R';h='pilot_wrist_R'
 upper=A(-.51,-.83,-.245) if high else A(-.61,.18,-.78)
 lower=A(-.215,-.97,.108) if high else A(.04,-.56,-.82)
 result={}
 for n,v,target in [(a,bind[b]-bind[a],upper),(b,bind[h]-bind[b],lower),(h,None,None)]:
  original=Rotation.from_quat(ref[n][1]).as_matrix()
  if not high:
   end=B@(dockpos-dock@rz(-pi/2)@B@rx(-.93)@hold)
   elbow=solve(P[a],end,length(bind[b]-bind[a]),length(bind[h]-bind[b]),A(-.83,.86,0.))
   upper=elbow-P[a];lower=end-elbow
   target=upper if n==a else lower
  if n!=h:
   goal=basis(target,A(-1,0,0))@basis(v,A(-1,0,0)).T
  else:
   goal=rx(-.93) if high else B@dock@rz(-pi/2)@B@rx(-.93)
  rot=B@goal@D[n].T@B@original
  result[n]=angles(rot)
  if n==h and high:
   result["Offset"]=np.round(rot.T@B@goal@A(3.95,-2.80,-13.15),5).tolist()
   result["Rotation"]=angles(rot.T@rz(pi/2))
 return result
data=[pose_mats(False),pose_mats(True),dict(Offset=np.round(dockt,5).tolist(),Rotation=angles(thigh.T@dock))]
print(json.dumps(data))

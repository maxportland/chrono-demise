"""Seated kinematics, centimetres in Blender axes. The chest carries the saddle."""
from math import sin,cos,pi,sqrt
import numpy as np
A=lambda *a:np.array(a,float)
I=np.eye(3)
def rx(u):return A([1,0,0],[0,cos(u),-sin(u)],[0,sin(u),cos(u)])
def ry(u):return A([cos(u),0,sin(u)],[0,1,0],[-sin(u),0,cos(u)])
def rz(u):return A([cos(u),-sin(u),0],[sin(u),cos(u),0],[0,0,1])
def length(x):return float(np.linalg.norm(x))
def unit(x):return x/length(x)
def basis(v,pole):
 z=unit(v);y=unit(np.cross(z,pole))
 return np.stack([np.cross(y,z),y,z],1)
def solve(o,t,L,M,hint):
 ax=t-o;d=length(ax)
 assert abs(L-M)<d<L+M,(o,t,L,M,d)
 a=(d*d+L*L-M*M)/(2*d)
 return o+ax*(a/d)+basis(ax,hint)[:,0]*sqrt(L*L-a*a)
scale=1.135
anchor=A(1.55,-34.,255.)
bones={}
def bone(n,p,start,end):
 bones[n]=[p,A(*start)*scale,A(*end)*scale]
bone('pilot','chest',(0,-6,112),(0,-6,131))
bone('pilot_mid','pilot',(0,-6,131),(0,-3,149))
bone('pilot_torso','pilot_mid',(0,-3,149),(0,1,172))
bone('pilot_neck','pilot_torso',(0,1,172),(0,-1,180))
bone('pilot_helm','pilot_neck',(0,-1,180),(0,-5,198))
for s,tag in [(1,'_L'),(-1,'_R')]:
 def chain(k,p,names,points):
  for name,a,b in zip(names,points,points[1:]):
   n='pilot_'+name+tag
   bone(n,p,(a[0]*s,*a[1:]),(b[0]*s,*b[1:]));p=n
 chain(s,'pilot',['thigh','calf','boot'],[(12,-6,113),(19,-4,67),(23.6,7.,17),(27,-14,6)])
 chain(s,'pilot_torso',['arm','fore','wrist','digits'],[(22,4,162),(31,6,133),(36.5,-2,105),(37,-4,95),(32,-5,85)])
bind={k:v[1] for k,v in bones.items()}
def channels(mode,t):
 w=t*2*pi
 # Separate pelvic, thoracic and helmet responses to the stride.
 if mode=='Idle':
  return A(.45*sin(w),.28*sin(w+.2),.26*sin(w-.23),.128+.022*sin(w-.58),.017*sin(w),-.027*sin(w-.4),-.008+.027*cos(w-.74),.145*sin(w-.93),.018*sin(w-.4))
 if mode=='Walk':
  return A(-1.38*sin(w-.69),.8*sin(2*w-.98),.9+.94*cos(2*w-1.6),.175+.052*sin(2*w-.86),.068*sin(w-.64),.058*cos(w-.96),.007+.031*sin(2*w-1.79),.045*cos(w-1.36),.048*sin(w-.72))
 if mode=='Run':
  return A(-1.78*sin(w-.43),-2.3+1.55*cos(2*w-.7),5.85-5.45*cos(2*w-.33),.382+.096*cos(2*w-.72),.079*sin(w-.59),-.085*cos(w-.59),-.105+.041*sin(2*w-1.43),-.059*cos(w-1.09),.062*sin(w-.8))
 def hermite(rows,u):
  for i in range(1,len(rows)):
   if u<=rows[i][0]:
    a,b=rows[i-1],rows[i];p=rows[max(0,i-2)];q=rows[min(len(rows)-1,i+1)]
    h=b[0]-a[0];v=(u-a[0])/h
    return a[1]+(b[1]-a[1])*(3-2*v)*v*v+h*v*(1-v)*((1-v)*(b[1]-p[1])/(b[0]-p[0])-v*(q[1]-a[1])/(q[0]-a[0]))
  return rows[-1][1]
 touch=A(0,-.7,3.2,.238,0.,0.,-.084,0.,0.)
 if mode=='Jump':
  return hermite([(0,A(0,1.,.3,.15,0,0,.06,0,0)),(.19,A(-.7,-1.,3,.32,.018,.022,.099,.014,.01)),(.47,A(-.4,-3.,7.2,.455,.024,.026,-.05,.035,0)),(.79,A(.42,.65,5.6,.18,-.024,-.03,-.19,-.013,-.02)),(1,touch)],t)
 dest={'Land':'Idle','LandRun':'Run','LandStride':'Walk'}[mode]
 u=t*(14./{'Run':20,'Walk':32,'Idle':96}[dest])
 sink=A(0,-1.05,-.52,.41 if dest=='Run' else .363,.01,.01,.015,.018,.016)
 return hermite([(0,touch),(3/14,sink),(6/14,A(0,-.5,1.3,.431,.014,-.009,.083,0,.01)),(11/14,channels(dest,u))],t) if t<11/14 else channels(dest,u)
def body(mode='Bind',t=0.):
 x,y,z,pitch,roll,twist,nod,look,rock=channels(mode,t) if mode!='Bind' else A(0,0,0,.14,0,0,0,0,0)
 if mode!="Bind":nod-=.246
 pitch+=.119+.065*min(1.,z/5.)
 P={'pilot':anchor+A(x,y,z)}
 D={'pilot':ry(-.44*roll)@rz(.37*twist)@rx(pitch*.27),'pilot_mid':rz(twist*.63)@ry(roll*.49)@rx(pitch*.79),'pilot_torso':rz(twist)@ry(roll)@rx(pitch),'pilot_neck':rz(.5*look)@ry(.35*roll)@rx(.45*pitch+.38*nod),'pilot_helm':rz(look)@ry(.23*roll)@rx(nod)}
 for n in ['pilot_mid','pilot_torso','pilot_neck','pilot_helm']:
  par=bones[n][0];P[n]=P[par]+D[par]@(bind[n]-bind[par])
 for s,tag in [(1,'_L'),(-1,'_R')]:
  for limb in ['leg','arm']:
   leg=limb=='leg'
   a,b,c=['pilot_'+k+tag for k in (['thigh','calf','boot'] if leg else ['arm','fore','wrist'])]
   par=bones[a][0]
   P[a]=P[par]+D[par]@(bind[a]-bind[par])
   if leg:
    P[c]=A(1.55+s*57.,-52.,178.0)
    D[c]=rz(-.035*s)@rx(.021+rock*s*.43)
    hint=A(.72*s,-1.,.11)
   else:
    P[c]=A(1.55+s*20.,-68.,280.)
    D[c]=rz(-.2*s)@rx(-.91)
    hint=A(.76*s,1.,-.36)
   P[b]=solve(P[a],P[c],length(bind[b]-bind[a]),length(bind[c]-bind[b]),hint)
   if leg:
    pole=A(s,-.045,.03);new=A(s*.75,.68,.0)
    for u,v in [(a,b),(b,c)]:
     D[u]=basis(P[v]-P[u],new if u==a else A(s,.31,.02))@basis(bind[v]-bind[u],pole).T
   else:
    for u,v in [(a,b),(b,c)]:
     D[u]=basis(P[v]-P[u],A(s,.0,.0))@basis(bind[v]-bind[u],A(s,.0,.0)).T
    d='pilot_digits'+tag
    P[d]=P[c]+D[c]@(bind[d]-bind[c])
    D[d]=D[c]@ry(s*.38)
 return P,D
if __name__=='__main__':
 P,D=body()
 for n,a in P.items():
  if not n.endswith('_R'):print(n,a.round(2))
 for mode in ['Idle','Walk','Run','Jump','Land','LandRun','LandStride']:
  for i in range(97):body(mode,i/96)


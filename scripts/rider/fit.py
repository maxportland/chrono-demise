from pose import *
from measure import plot,rt
import scipy.sparse as sp
import json
q=np.load(rt+'/geo.npz')
v,f,lab=q['v'],q['f'],q['lab']
x,y,z=v.T;a=abs(x)
def S(v,l,h):
 t=np.clip((v-l)/(h-l),0,1);return t*t*(3-2*t)
arm=(a>np.interp(z,[0,82,96,116,135,149,160,170],[29,28,25,23,20,21,20,18]))&(z>82)
arm=(arm | (lab==0)|np.isin(lab,[15,16,25,26]))&(z<174)
leg=(~arm)*(1-S(z,101.,118.5))*S(a,3.0,12.) 
leg=np.where((z<100)&(~arm),1.,leg)
leg=np.where(np.isin(lab,[17,18,23,24]),.16,leg)
body_w=1-arm.astype(float)-leg
helm=(lab==20).astype(float)
neck=S(z,169.,178.)*(1-helm)*(a<14)
torso=S(z,134,145)*(1-neck)*(1-helm)
mid=S(z,119,130)*(1-torso)*(1-helm)*(1-neck)
w=dict(pilot=body_w*(1-helm-neck-torso-mid),pilot_mid=body_w*mid,pilot_torso=body_w*torso,pilot_neck=body_w*neck,pilot_helm=body_w*helm)
for s,tag in [(1,'_L'),(-1,'_R')]:
 side=(x*s>0.)
 L=leg*side
 T=S(z+.06*y,63.,71.)
 F=1-S(z,15,23)
 w['pilot_thigh'+tag]=L*T;w['pilot_calf'+tag]=L*(1-T)*(1-F);w['pilot_boot'+tag]=L*F
 A0=arm*side
 U=S(z+.21*y,131.5,137.3)
 W=S(z,102.,108.)
 H=S(z,93.6,97.7)
 w['pilot_arm'+tag]=A0*U;w['pilot_fore'+tag]=A0*(1-U)*W
 w['pilot_wrist'+tag]=A0*(1-W)*H;w['pilot_digits'+tag]=A0*(1-H)
weights=np.stack([w[k] for k in bones],1)
r=f.flatten();c=f[:,[1,2,0]].flatten()
g=sp.csr_matrix((1./(np.linalg.norm(v[r]-v[c],axis=1)+.08),(r,c)),shape=(len(v),len(v)))
g=g+g.T;g=sp.diags(1./np.maximum(g.sum(1).A1,.0001))@g
w0=weights.copy()
for i in range(4):weights=.37*w0+.63*(g@weights)
weights[weights<.003]=0
np.put_along_axis(weights,weights.argsort(1)[:,:-4],0,axis=1)
weights/=weights.sum(1)[:,None]
assert np.isfinite(weights).all()
P,D=body()
def skin(P,D):
 return sum((P[n]+(v*scale-bind[n])@D[n].T)*weights[:,i:i+1] for i,n in enumerate(bones))
m=skin(P,D)
q=np.load(rt+'/rex.npz');rex,rf=q['v'].copy(),q['f'];lab=np.load(rt+'/rexlab.npy')
x,y,z=rex.T.copy()
# Both stirrups originally hang at different heights and face sideways.
# Turn the irons under the boots and gather the excess leather up the barrel.
tack=np.zeros(len(x),bool)
for s in [1,-1]:
 plus=s==1
 mask=((x>44)&(y>-85)&(y<-53)&(z<178)&(lab==0))|np.isin(lab,[46,47,48]) if plus else np.isin(lab,[1,2,3])
 lo=107.8 if plus else 130.
 center=50.8 if plus else -51.5
 t=S(z,lo+19,211. if not plus else 178.)
 ang=(1-t)*s*pi*.5
 xx=(x-center);yy=y+69.
 X=(1-t)*(1.55+59*s)+t*center+xx*np.cos(ang)-yy*np.sin(ang)
 Y=-65.5-3.5*t+xx*np.sin(ang)+yy*np.cos(ang)
 Z=np.interp(z,[lo-5,lo+21,178. if plus else 211.,310],[151.8,177.8,178. if plus else 211.,310])
 if plus:
  # The first connected edge of the long leather is at z=177.5. Lift both sides of the seam.
  Z=np.interp(z,[lo-5,lo+21,178.,211.,310],[151.8,177.8,193.,211.,310])
  t=S(z,lo+19,184)
  mask &= z<172
  # keep a monotonically descending strip even where the strap joins the saddle
  upper=(x>43)&(x<50.5)&(y>-72)&(y<-63)&(z>=172)&(z<203)&(lab==0)
  mask |= upper;Z=np.interp(z,[lo-5,lo+21,178.,203.,310],[151.8,177.8,190.5,203.,310])
 rex[mask]=np.stack([X,Y,Z],1)[mask];tack|=mask
# rigid seat, straps and horn follow one support frame
fixed=tack | ((z>222)&(y>-94)&(y<1)&(abs(x-1.55)<36))|np.isin(lab,[4,5,6,30,45])
np.savez(rt+'/fit.npz',v=v*scale,f=f,bot=m,weights=weights,rex=rex,fixed=fixed)
json.dump({n:[p,a.tolist(),b.tolist(),P[n].tolist(),D[n].tolist()] for n,(p,a,b) in bones.items()},open('Source/Rider/joints.json','w'),indent=1)
print('fit',m.min(0),m.max(0),fixed.sum(),np.percentile(np.linalg.norm(m[r]-m[c],axis=1)/np.maximum(.01,np.linalg.norm(v[r]-v[c],axis=1)*scale),[1,50,95,99,99.9,100]))
def preview(a,angle,file):
 V=np.vstack([a,rex])@rz(angle).T
 F=np.vstack([f,rf+len(v)])
 col=np.vstack([np.tile([175,208,255],(len(v),1)),np.tile([205,158,105],(len(rex),1))])
 plot(V,F,[(1,2,0,1,536,1450,4,-125,30,140,360,20),(0,2,1,-1,1030,1450,4,-80,80,140,360,20)],file,(1370,914),col)
preview(m,0,'fit')
preview(skin(*body('Run',.05)),.27,'lean')

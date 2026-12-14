"""Mark the saddle and head as rigid areas, then smooth joint transitions on the mesh."""
import numpy as np, json
from scipy.sparse import csr_matrix,diags
d=np.load('build/points.npz');v,f,lab=d['v'],d['f'],d['lab']
x,y,z=v.T; a=abs(x-3)
def smooth(t,l,h):
 u=np.clip((t-l)/(h-l),0.,1.);return u*u*(3-2*u)
def S(t,l,h):return smooth(t,l,h)
bones={}
def bone(name,parent,p,q):
 bones[name]=[parent,p,q]
bone('root','',[0,0,0],[0,-42,0])
bone('pelvis','root',[0,6,326],[0,-75,335])
bone('chest','pelvis',[0,-75,335],[0,-217,365])
bone('neck','chest',[0,-215,365],[0,-310,444])
bone('head','neck',[0,-307,443],[0,-472,476])
tail=[[0,67,324],[0,150,310],[0,240,293],[0,330,282],[0,417,270],[0,499,233]]
for i in range(5):bone('tail%02d'%(i+1),'pelvis' if not i else 'tail%02d'%i,tail[i],tail[i+1])
W={k:np.zeros(len(x)) for k in bones}
ax=(y+210)-.22*(z-350)
W['head']=1-S(ax,-127,-69)
W['neck']=S(ax,-127,-69)*(1-S(ax,-36,44))
W['chest']=S(ax,-36,44)*(1-S(y,-94,27))
W['pelvis']=S(y,-94,27)*(1-S(y,9,130))
for i in range(5):
 h=tail[i][1];t=tail[i+1][1]; W['tail%02d'%(i+1)]=S(y,9,130) if i==0 else S(y,h-45,h+45)
 if i<4: W['tail%02d'%(i+1)]*=1-S(y,t-45,t+45)
# isolate legs at the crease under the belly, high lateral thigh and rear of calf
leg=(1-S(z,248,366))*S(y,-105,-54)*(1-S(y,51,118))*S(a,25,57)
leg=np.maximum(leg,(1-S(z,193,226))*S(y,-102,-75)*(1-S(y,98,118))*S(a,17,42))
leg=np.maximum(leg,(1-S(z,120,194))*S(y,-116,-94))
arm=(1-S(z,284,353))*(1-S(y,-209,-179))*S(a,34,70)
leg=np.where((z>228)&(y<-66),0,leg)
# hardware and leather straps, including the stirrups
harness=(y>-166)&(y<-85)&(z<265)&(z>178)&(a>68)
leg[harness]=0
for k in W: W[k]*=(1-leg)*(1-arm)
for side,x0,kn,ho,to in [('L',82,(-33,220),(8,94),(-32,27)),('R',-76,(-12,220),(72,110),(46,27))]:
 tag='_'+side
 ps=[[x0,6,326],[x0,*kn],[x0,*ho],[x0,*to],[x0,to[0]-60,10]]
 l=leg*((x>0)==(side=='L'))
 # broad joints at the knee and hock, stiff soles
 knee=S(z+.12*(y-kn[0]),kn[1]-38,kn[1]+34)
 ankle=S(z-.08*(y-ho[0]),ho[1]-24,ho[1]+30)
 pad=S(z+.27*(y-to[0]),to[1]+2,to[1]+29)
 parent='pelvis'
 for j,(name,mask) in enumerate(zip(['thigh','shin','hock','foot'],[knee,(1-knee)*ankle,(1-ankle)*pad,(1-ankle)*(1-pad)])):
  bone(name+tag,parent,ps[j],ps[j+1]);parent=name+tag
  W[name+tag]=l*mask
 bone('arm'+tag,'chest',[x0,-225,326],[x0,-210,277])
 bone('claw'+tag,'arm'+tag,[x0,-210,277],[x0,-241,228])
 u=arm*((x>0)==(side=='L'))
 W['arm'+tag]=u*S(z,262,290);W['claw'+tag]=u*(1-S(z,262,290))
w=np.stack(list(W.values()),1)
assert list(W)==list(bones)
# Diffusion respects the open space between jaw, toes, stirrups and torso.
row=f.flatten();col=f[:,[1,2,0]].flatten()
m=csr_matrix((1/(np.linalg.norm(v[row]-v[col],axis=1)+2),(row,col)),shape=(len(v),len(v)))
m+=m.T
m=diags(1/np.maximum(m.sum(1).A1,1.e-8))@m
w0=w.copy()
for i in range(5):w=.20*w0+.8*(m@w)
# Detached hard surface pieces follow their attachments.
for i in range(max(lab)+1):
 mask=lab==i
 if mask.sum()>1000:continue
 xx,yy,zz=v[mask].mean(0)
 if yy<-315:w[mask]=0;w[mask,list(bones).index('head')]=1
 if -180<yy<15 and zz>185:
  w[mask]=0;w[mask,2]=.82;w[mask,1]=.18
w[w<.005]=0
np.put_along_axis(w,w.argsort(1)[:,:-4],0,axis=1)
w[w.sum(1)<1e-6,1]=1
w/=w.sum(1)[:,None]
print([(k,round(float(t.sum()),1)) for k,t in zip(bones,w.T)])
np.save('build/weights.npy',w.astype(np.float32))
json.dump(bones,open('Source/joints.json','w'),indent=1)

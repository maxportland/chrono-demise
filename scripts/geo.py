import numpy as np
from PIL import Image,ImageDraw
d=np.load("build/mesh.npz")
v,f=d["v"]*1000,d["f"]
v[:,2]-=v[:,2].min()
import scipy.sparse as sp
g=sp.csr_matrix((np.ones(f.size),(f.flatten(),f[:,[1,2,0]].flatten())),shape=(len(v),len(v)))
n,lab=sp.csgraph.connected_components(g,directed=False)
print(n,len(v))
for i in np.argsort(-np.bincount(lab))[:12]:
 a=v[lab==i];print(len(a),a.min(0).round(),a.max(0).round())
np.savez("build/points.npz",v=v,f=f,lab=lab)
def show(v,f,output='build/grid.png'):
 im=Image.new('RGB',(1460,980),'#162330');dr=ImageDraw.Draw(im,'RGBA')
 for x,y,z,x0,y0,depth in [(1,2,0,530,580,1),(0,2,1,1260,580,1),(1,0,2,530,780,1)]:
  xy=np.array([x0,y0])+v[:,[x,y]]*[1,-1]
  pts=v[f];norm=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9)
  shade=(.2+.5*np.abs(norm[:,z])+.28*norm[:,y]-.18*norm[:,x]).clip(.08,1)
  for j in np.argsort(pts[:,:,z].mean(1)*depth):
   c=int(shade[j]*237)
   dr.polygon([tuple(p) for p in xy[f[j]]],(c,c,c))
  for i in range(-500 if x==1 else -150,501 if x==1 else 151,50):
   u=x0+i;dr.line((u,y0-(555 if y==2 else 170),u,y0+(0 if y==2 else 170)),(60,213,210,65));dr.text((u-9,y0+(0 if y==2 else 170)),str(i))
  for i in range(0 if y==2 else -150,551 if y==2 else 151,50):
   u=y0-i;dr.line((x0-(500 if x==1 else 180),u,x0+(500 if x==1 else 180),u),(60,213,210,65));dr.text((x0-(525 if x==1 else 205),u-5),str(i))
 im.save(output)
show(v,f)

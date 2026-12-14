import numpy as np
import scipy.sparse as sp
from PIL import Image,ImageDraw
import os
rt=os.environ['RT']
def plot(v,f,views,out,dims,colors=None):
 img=Image.new('RGB',dims,'#15212d');p=ImageDraw.Draw(img,'RGBA')
 pts=v[f];norm=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9)
 for a,b,h,sgn,x0,y0,scale,al,ah,bl,bh,tick in views:
  xy=np.array([x0,y0])+v[:,[a,b]]*[scale,-scale]
  shape=(.16+.57*np.abs(norm[:,h])+.27*norm[:,b]-.16*norm[:,a]).clip(.08,1)
  mask=(v[:,a]>=al)&(v[:,a]<=ah)&(v[:,b]>=bl)&(v[:,b]<=bh)
  for j in np.argsort(pts[:,:,h].mean(1)*sgn):
   if not mask[f[j]].any():continue
   col=(np.array([215,215,215]) if colors is None else colors[f[j]].mean(0))*shape[j]
   p.polygon([tuple(q) for q in xy[f[j]]],tuple(col.astype(int)))
  for i in np.arange(al,ah+1,tick):
   u=x0+i*scale;p.line((u,y0-bh*scale,u,y0-bl*scale),(40,211,194,75));p.text((u-7,y0-bl*scale+1),str(i))
  for i in np.arange(bl,bh+1,tick):
   u=y0-i*scale;p.line((x0+al*scale,u,x0+ah*scale,u),(40,211,194,75));p.text((x0+al*scale-22,u-5),str(i))
 img.save(rt+'/'+out+'.png')
if __name__=='__main__':
 for n in ['bot','rex']:
  d=np.load(rt+'/'+n+'.npz');v,f=d['v'],d['f']
  if n=='bot':
   v[:,2]-=v[:,2].min();v*=200
   g=sp.csr_matrix((np.ones(f.size),(f.flatten(),f[:,[1,2,0]].flatten())),shape=(len(v),len(v)))
   N,lab=sp.csgraph.connected_components(g,directed=False)
   print(N,len(v))
   for i in np.argsort(-np.bincount(lab))[:13]:
    a=v[lab==i];print(i,len(a),a.min(0).round(),a.max(0).round())
   np.savez(rt+'/geo.npz',v=v,f=f,lab=lab)
   plot(v,f,[(0,2,1,-1,395,825,4,-90,90,0,200,10),(1,2,0,1,952,825,4,-30,30,0,200,10)],n,(1100,855))
  else:
   g=sp.csr_matrix((np.ones(f.size),(f.flatten(),f[:,[1,2,0]].flatten())),shape=(len(v),len(v)))
   _,lab=sp.csgraph.connected_components(g,directed=False)
   np.save(rt+'/rexlab.npy',lab)
   plot(v,f,[(1,2,0,1,715,1225,4,-160,35,95,290,10),(1,0,2,1,715,1308,4,-160,35,-90,90,10),(0,2,1,-1,1230,1225,4,-90,90,95,290,10)],n+'view',(1630,1700))


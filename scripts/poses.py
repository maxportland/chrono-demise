from PIL import Image,ImageDraw
import numpy as np
d=np.load("build/walk_mesh.npz");v=d['v'];f=d['f']
print("loop max delta",abs(v[0]-v[-1]).max(),"foot min",v[:,:,2].min(1).round(2))
im=Image.new('RGB',(1360,860),'#192330');dr=ImageDraw.Draw(im)
for k,i in enumerate([0,8,16,24]):
 u=340+(k%2)*680;w=399+(k//2)*430
 q=v[i]*1.19;xy=np.array([u,w])+q[:,[1,2]]*[1,-1]
 dr.line((u-338,w,u+337,w),'#468e9c')
 p=q[f];norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9)
 shade=(.28+.43*abs(norm[:,0])+.3*norm[:,2]-.15*norm[:,1]).clip(.12,1)
 for j in np.argsort(p[:,:,0].mean(1)):
  c=int(shade[j]*(235 if p[j,:,0].mean()>-18 else 130))
  dr.polygon([tuple(a) for a in xy[f[j]]],(c,c,c))
im.save("build/poses.png")

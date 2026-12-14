"""Prehistoric Period Forest Clearing. All geometry and instance transforms use meters, +X forward."""
import os, math, json
import numpy as np
from scipy.ndimage import map_coordinates
from pathlib import Path
dst=Path(os.environ['TEMP_M']); src=Path(os.environ['ME'])
rng=np.random.default_rng(7843)
def smooth(x,a,b):
 v=np.clip((x-a)/(b-a),0,1); return v*v*(3-2*v)
tables=np.random.default_rng(13321).uniform(-1,1,(10,256,256))
def noise(x,y,w,i=0):
 return map_coordinates(tables[i],np.stack([x/w,y/w]),order=1,mode='grid-wrap')
# The leading group is visible from the Player Start. All basins have level water.
pools=[(6.4,3.65,3.7,2.14,-.41),(1.0,-4.9,2.27,1.1,.29),(11.5,-4.65,3.25,2.4,.63),
 (4.5,.58,.78,.43,.2),(9.8,1.9,1.16,.61,-.5),(9.65,-1.5,.9,.57,.4),
 (18.9,4.8,2.2,3.65,-.6),(26.6,-6.8,5.5,2.93,-.25),(23.4,-3.9,1.8,1.5,-.24),
 (14,16.5,4.8,3.1,.34),(-10.3,1.9,3.1,4.2,-.25),(-14,-18.7,5.4,2.7,.72),
 (-6.2,-12.3,1.84,.94,-.33),(-16.1,15.4,4.32,1.74,.43),(1.6,24.8,2.21,3.6,-.53),
 (5.8,-27.8,3.54,2.4,.11),(26.7,20.5,2.8,2.1,-.29),(-28,-1.2,5.1,1.86,-.31),
 (-26,-5,2.,1.02,.66),(25,-21,2.6,1.53,1.)]
def model(x,y):
 r=np.hypot(x,y)
 n0=noise(x,y,.41);n1=noise(x,y,1.45,1);n2=noise(x,y,5,2);n3=noise(x,y,14,3)
 n4=noise(x,y,27,4);n5=noise(x,y,47,5);n6=noise(x,y,97,6)
 # Distance in metres to a warped shoreline.
 wet=np.full_like(x,20.,dtype=float)
 dx=x+.32*n1+.23*n0+.074*noise(x,y,.22,7)
 dy=y+.39*noise(x,y,1.51,8)+.2*noise(x,y,.44,3)+.075*noise(x,y,.21,9)
 for px,py,a,b,rot in pools:
  ii=(abs(x-px)<a+b+3)&(abs(y-py)<a+b+3)
  if not np.any(ii):continue
  h=dx[ii]-px;k=dy[ii]-py; c=math.cos(rot);s=math.sin(rot)
  dist=(np.hypot((h*c+k*s)/a,(-h*s+k*c)/b)-1)*min(a,b)
  wet[ii]=np.minimum(wet[ii],dist)
 floor=.12+.019*n0+.052*n1+.12*(n2*.5+.55)
 z=floor*smooth(wet,0,1.12)-.112*(1-smooth(wet,-.74,0))+.046*np.clip(wet,-1,1)
 z+=smooth(wet,1,5.4)*smooth(r,7,31)*(.38+.68*n3+.3*n2)
 z+=smooth(r,28,65)*(1.8+1.8*n3+2.05*n4+.38*n2+.06*n1)
 # Undulating perimeter and distant crags shape the skyline from all headings.
 ang=np.arctan2(y,x)
 rim=74+8*np.sin(ang*5+.7)+4*n3
 z+=smooth(r-rim,-19,4)*(6.5+3*n4+2*n3)
 z+=smooth(r-rim,2,11)*19
 z+=smooth(r,95,157)*(-12+19*n5+4*n3)
 ridge=1-np.abs(n4)
 z+=smooth(r,112,218)*(31+43*n6+22*n5+21*ridge+12*n3+6*n2+2*n1)
 z+=smooth(r,135,195)*np.maximum(0,1-np.abs((r-203)/94))*(22+25*np.sin(ang*4-1)+12*np.cos(ang*9))
 z+=smooth(r,224,277)*(-22+12*n4)
 # Store moisture, grass variation and rock exposure in the mesh's vertex colors.
 mud=1-smooth(wet+n0*.12,.1,.62+.2*n1)
 variation=np.clip(.48+.29*n2+.21*n3+.23*n1+.15*n0,0,1)
 cliff=np.maximum(smooth(r-rim+n2*3+n1,1,9),smooth(r,99,119))
 cliff=np.maximum(cliff,smooth(r,42,85)*smooth(n2+n3,-.65,1.3))
 return z,wet,np.stack([mud,variation,cliff],axis=-1)
def save(key,v,f,uv,col):
 np.savez(dst/('SM_'+key+'.npz'),v=v.astype('f'),f=f.astype('i'),uv=uv.astype('f'),col=col.astype('f'))
def generate_land():
 q=np.r_[np.arange(0,38,.20),np.arange(38,65,.55),np.arange(65,95,1.1),np.arange(95,286,2.4)]
 q=np.r_[-q[:0:-1],q];n=len(q);x,y=np.meshgrid(q,q)
 z,wet,col=model(x,y)
 i=np.arange(n*n).reshape(n,n)[:-1,:-1].ravel()
 f=np.concatenate([np.stack([i,i+1,i+n+1],1),np.stack([i,i+n+1,i+n],1)])
 v=np.stack([x,y,z],2).reshape(-1,3)
 save('Meadow',v,f,v[:,:2]/3.9,col.reshape(-1,3))
 print('terrain',n,v.shape,z.min(),z.max())
 # Flat planes intersect the sloped banks, so the waterline follows every inlet.
 v=[];f=[]
 for x,y,a,b,rot in pools:
  base=len(v);v.append([x,y,0])
  for j in range(48):
   t=math.pi*j/24;h=(a+1.14)*math.cos(t);k=(b+1.14)*math.sin(t)
   v.append([x+h*math.cos(rot)-k*math.sin(rot),y+h*math.sin(rot)+k*math.cos(rot),0])
   f.append([base,base+j+1,base+1+(j+1)%48])
 v=np.array(v);save('Pools',v,np.array(f),v[:,:2]*.36,np.ones_like(v))
 # Field planting plan. Keep the play area open with narrow bands of flowers.
 groups={}
 def add(name,x,y,z,ang,sx,sy,sz):
  groups.setdefault(name,[]).extend(np.round(np.stack([x,y,z,ang,sx,sy,sz],1),4).tolist())
 def scatter(name,count,R,minR,density,sz,high=1.,burial=0.,stretch=False):
  u=rng.random(count)*2*np.pi;r=np.sqrt(rng.uniform(minR**2,R**2,count))
  x=r*np.cos(u);y=r*np.sin(u);z,wet,col=model(x,y);v=col[:,1]
  m=rng.random(count)<density(wet,v,r,x,y)
  scale=sz(wet,v,r,x,y)*rng.uniform(.73,1.25,count)
  sx=scale[m];sy=sx*rng.uniform(.86,1.2,len(sx));sz=sx*high*rng.uniform(.78,1.2,len(sx))
  if stretch:sx=sx*rng.uniform(1.2,2.55,len(sx))
  add(name,x[m],y[m],z[m]-burial*sz,rng.random(len(sx))*360,sx,sy,sz)
 scatter('Tuft',48500,46,0,lambda d,v,r,x,y:smooth(d,.16,.67)*(.53+.58*v),lambda d,v,r,x,y:(.73+.68*v)*(.82+.18*smooth(d,0,1.1)),burial=.016)
 scatter('Sward',23500,76,20,lambda d,v,r,x,y:smooth(d,.45,1.)*smooth(r,20,38)*.87,lambda d,v,r,x,y:1.35+.78*v,high=.77,burial=.03)
 for n,i in [('Daisy',6),('Lupine',7)]:
  scatter(n,8800,43,0,lambda d,v,r,x,y:smooth(d,.34,.8)*smooth(noise(x,y,2.52,i)+.4*noise(x,y,1.,4),.25,.83)*.82,lambda d,v,r,x,y:.95+.32*v,burial=.014)
 scatter('Rush',25500,35,0,lambda d,v,r,x,y:smooth(d,-.27,-.03)*(1-smooth(d,.2,.62))*smooth(noise(x,y,1.95,3),-.1,.68),lambda d,v,r,x,y:.7+.58*v,burial=.018)
 scatter('Pebble',30000,36,0,lambda d,v,r,x,y:(1-smooth(d,.15,.71))*smooth(d,-.55,.0),lambda d,v,r,x,y:.029+.12*v,burial=.24,stretch=True)
 scatter('Crag',620,69,21,lambda d,v,r,x,y:smooth(r,21,41)*smooth(noise(x,y,8,7),-.19,.65),lambda d,v,r,x,y:.9+2.6*v,burial=.31,stretch=True)
 scatter('Crag',640,99,59,lambda d,v,r,x,y:.95,lambda d,v,r,x,y:3+5*v,burial=.32,stretch=True)
 for x,y,b in [(13,-11,1.1),(17,10,.74),(-12,-8,.7),(-8,14,1.5),(22,-15,2.1),(-21,1,1.5),(37,9,2.8),(32,-19,1.75),(22,22,1.4),(-17,23,1.95)]:
  for i in range(5):
   tx=np.array([x+b*rng.uniform(-1.9,1.9)]);ty=np.array([y+b*rng.uniform(-1.5,1.5)]);z,d,_=model(tx,ty)
   t=np.array([rng.uniform(.3,1.4)*b])
   if d[0]>.55:add('Crag',tx,ty,z-t*.22,t*170,t*1.55,t,t*.9)
 for key,i in [('Fir',0),('Spruce',1)]:
  scatter(key,1750,89,29,lambda d,v,r,x,y:smooth(r,29,50)*(.12+.87*smooth(noise(x,y,16,8)+.42*noise(x,y,4,5),-.4,.55)),lambda d,v,r,x,y:.67+.61*v,burial=.42)
 for x,y,b in [(18,-15,1.16),(20,-13,.81),(21,-17,.66),(23,14,1.06),(25,15,.65),(28,10,.7),(-15,-13,.78),(-21,-14,1.16),(-24,-10,.86),(-15,24,.91),(-22,22,.71),(1,34,1),(9,37,.98)]:
  tx=np.array([x],float);ty=np.array([y],float);z,_,_=model(tx,ty);t=np.array([b])
  add('Fir',tx,ty,z-.25,t*389,t,t,t)
 print({n:len(g) for n,g in groups.items()})
 json.dump(groups,open(src/'Field.json','w'),separators=(',',':'))
if __name__=='__main__':generate_land()

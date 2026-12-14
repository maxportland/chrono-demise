from land import *
from math import pi,sin,cos
from scipy.spatial import ConvexHull
U=rng.uniform
def vec(a):return np.array([cos(a),sin(a),0.])
Z=np.array([0.,0.,1.])
def start():
 global points,faces,colors,coords
 points=[];faces=[];colors=[];coords=[]
def end(n):
 print(n,len(faces))
 save(n,*map(np.array,[points,faces,coords,colors]))
def poly(v,c,uv=None):
 i=len(points);points.extend(v)
 if np.ndim(c)==1:colors.extend([c]*len(v))
 else:colors.extend(c)
 if uv is None:uv=[[0.,0.],[1.,0.],[.5,1.],[0.,1.]][:len(v)]
 coords.extend(uv)
 faces.append([i,i+1,i+2])
 if len(v)==4:faces.append([i,i+2,i+3])
def rod(a,b,r,s,c,segs=4):
 for j in range(segs):
  u=vec(2*pi*j/segs);v=vec(2*pi*(j+1)/segs)
  poly([a+r*u,a+r*v,b+s*v,b+s*u],c,[(j/segs,1),((j+1)/segs,1),((j+1)/segs,0),(j/segs,0)])
def card(bot,top,dir,w,rect,c1,c2):
 xl,yt,xr,yb=np.array(rect)/360
 side=dir*w/2
 poly([bot-side,bot+side,top+side,top-side],[c1,c1,c2,c2],[(xl,yb),(xr,yb),(xr,yt),(xl,yt)])
def blade(q,ang,width,h,bend,base,tip):
 s=vec(ang+pi/2)*width*.5;bend=vec(ang)*bend
 r=q+Z*h*.61+bend*.29; t=q+Z*h+bend
 poly([q-s,q+s,r+s*.71,r-s*.71],[base,base,tip,tip])
 poly([r-s*.71,r+s*.71,t],tip)
for typ,count,w in [('Tuft',8,.43),('Sward',10,.65)]:
 start()
 for i in range(count):
  bot=vec(U(0,6.28))*U(.04,w)-Z*.045
  top=bot+Z*U(.19,.33)+vec(U(0,6.28))*.051
  card(bot,top,vec(U(0,6.28)),U(.50,.79),(73,270,172,319),[.24,.24,0.],[U(.73,1),U(.72,1),0.])
 if typ=='Tuft':
  for j in range(32):
   q=vec(U(0,6.28))*U(.01,w)-Z*.033
   blade(q,U(0,6.28),U(.012,.028),U(.16,.36),U(.03,.14),[.05,.13,1.],[U(.5,1.),U(.7,1.),1.])
 end(typ)
for typ in ['Rush','Lupine','Daisy']:
 start()
 for i in range(7 if typ=='Rush' else 8):
  q=vec(U(0,6.28))*U(.04,.39)-Z*.045
  h=U(.28,.48) if typ=='Daisy' else U(.42,.68) if typ=='Lupine' else U(.48,.94)
  tip=q+Z*h+vec(U(0,6.28))*.1
  stem=[.092,.204,.026]
  rod(q,tip,.005,.003,stem,3)
  for j in range(7 if typ=='Rush' else 2):
   blade(q,U(0,6.28),U(.012,.034) if typ=='Rush' else .048,h*U(.58,1.0),U(.05,.27),[.014,.068,.019],[.18,U(.24,.46),.045])
  if typ=='Rush':
   if i%2:rod(tip-.14*Z,tip,.021,.016,[.16,.065,.024],6)
  elif typ=='Daisy':
   petal=[1,.87,.58] if i%3 else [1,.56,.027]
   for j in range(7):
    u=vec(j*2*pi/7);s=vec(j*2*pi/7+pi/2)
    poly([tip-.009*s,tip+.008*s,tip+.015*s+u*.041+.013*Z,tip-.015*s+u*.041+.014*Z],petal)
   rod(tip,tip+Z*.016,.015,.005,[.94,.38,.025],5)
  else:
   for j in range(13):
    t=tip-j*.013*Z
    u=vec(j*2.35);s=vec(j*2.35+pi/2)
    c=[.41-.018*j,.28-.016*j,.85-.019*j]
    poly([t-.008*s,t+.008*s,t+.021*s+.028*u+.032*Z,t-.021*s+.034*u+.034*Z],c)
 end(typ)
for typ,rad,H,tier in [('Fir',2.4,13.,16),('Spruce',1.94,10.4,12)]:
 start()
 rod(-Z*.74,H*.97*Z,.245,.043,[.45,.4,1.],8)
 for j in range(tier):
  t=j/tier
  z=H*(.115+.86*t)
  branchrad=rad*(1-t)**.62*(.86+.16*math.sin(j*4.7))
  for k in range(9):
   a=2*pi*k/9+j*2.4+U(-.14,.14)
   u=vec(a);v=vec(a+pi/2)
   p=Z*(z+U(-.28,.28));d=branchrad*U(.73,1.25)
   tip=p+u*d+Z*d*(t*.53-U(.06,.38))
   base=[.27,.4,0];c=[U(.61,.97),U(.7,1.),0]
   # A shadowed needle mass and crossed sprays along each bough.
   width=.38*d
   poly([p,p+.46*(tip-p)+v*width-.21*Z*d,tip,p+.46*(tip-p)-v*width-.21*Z*d],[base,c,c,c])
   for off in [-.16,.16]:
    card(p-.04*u,tip+.23*u+.12*Z,(v+Z*(off*3)),1.05*d,(100,140,236,282),base,c)
    card(p+(tip-p)*.26,tip+.24*Z+v*off*2*d, v*.86-Z*off*2, d*.75,(230,12,340,134),base,c)
  if j==tier-1:
   for j2 in range(4):card(p,H*Z,vec(j2*pi/4),.82,(230,12,340,134),base,c)
 end(typ)
for typ,n in [('Crag',146),('Pebble',18)]:
 start()
 a=rng.normal(size=(n,3));a/=np.linalg.norm(a,axis=1)[:,None]
 a=np.sign(a)*abs(a)**.73*rng.uniform(.87,1.1,(n,1))
 a[:,2]=a[:,2]*.83+.23*a[:,0]+.12*a[:,1]
 hull=ConvexHull(a)
 for face in hull.simplices:
  pts=a[face];d=np.cross(pts[1]-pts[0],pts[2]-pts[0])
  if d@pts.mean(0)<0:pts=pts[::-1];d=-d
  ix=np.delete([0,1,2],np.argmax(np.abs(d)))
  c=[[.75,.69,.60] for h in pts[:,2]]
  poly(pts*.69,c,pts[:,ix]*.93)
 end(typ)

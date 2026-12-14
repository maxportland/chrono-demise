"""Skin the Meshy source in Blender's -Y facing coordinate frame. Units in cm."""
import numpy as np

def smooth(t, a, b):
    x = np.clip((t-a)/(b-a), 0, 1)
    return x*x*(3-2*x)

def build(vertices, triangles):
    v = (vertices - [.002, 0, vertices[:,2].min()])*310
    x,y,z = v.T
    assert np.allclose(v.min(0),[-37,-148,0],atol=1.5)
    s = smooth
    # Move the hip above the root, straighten the neck, lengthen the forearms
    # and flatten the upturned tip so the tail can counterbalance a lunge.
    # The inner fingers of the left hand cross the sagittal plane in the
    # source. At the wrists the space between hands is 5 cm left of center.
    hand_side = np.where(x > -5, 1, -1)
    palm = 1-s(y,-94,-83)
    arm = (1-s(y,-77,-74)) * (1-s(z,104+palm*9,116+palm*7)) * s(z,90,96)
    arm *= np.maximum(palm, s(abs(x),7,12))
    tail = s(y,0,128)
    head = (1-s(y,-113,-84))*s(z,121,143)
    xx = x - head*(4.4+.15*(-y-110))
    xx += arm*(hand_side*5+2.5)
    yy = y+32+np.maximum(y,0)*.23+arm*np.minimum(0,y+80)*.32
    zz = z-arm*(8+np.maximum(-80-y,0)*.41)-tail*32*s(y,94,134)-head*10
    # Keep the toe pads flat and bring the outer legs beneath the hip.
    xx *= 1-.20*(1-s(z,73,105))
    scale = .87
    v = np.column_stack((xx,yy,zz))*scale
    bones = {}
    weights = {}
    def joint(name,parent,a,b,w):
        bones[name] = [parent,(np.array(a)*scale).tolist(),(np.array(b)*scale).tolist()]
        weights[name] = w
    # Use masks on the unposed mesh so the crease between leg and belly is preserved.
    leg = np.maximum(1-s(z,76,83),s(abs(x),9,17)*(1-s(z,89,118))*
                     s(y,-60,-45)*(1-s(y,-23,-10)))
    wing = (1-s(y,-78,-70))*(1-s(z,108,126))*s(z,87,94)*s(abs(x),8,13)
    wing = np.maximum(arm,wing)
    torso = (1-leg)*(1-wing)
    skull = (1-s(y,-116,-99))*s(z,131,146)
    jaw = (1-s(z-.095*(y+136),156.1,157.8))*(1-s(y,-124,-110))
    neck = (1-s(y,-94,-65))*s(z,114,130)
    back = s(y,-64,-25)
    base = s(y,-26,7)
    joint('root','',[0,0,0],[0,-18,0],np.zeros(len(v)))
    joint('pelvis','root',[0,0,106],[0,-21,114],torso*back*(1-base))
    joint('chest','pelvis',[0,-21,114],[0,-51,125],torso*(1-back)*(1-neck))
    joint('neck','chest',[0,-51,125],[0,-77,149],torso*neck*(1-skull))
    joint('head','neck',[0,-77,149],[0,-115,155],torso*skull*(1-jaw))
    joint('jaw','head',[0,-84,150],[0,-112,142],torso*skull*jaw)
    chain = [(17,104),(46,97),(78,91),(110,90),(142,94),(179,100),(214,108)]
    for i, ((a,za),(b,zb)) in enumerate(zip(chain,chain[1:])):
        influence = base if not i else s(yy,a-14,a+14)
        if i<5: influence *= 1-s(yy,b-14,b+14)
        joint('tail%d'%(i+1),'pelvis' if i==0 else 'tail%d'%i,[0,a,za],[0,b,zb],torso*influence)
    for side,sign,knee,ankle,toe in [('L',1,(-13,65),(11,41),(-2,11)),('R',-1,(-12,63),(3,40),(-14,11))]:
        tag = '_'+side
        lat = 16*sign
        points = [[lat,0,106],[lat,*knee],[lat,*ankle],[lat,*toe],[lat,toe[0]-20,3]]
        a = s(z-.13*(yy-knee[0]),knee[1]-10,knee[1]+10)
        b = s(z+.06*(yy-ankle[0]),ankle[1]-7,ankle[1]+8)
        c = s(z+.13*(yy-toe[0]),12,20)
        seg = leg*(x*sign>0)
        last = 'pelvis'
        for i,(k,w) in enumerate(zip(['thigh','shin','hock','foot'],[a,(1-a)*b,(1-b)*c,1-c])):
            joint(k+tag,last,points[i],points[i+1],seg*w)
            last = k+tag
        armw = wing*(hand_side==sign)
        elbow = s(yy,-59,-48)*s(zz,91,104)
        joint('arm'+tag,'chest',[sign*14,-48,122],[sign*20,-50,93],armw*elbow)
        joint('claw'+tag,'arm'+tag,[sign*20,-50,93],[sign*11,-86,84],armw*(1-elbow))
    w = np.stack(list(weights.values()),axis=1)
    # Diffuse across shared edges, including UV seams, never across the jaw gap.
    _,ids = np.unique(np.round(v,4),axis=0,return_inverse=True)
    i = ids[triangles.ravel()]
    j = ids[triangles[:,[1,2,0]].ravel()]
    counts = np.bincount(i,minlength=len(v))[ids,None]
    seed = w.copy()
    for _ in range(4):
        sums = np.zeros_like(w)
        np.add.at(sums,i,w[triangles[:,[1,2,0]].ravel()])
        w = .34*seed+.66*sums[ids]/np.maximum(1,counts)
    np.put_along_axis(w,w.argsort(axis=1)[:,:-4],0,axis=1)
    w[w<.004] = 0
    assert w.sum(1).min()>.1
    w /= w.sum(1)[:,None]
    assert np.all(w.sum(0)[1:]>0)
    return v,bones,w

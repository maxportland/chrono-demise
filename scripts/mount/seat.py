"""A supported horse-style mount. Coordinates are centimetres in Blender space.
Play the same holds in reverse when getting down. Both boots, the horn and the
far hand have explicit contact windows, independent of the camera.
"""
from motion import *
from math import atan2,acos
from functools import lru_cache

def step(u,a,b):return ease((u-a)/(b-a))

def crouch(u):
    # The saddle follows the pelvis. Feet stay at their original ground contacts.
    return 80.*step(u,.015,.215)*(1-step(u,.832,1.))

def rex_pose(u):
    z=crouch(u)
    f=z/80
    P={k:p.copy() for k,p in base.items()}
    D={k:I for k in base}
    P['pelvis']=base['pelvis']-A(0,0,z)
    D['neck']=rx(-.145*f)
    D['head']=rx(.072*f)@rz(.08*sin(f*pi))
    for i in range(5):
        D['tail%02d'%(i+1)]=rx(f*(.058+.04*i))@rz(.035*f*sin(.7*i))
    for tag in ('_L','_R'):
        D['arm'+tag]=rx(-.30*f)
        D['claw'+tag]=rx(-.39*f)
        thigh,shin,hock,foot=[k+tag for k in ('thigh','shin','hock','foot')]
        hip,knee,ankle,toe=[base[k] for k in (thigh,shin,hock,foot)]
        hip2=hip-A(0,0,z)
        D[hock]=rx(-.42*f)
        heel=toe-D[hock]@(toe-ankle)
        knee2=solve(hip2,heel,length(knee-hip),length(ankle-knee),A(0,-1,0))
        for k,v,v2 in [(thigh,knee-hip,knee2-hip2),(shin,ankle-knee,heel-knee2)]:
            D[k]=basis(v2,A(1,0,0))@basis(v,A(1,0,0)).T
    for k,(par,*_) in rex.items():
        if par and k!='pelvis':P[k]=P[par]+D[par]@(base[k]-base[par])
    return P,D

def IK(P,D,names,end,pole,rotation):
    a,b,c=names
    par=bones[a][0]
    P[a]=P[par]+D[par]@(bind[a]-bind[par])
    L=length(bind[b]-bind[a]);M=length(bind[c]-bind[b])
    axis=end-P[a]
    reach=min(L+M-.08,max(abs(L-M)+1,length(axis)))
    P[c]=P[a]+unit(axis)*reach
    P[b]=solve(P[a],P[c],L,M,pole)
    D[c]=rotation
    return float(length(end-P[c]))

def rig(u,side):
    P,D=rex_pose(u)
    start,idle=motion('Idle',0)
    seated,ride=body('Idle',0.)
    z=crouch(u)
    # Hip and spine. Lower the centre of mass over the support boot before
    # pressing into the iron, hinge forward while the trailing leg clears.
    x,y,h,hip,twist,lean,bank=spline(u,
        (0,146,-32,122.5,0,0,.105,0),
        (.065,133,-34,117,-.57,-.72,.14,-.04),
        (.138,108,-35,118,-1.02,-1.13,.22,-.09),
        (.215,91,-32,122,-1.29,-1.19,.39,-.13),
        (.287,94,-26,124,-1.22,-1.22,.46,-.18),
        (.37,91,-29,118,-1.13,-1.15,.49,-.2),
        (.403,87,-29,112,-1.08,-1.08,.51,-.18),
        (.455,74,-32,144,-.93,-.99,.56,-.23),
        (.515,54,-34,190,-.68,-.79,.67,-.18),
        (.56,43,-37,201,-.45,-.54,.76,-.14),
        (.625,25,-39,202,-.19,-.28,.83,-.075),
        (.68,9,-38,199,.03,-.07,.78,-.025),
        (.746,2,-35,190,.025,.015,.57,.018),
        (.795,1.55,-34,178,0,.015,.34,.009),
        (.832,1.55,-33.9,174.93,0,.009,.247,0),
        (1,1.55,-33.9,174.93,0,.009,.247,0))
    saddle=step(u,.735,.85)
    offset=1.55*step(u,.01,.22)
    P['pilot']=lerp(A(side*x+(1-side)*offset,y,h),seated['pilot']-A(0,0,z),saddle)
    reach=step(u,.09,.205)*(1-step(u,.395,.493))
    rise=step(u,.445,.545)*(1-step(u,.61,.756))
    twist-=.30*reach
    lean+=.147*reach+.237*rise
    bank-=.098*reach
    D['pilot']=rz(hip*side)@rx(.23*lean)
    D['pilot_mid']=ry(bank*side)@rz((.35*hip+.65*twist)*side)@rx(.76*lean)
    D['pilot_torso']=ry(bank*side)@rz(twist*side)@rx(lean)
    D['pilot_neck']=rz(twist*side)@rx(lean*.62)
    D['pilot_helm']=rz(side*(twist-.21*sin(pi*u)))@rx(.03+.45*lean)
    for k in ('pilot','pilot_mid','pilot_torso','pilot_neck','pilot_helm'):
        D[k]=turn(turn(idle[k],D[k],step(u,0,.045)),ride[k],saddle)
        if k!='pilot':
            par=bones[k][0]; P[k]=P[par]+D[par]@(bind[k]-bind[par])
    errs={}
    for s,tag in ((1,'_L'),(-1,'_R')):
        near=s==side
        # One short step toward the shoulder and a second step to the side.
        stance=A(146*side+17*s,-28+5*s,19.27)
        ground=A(105*side,-50. if near else -9.,19.27)
        f=step(u,.0,.117) if near else step(u,.105,.218)
        target=lerp(stance,ground,f)+A(0,0,10*sin(pi*f))
        stirrup=seated['pilot_boot'+tag]-A(0,0,z)
        toe=turn(idle['pilot_boot'+tag],rz(-1.09*side),f)
        if near:
            # Lift up outside the tread. Slide the toe forward, then lock it.
            v=step(u,.237,.392)
            target=lerp(target,stirrup,v)+A(side*10*sin(pi*v),30*sin(pi*v),30*sin(pi*v))
            toe=turn(toe,ride['pilot_boot'+tag],v)@rx(-.16*sin(pi*v))
            guide=lerp(A(-.87*side,-.58,0),A(.72*s,-1,.11),step(u,.224,.358))
        else:
            # The far boot sweeps around the cantle. Carry the toe above the
            # seat until the calf is clear, then turn forward and find the iron.
            v=step(u,.408,.808)
            if u>.408:
                a,b,c=spline(u,(.408,105,-9,19.27),(.434,105,-7,28),(.477,104,7,71),
                    (.519,106,22,127),(.561,91,42,180),(.60,58,61,212),
                    (.643,4,69,219),(.681,-51,51,209),(.719,-78,11,167),
                    (.761,-61,-28,118),(.795,-56,-46,102),(.808,-55.45,-52,98))
                target=A(1.55*(1-side)*step(u,.42,.7)+side*a,b,c)
                if u>=.808:target=stirrup
            toe=turn(toe,ride['pilot_boot'+tag],v)@rx(.94*sin(pi*v)**2)
            guide=spline(u,(0,-.84,-.46,.0),(.41,-.64,-.35,.02),
                    (.48,.5,-.58,.25),(.54,.98,-.13,-.22),(.594,.55,-.1,-.89),
                    (.643,-.29,-.18,-1.0),(.69,-1,-.3,-.37),(.765,-.72,-1.,.11),(1,-.72,-1,.11))
            guide[0]*=side
        guide=lerp(A(.12*s,-1,.11),guide,step(u,.013,.162))
        names=['pilot_'+k+tag for k in ('thigh','calf','boot')]
        errs[names[-1]]=IK(P,D,names,target,guide,toe)
        # Wrist to palm offset is measured at the gripping fingers.
        wrist='pilot_wrist'+tag
        openhand=idle[wrist]
        restHand=P['pilot']+rz(twist*side)@A(s*43.,-7.+s*3.,-3.5)
        grip=seated[wrist]-A(0,0,z)
        if near:
            close=step(u,.076,.224)
            release=step(u,.778,.855)
            horn=A(1.55+4.15*side,-74.,273.8-z)
            curl=rz(-1.03*side)@rx(-1.47+.73*rise)
            hold=horn-curl@A(-3.15*s,-3.,-12.8)
            point=lerp(lerp(restHand,hold,close)+A(3*side,-13,18)*sin(pi*close),grip,release)
            rot=turn(turn(openhand,curl,close),ride[wrist],release)
        else:
            close=step(u,.111,.268)
            release=step(u,.421,.594)
            hold=A(1.55+side*24,-6.,256.-z)
            brace=rz(-1.15*side)@rx(-.12)
            point=lerp(lerp(restHand,hold,close)+A(4*side,11,14)*sin(pi*close),grip,release)
            point+=A(4*side,-14,28)*sin(pi*release)
            rot=turn(turn(openhand,brace,close),ride[wrist],release)
        guide=lerp(rz(twist*side)@A(.55*s,1,-.36),A(.76*s,1,-.36),step(u,.48,.75))
        errs[wrist]=IK(P,D,['pilot_'+k+tag for k in ('arm','fore','wrist')],point,guide,rot)
        digit='pilot_digits'+tag
        D[digit]=rot@ry(s*(.36+.26*close*(1-release)+.02*release))
        P[digit]=P[wrist]+rot@(bind[digit]-bind[wrist])
    return P,D,errs

# Preserve the natural roll through full extension. Parallel transport avoids
# a pole flip as the leg crosses the centre line of the saddle.
def between(a,b):
    v=np.cross(a,b)
    x,y,z=v;K=A([0,-z,y],[z,0,-x],[-y,x,0])
    return I+K+K@K/(1+np.dot(a,b))

def spin(v,angle):
    x,y,z=v
    K=A([0,-z,y],[z,0,-x],[-y,x,0])
    return I+K*sin(angle)+K@K*(1-cos(angle))

@lru_cache(maxsize=2)
def roll(side):
    data=[rig(i/200,side)[0] for i in range(201)]
    first=motion('Idle',0)[1];last=body('Idle',0.)[1]
    shoulders={}
    for tag in ['_L','_R']:
        for k,kid in [('arm','fore'),('fore','wrist'),('thigh','calf'),('calf','boot')]:
            name='pilot_'+k+tag;end='pilot_'+kid+tag
            axis=unit(bind[end]-bind[name])
            aim=[unit(p[end]-p[name]) for p in data]
            rows=[between(first[name]@axis,aim[0])@first[name]]
            for a,b in zip(aim,aim[1:]):rows.append(between(a,b)@rows[-1])
            delta=last[name]@rows[-1].T
            angle=atan2(np.dot(aim[-1],A(delta[2,1]-delta[1,2],delta[0,2]-delta[2,0],delta[1,0]-delta[0,1])),np.trace(delta)-1)
            shoulders[name]=(rows,aim,angle,end)
    return shoulders

def mount_pose(clip,t):
    side=1 if clip.endswith('L') else -1
    u=t if clip.startswith('Board') else 1.-t
    P,D,errs=rig(u,side)
    i=round(u*200)
    for k,(rows,aim,angle,end) in roll(side).items():
        v=unit(P[end]-P[k])
        D[k]=spin(v,angle*step(u,.02,.835))@between(aim[i],v)@rows[i]
    return P,D

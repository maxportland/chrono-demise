"""Raptor motion in the Blender bind frame. Distances in cm, angles in radians.
+X is the left hip, -Y is forward and +Z is up. Keep the root fixed for UE movement.
"""
import numpy as np
from math import sin, cos, pi, acos, atan2

frames = dict(Idle=90, Walk=30, Run=18, Bite=27, HitL=12, HitR=12, Fall=30)

def rx(a):
    return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])

def ry(a):
    return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])

def rz(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])

def angle(v):
    return atan2(v[1],-v[2])

def ease(x):
    u = min(1.,max(0.,x))
    return u*u*(3-2*u)

def pulse(f, start, peak, end):
    return ease((f-start)/(peak-start))-ease((f-peak)/(end-peak))

def spline(f, *poses):
    """Hermite curve through frame,value[,slope] poses. Stop at an extremum."""
    def slope(i):
        if len(poses[i]) == 3:
            return poses[i][2]
        if not i or i == len(poses)-1:
            return 0.
        a,b = poses[i-1][:2]
        c,d = poses[i][:2]
        e,g = poses[i+1][:2]
        l,r = (d-b)/(c-a),(g-d)/(e-c)
        return 2*l*r/(l+r) if l*r>0 else 0.
    if f <= poses[0][0]:
        return poses[0][1]
    for i in range(1,len(poses)):
        a,b = poses[i-1][:2]
        c,d = poses[i][:2]
        if f <= c:
            x = (f-a)/(c-a)
            return b+(d-b)*ease(x)+(c-a)*x*(1-x)*((1-x)*slope(i-1)-x*slope(i))
    return poses[-1][1]

def leg(bind,shift,D,targets,side,lateral,travel,clearance,rock,turn,fold):
    """Pin the loaded claw, then solve hip, knee and digitigrade hock to the toe pad.
    The right foot is sculpted longer in the source. Measure each pad separately.
    """
    tag = '_L' if side==1 else '_R'
    names = [k+tag for k in ('thigh','shin','hock','foot')]
    h,k,r,q = [bind[n] for n in names]
    toe = np.array([2.24,-13.94,-9.57] if side==1 else [-7.11,-18.78,-9.31])
    rotated = rz(turn)@rx(rock)
    target = np.array([side*lateral,travel-14,clearance])-rotated@toe
    target[0] += toe[0]
    target[2] = clearance+max(-rotated[2]@toe, -6.04*sin(-rock)+8.25*cos(rock) if side==1
                              else max(-10.48*sin(-rock)+8.52*cos(rock),15.2*sin(-rock)+2.72*cos(rock)))
    hip = bind['pelvis']+shift+D['pelvis']@(h-bind['pelvis'])
    A,B,L = [np.linalg.norm(v) for v in (k-h,r-k,q-r)]
    delta = target-hip
    V = ry(atan2(-delta[0],-delta[2]))
    m = V.T@delta
    length = np.linalg.norm(m)
    if length >= A+B+L-.15:
        raise ValueError((tag,'overextended',length,A+B+L,target,hip))
    # Bend at the hock first. Solve a two-link chain from the hip to the
    # ankle with the shin and metatarsal treated as a single diagonal.
    limit = acos(np.clip(((length-A)**2-B*B-L*L)/(2*B*L),-1,1))
    flex = 1.34 + (82-length)*.033 + .18*(fold-.72)
    beta = min(flex,limit-.042)-max(0.,.18-abs(flex-limit+.042))**2/.72
    diag2 = B*B+L*L+2*B*L*cos(beta)
    theta = angle(m)-acos(np.clip((length**2+A*A-diag2)/(2*length*A),-1,1))
    knee = A*np.array([0,sin(theta),-cos(theta)])
    shin = angle(m-knee)+atan2(L*sin(beta),B+L*cos(beta))
    for n,dest,src in zip(names,[theta,shin,shin-beta],[k-h,r-k,q-r]):
        D[n] = V@rx(dest-angle(src))
    D[names[-1]] = rotated
    targets[names[-1]] = target

def gait(u, run):
    stance,stride = (.36,204.) if run else (.60,110.)
    p = max(0.,(u-stance)/(1-stance))
    # Horizontal speed at both ends of the swing matches the ground.
    span = stance*stride
    vel = stride*(1-stance)
    travel = stride*u-.5*span
    if u>stance:
        travel = spline(p,(0,.5*span,vel),(.12,.5*span+.055*vel),(.48,-1.+11*run),
                        (.84,-.5*span-.056*vel),(1,-.5*span,vel))
    if run:
        lift = spline(p,(0,0),(.188,13.),(.37,8.2),(.56,7.9),(.79,7.4),(1,0))
    else:
        lift = spline(p,(0,0),(.255,10.),(.46,12.5),(.785,7.),(1,0))
    roll = spline(u,(0,-.045),(.072,0),(stance-.135,0),(stance,.44+.20*run),
                  (stance+.18*(1-stance),.69+.11*run),(stance+.58*(1-stance),.07),
                  (stance+.82*(1-stance),-.28-.15*run),(1,-.045))
    fold = spline(u,(0,.72),(.12,.82-.062*run),(.75*stance,.65),(stance,.596),
                  (stance+.30*(1-stance),1.035+.04*run),(stance+.60*(1-stance),1.03-.10*run),(1,.72))
    return 11.4-2.5*run+.23*lift,travel-5.,lift,roll,fold

def pose(rig,clip,t):
    b = {k:np.array(v[1],float) for k,v in rig.items()}
    D = {'root':np.eye(3)}
    targets = {}
    f = t*frames[clip]
    w = 2*pi*t
    run = int(clip=='Run')
    move = clip in ('Walk','Run')
    idle = clip=='Idle'
    bite = clip=='Bite'
    hit = {'HitL':1,'HitR':-1}.get(clip,0)
    fall = clip=='Fall'
    kick = hit or int(fall)
    recoil = abs(kick)*pulse(f,0,2.7,7.8)
    brace = abs(kick)*pulse(f,2.8,6.7,12)
    load = bite*pulse(f,0,5.7,10.6)
    reach = bite*pulse(f,5.7,12.3,24.5)
    clamp = bite*pulse(f,10,15.4,22.5)
    sway = move*sin(w-(.14 if run else .37))
    down = move*cos(2*w-(1.84 if run else 1.34))
    shift = np.array([(4.8-2.5*run)*sway+1.7*idle*sin(w)+kick*(6*recoil-2*brace)
                      -6*load+5.4*reach,
                      -1.6*move*sin(2*w-1.2)+9*load-23*reach+9*recoil-3*brace,
                      -11.-move*(1.35-.12*run)-(3.3+1.65*run)*down+1.25*idle*sin(w)
                      -13*load+1.5*reach-7*clamp-1.8*recoil-12*brace])
    # Let the ribcage counter the pelvis, the neck stabilize the gaze and the
    # muzzle lead the snap. Delays are authored in frames at 30 Hz.
    def impulse(lag):
        u = f-lag
        return abs(kick)*spline(u,(0,0),(1.1,.48),(2.4,1),(4.4,.47),(7.4,-.21),(10,.045),(12,0))
    def thrust(lag):
        return bite*spline(f-lag,(0,0),(5.5,-.32),(8,.03),(11.4,1),(14,.87),(18,.44),(22,-.08),(27,0))
    breath = idle*sin(2*w-.6)
    scan = idle*spline(f,(0,0),(9,.03),(15,.34),(28,.30),(39,.07),(52,.04),(60,-.275),(72,-.245),(85,0),(90,0))
    dip = move*sin(2*w-(.68+.38*run))
    bob = move*sin(2*w-1.57)
    twist = -(.154+.036*run)*move*cos(w-.22)
    D['pelvis'] = rz(twist+.12*load-.2*reach+kick*.17*impulse(0))@ry(-.077*sway+.09*reach+kick*.135*recoil)@rx(.059*down+.095*load-.042*reach+.1*brace)
    D['chest'] = (rz(-.103*move*sin(w-1.05)+.34*scan-.145*load+.12*reach+.32*kick*impulse(-.36))
                  @ry(.063*sway+.14*kick*impulse(.17)-.1*load+.105*clamp)
                  @rx(.10+.135*run+.075*dip+.024*breath+.255*load+.14*thrust(.18)
                      -.43*impulse(-.24)+.085*brace))
    D['neck'] = (rz(.54*scan+.054*move*sin(w-.68)+.18*load-.085*clamp+.46*kick*impulse(.46))
                 @ry(-.05*sway-.11*clamp+.16*kick*impulse(.68))
                 @rx(.14+.27*run-.107*down-.06*dip-.041*breath+.67*thrust(-.47)
                     -.12*load-.56*impulse(.45)+.06*brace))
    D['head'] = (rz(scan+.038*move*sin(w-1.28)+.10*load-.18*clamp+.60*kick*impulse(1.07))
                 @ry(-.078*idle*sin(2*w-.37)+.033*sway+.22*clamp-.065*load+.21*kick*impulse(1.3))
                 @rx(.035+.087*run+.047*bob+.043*idle*sin(3*w)+.15*thrust(.16)-.23*bite*pulse(f,3,9.8,12)
                     +.24*clamp-.51*impulse(1.0)))
    gape = bite*spline(f,(0,0),(2,.02),(6,.38),(9.5,.705),(10.4,.67),(12,0),(13.3,.068),(15.1,.018),(19.7,.075),(26,0))
    D['jaw'] = D['head']@rx(-.085+gape+.40*impulse(.78)+.13*brace+.036*idle*(1+sin(2*w))
                            +.044*move+.124*run+.036*bob)
    # The proximal tail stays firm. Increase phase lag along the six segments.
    for i in range(6):
        lag = i*.56
        flick = (.059+.022*i)*sin(w-.47*i-1.03)*move + .51*twist
        yaw = (flick-.26*scan+(.04+.028*i)*idle*sin(w-.54*i)
               -(.105+.054*i)*kick*impulse(.24+lag)+(.12+.041*i)*thrust(.42+lag)-.09*clamp)
        tilt = (.033*run+(.041+.014*i)*move*sin(2*w-.42*i+.89)
                +.027*idle*sin(2*w-.54*i)-(.154+.035*i)*thrust(lag)
                +.12*bite*pulse(f-lag,1,6,11)-(.15+.028*i)*impulse(lag)+.087*brace)
        D['tail%d'%(i+1)] = rz(yaw)@ry(-.05*sway)@rx(tilt)
    for side,tag in [(1,'_L'),(-1,'_R')]:
        u = (t+(0 if side==1 else .5))%1
        arm = (.20+.10*run)*move*cos(2*pi*u-.61)
        wrist = (.14+.08*run)*move*cos(2*pi*u-1.28)
        delay = .2 if side==1 else 1.42
        rake = bite*pulse(f,5+delay,11+delay,18.5+delay)
        follow = bite*pulse(f,6+delay,12+delay,20.5+delay)
        D['arm'+tag] = (D['chest']@rx(-.29+arm+.07*bob+.055*breath-.7*rake+.21*clamp
                              +(.31+.25*side*kick)*impulse(.72+delay*.4))
                        @ry(-side*(.077+.39*rake+.48*impulse(.34+delay*.45)+.04*dip)))
        D['claw'+tag] = (D['chest']@rx(.33+wrist-.074*bob-.77*follow+.24*clamp+.39*impulse(1.13+delay*.6))
                         @ry(-side*(.23*follow+.44*impulse(1.35)))@rz(side*(.23-.22*follow+.13*brace)))
        lat,y,z,pitch,fold = 12.,-5-side*5,0.,0.,.72
        if move:
            lat,y,z,pitch,fold = gait(u,run)
        if bite:
            if side==1:
                y -= 28*(ease((f-5.6)/6.1)-ease((f-18)/7.6))
                swing = pulse(f,5.3,8.5,11.8)
                z += 14*swing+8*pulse(f,17.6,21.5,25.8)
                pitch += .4*pulse(f,4,6.8,10)-.23*pulse(f,8.6,10.5,12)
                fold += .28*swing
            else:
                pitch += .54*pulse(f,6,12,19)
        if kick:
            if side==kick:
                step = pulse(f,1,3.4,6.2)
                y += 19*pulse(f,1.6,5.8,12)
                z += 8*step
                lat += 7*pulse(f,1,5.6,12)
                pitch += .44*step
            else:
                pitch = -.17*pulse(f,0,3,6)
        leg(b,shift,D,targets,side,lat,y,z,pitch,side*.078,fold)
    if fall: collapse(f,shift,D,targets,b)
    return shift,D,targets

def blend_rotation(a,b,t):
    if t<=0: return a
    if t>=1: return b
    m = a.T@b
    theta = acos(np.clip((np.trace(m)-1)/2,-1,1))
    if theta<1e-6: return a
    axis = (m-m.T)/(2*sin(theta))
    return a@(np.eye(3)+sin(theta*t)*axis+(1-cos(theta*t))*axis@axis)

def collapse(f,shift,D,targets,b):
    """One failed catch step, knees fold, body rolls onto the right flank.
    The arm gives way under the shoulder. The head and tail arrive last.
    """
    if f<=4: return
    targets.clear()
    roll = spline(f,(4,0),(8,-.25),(11,-.72),(15,-1.52),(17,-1.63),(21,-1.535),(26,-1.555))
    turn = spline(f,(4,0),(11,.17),(17,.27),(24,.21))
    pitch = spline(f,(4,0),(10,.21),(16,-.06),(20,.04),(26,0))
    s = ease((f-4)/4)
    shift[:] = (1-s)*shift+s*np.array([spline(f,(4,1),(9,-14),(15,-42),(19,-48),(23,-47)),
                    spline(f,(4,7),(11,-6),(17,-14),(24,-13)),
                    spline(f,(4,81),(8,63),(12,42),(15,19.25),(17.3,21.55),(20.2,19.4),(22.6,20.0),(26,19.55))-92.22])
    def setbone(k,m,mix=s):
        D[k] = blend_rotation(D[k],m,mix)
    setbone('pelvis',rz(turn)@ry(roll)@rx(pitch))
    def part(tilt,bend,worldpitch=0):
        return rz(turn)@rx(worldpitch)@ry(tilt)@rx(bend)
    setbone('chest',part(roll-.16*pulse(f,6,12,18),.32-.3*ease((f-9)/10),.11*pulse(f,7,13,18)))
    setbone('neck',part(roll+.33*pulse(f,7,14,19),.26+.54*pulse(f,7,12,19),.27*ease((f-13)/5)-.10*pulse(f,18,20,24)))
    setbone('head',part(roll+.41*pulse(f,8,14,19),.17+.32*pulse(f,10,14,20),.22*ease((f-14)/5)-.14*pulse(f,18,20,25)))
    setbone('jaw',D['head']@rx(.33-.29*ease((f-11)/8)))
    for side,tag in [(1,'_L'),(-1,'_R')]:
        # The lower leg folds, the upper leg kicks once before going limp.
        upper = side==1
        fold = pulse(f,4,10+(1 if upper else 0),17)
        kick = pulse(f,10,16,24) if upper else 0.
        angles = (-.4-.35*fold+.42*kick+.19*side, .17+.62*fold-.28*kick+.18*side,
                   -.24-.40*fold+.51*kick+.08*side, .33+.39*fold+.51*kick)
        # Stay on the trailing toes as the hips begin to fall away.
        if f<14:
            if upper:
                leg(b,shift,D,{},1,17.+8*ease((f-6)/4),8.,7*pulse(f,3,4,7)+.24*pulse(f,6,7.3,8.5),.38*pulse(f,3,4,7),.05,.78)
            else:
                leg(b,shift,D,{},-1,11.-22*ease((f-5)/7),1.-4*ease((f-7)/6),0.,-.13*pulse(f,3,4,6)+.29*ease((f-6)/6),-.09,.78)
        release = ease((f-(6 if upper else 9))/(8 if upper else 5))
        for joint,a in zip(('thigh','shin','hock','foot'),angles):
            tilt = roll-.24*fold-.20*kick if upper else roll-.19*fold-.111*ease((f-9)/5)-.046*pulse(f,17,21.4,26)
            setbone(joint+tag,part(tilt,a),release)
        if upper:
            # Let the far foot fall under its own weight after the hip bounces.
            for i,joint in enumerate(('thigh','shin','hock','foot')):
                settle = spline(f-.52*i,(16,0),(22,.355),(23.7,.282),(26.5,.342),(28,.339))
                D[joint+tag] = ry(settle)@D[joint+tag]
        # Roll the folded leg clear of the floor as the outermost claw takes weight.
        if not upper:
            correction = spline(f,(9,0),(10,.082),(11,.116),(12,.095),(13,.057),(14,.036),(15,0))
            for joint in ('thigh','shin','hock','foot'):
                D[joint+tag] = ry(-correction)@D[joint+tag]
        lift = (.24 if upper else -.3)*pulse(f,6,12,18)
        setbone('arm'+tag,part(roll+lift-.08,-.47+(.09 if not upper else -.24)*fold+.18*side))
        setbone('claw'+tag,part(roll+lift-.10,.25+(.49 if not upper else -.16)*fold+.14*side))
    for i,joint in enumerate(('arm_L','claw_L')):
        settle = spline(f-1.2*i,(13,0),(19,.618),(21,.49),(24.7,.595),(27,.59))
        D[joint] = ry(settle)@D[joint]
    for i in range(6):
        lag = i*.73
        swish = spline(f-lag,(4,0),(11,.31),(16,-.23),(21,.12),(25,0))
        lift = spline(f-lag,(4,.12),(10,.17),(16,-.163),(19,-.004),(23,-.109),(25.8,-.106))
        setbone('tail%d'%(i+1),rz(turn+swish)@rx(lift)@ry(roll*.89))

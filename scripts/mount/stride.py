"""On-foot locomotion for the shared Slick rig. Centimetres, -Y forward, +Z up.
Phase zero is left contact. Cycle distances and lengths match ABP_PulseRider.
"""
from math import sin, cos, pi, atan2
from pose import A, bind, bones, basis, length, solve, rx, ry, rz

# Heel, ball and the two facets of the rounded steel toe (local Y,Z).
SOLE = ((12.394,-19.295),(-21.97,-19.295),(-22.74,-19.07),
        (-25.4,-18.3),(-27.508,-17.52))


def curve(t, *keys):
    """Cubic interpolation with optional phase velocity and monotone segments."""
    def tangent(i):
        if len(keys[i]) == 3:
            return keys[i][2]
        if i==0 or i==len(keys)-1:
            return 0.
        a,b = keys[i-1][:2]
        c,d = keys[i][:2]
        e,f = keys[i+1][:2]
        l,r = (d-b)/(c-a), (f-d)/(e-c)
        return 2*l*r/(l+r) if l*r>0 else 0.

    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1,len(keys)):
        x,a = keys[i-1][:2]
        y,b = keys[i][:2]
        if t<=y:
            u = (t-x)/(y-x)
            return (a+(b-a)*u*u*(3-2*u) +
                    (y-x)*u*(1-u)*((1-u)*tangent(i-1)-u*tangent(i)))
    return keys[-1][1]


def roll_boot(angle):
    # Keep the active pivot still in world space. Accumulate the horizontal
    # offset at each change of contact so the rounded sole rolls without sliding.
    y,z = SOLE[0]
    pivot = y
    for ny,nz in SOLE[1:]:
        switch = atan2(nz-z, y-ny)
        if angle<=switch:
            break
        pivot += (ny-y)*cos(switch)-(nz-z)*sin(switch)
        y,z = ny,nz
    return pivot-y*cos(angle)+z*sin(angle), -z*cos(angle)-y*sin(angle)


def foot(u, side, run):
    if run:
        distance, start, support = 256., -38., .365
        roll = curve(u,(0,-.065,1.),(.065,0),(.205,0),(.298,.224),(.365,.64),
                     (.498,1.195),(.616,1.04),(.775,.23),(.918,-.18),(1,-.065,1.))
        up = curve(u,(support,0),(.423,8.),(.54,43.),(.605,45.),(.746,31.),
                   (.885,11.),(.961,3.),(1,0))
        lateral,turn = 9.4+.081*up, side*.048
    else:
        distance, start, support = 151., -46.5, .616
        roll = curve(u,(0,-.183,1.05),(.086,0),(.386,0),(.46,.048),(.505,.114),(.574,.33),
                     (.648,.79),(.688,.86),(.781,.48),(.882,-.09),
                     (.934,-.214),(1,-.183,1.05))
        up = curve(u,(support,0),(.695,4.3),(.748,6.0),(.833,3.8),
                   (.897,4.4),(.958,2.08),(1,0))
        lateral,turn = 10.5+.22*up, side*.058
    y = start + distance*u
    if u>support:
        # Sweep the heel back, pass under the hip, then retract before landing.
        sweep = ((.494,89.),(.625,63.),(.79,1.),(.932,-49.)) if run else (
                 (.685,55.),(.779,24.),(.88,-28.),(.958,-50.))
        y = curve(u,(support,start+distance*support,distance),*sweep,(1,start,distance))
    slide,height = roll_boot(roll)
    ankle = A(side*lateral,y,height+up) + rz(turn)@A(0,slide,0)
    return ankle, rz(turn)@rx(roll)


def gait(t,run):
    w = 2*pi*t
    step = t % .5
    if run:
        # Compression, drive, flight. The crest falls between toe-off and contact.
        z = curve(step,(0,123.6,-48),(.14,115.9),(.255,119.4),(.369,124.5),
                  (.43,125.6),(.5,123.6,-48))
        x,y = 2.3*sin(w+.37), -9.+.82*sin(2*w-.66)
        pitch = .357+.052*sin(2*w+.20)
    else:
        z = curve(step,(0,124.96,-29),(.091,122.7),(.225,126.9),(.30,127.88),
                  (.42,126.25),(.5,124.96,-29))
        x,y = 4.4*sin(w-.18), -6.45+.72*sin(2*w-.38)
        pitch = .202+.028*sin(2*w-.4)
    # Advance the hip of the stepping leg. The opposite shoulder leads,
    # followed by the ribcage, with less yaw reaching the stabilized helmet.
    hip = -(.107+.046*run)*cos(w+.18)
    chest = (.116+.11*run)*cos(w-.11)
    tilt = (.050+.023*run)*sin(w+.26)
    P = {'pilot':A(x,y,z)}
    D = {'pilot':rz(hip)@ry(-tilt)@rx(.09+.048*run+.023*sin(2*w-.84)),
         'pilot_mid':rz(.36*hip+.4*chest)@ry(.31*tilt)@rx(pitch-.018),
         'pilot_torso':rz(chest)@ry(.76*tilt)@rx(pitch),
         'pilot_neck':rz(.44*chest)@ry(-.12*tilt)@rx(.065+.09*run-.025*sin(2*w)),
         'pilot_helm':rz(.16*chest)@ry(.21*tilt)@rx(-.104+.092*run+.022*sin(2*w-1.42))}
    for k in ('pilot_mid','pilot_torso','pilot_neck','pilot_helm'):
        par = bones[k][0]
        P[k] = P[par]+D[par]@(bind[k]-bind[par])

    for side,tag in ((1,'_L'),(-1,'_R')):
        u = (t+(0 if side==1 else .5))%1.
        thigh,calf,boot,arm,fore,wrist,hand = [
            'pilot_'+k+tag for k in ('thigh','calf','boot','arm','fore','wrist','digits')]
        P[thigh] = P['pilot']+D['pilot']@(bind[thigh]-bind['pilot'])
        P[boot],D[boot] = foot(u,side,run)
        l,m = length(bind[calf]-bind[thigh]),length(bind[boot]-bind[calf])
        P[calf] = solve(P[thigh],P[boot],l,m,A(side*.062,-1.,.025))
        for k,end in ((thigh,calf),(calf,boot)):
            D[k] = basis(P[end]-P[k],A(side,.066,.0))@basis(bind[end]-bind[k],A(side,-.045,.03)).T

        # Swing from the shoulder with elbow flexion. The forearm and wrist
        # change direction after the upper arm, tracing an arc past the hip.
        phase = 2*pi*u
        swing = cos(phase+.09)
        back = cos(phase-.18)
        if run:
            upper = .305+.737*swing
            lower = -1.125+.875*back-.072*sin(2*phase)
            spread = .313+.119*swing
            inward = -.017+.232*back
        else:
            upper = .074+.361*swing
            lower = -.381+.444*back+.03*sin(2*phase-.53)
            spread = .339+.040*swing
            inward = .084+.075*back
        P[arm] = P['pilot_torso']+D['pilot_torso']@(bind[arm]-bind['pilot_torso'])
        for k,end,pitch,abduct in ((arm,fore,upper,spread),(fore,wrist,lower,inward)):
            axis = A(side*sin(abduct),sin(pitch)*cos(abduct),-cos(pitch)*cos(abduct))
            D[k] = basis(axis,A(side,.06,0))@basis(bind[end]-bind[k],A(side,0,0)).T
            P[end] = P[k]+axis*length(bind[end]-bind[k])
        hand_pitch = lower+.18-.078*sin(phase-.26)
        D[wrist] = rz(-.13*side)@rx(hand_pitch)@ry(.10*side)
        P[hand] = P[wrist]+D[wrist]@(bind[hand]-bind[wrist])
        D[hand] = D[wrist]@ry(side*(.34+.23*run))
    return P,D

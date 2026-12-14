"""Slick, in centimetres. Positive X is Slick's left and negative Y is forward."""
from pose import *
from mathutils import Matrix
from math import acos
from pathlib import Path
import json

clips = dict(Idle=100, Walk=32, Run=22, Air=30, DropL=105, DropR=105, BoardL=111, BoardR=111)
def sat(u): return min(1.,max(0.,u))
def ease(t):
    u=sat(t)
    return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def turn(a,b,u):
    return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(),sat(u)).to_matrix())
def spline(t,*keys):
    if t>=keys[-1][0]:return A(*keys[-1][1:])
    for i in range(1,len(keys)):
        if t<=keys[i][0]:
            a,b=keys[i-1],keys[i]
            p,q=keys[max(i-2,0)],keys[min(i+1,len(keys)-1)]
            h=b[0]-a[0];u=sat((t-a[0])/h)
            a,b,p,q=[A(*x[1:]) for x in (a,b,p,q)]
            v0=(b-p)/(keys[i][0]-keys[max(i-2,0)][0])
            v1=(q-a)/(keys[min(i+1,len(keys)-1)][0]-keys[i-1][0])
            return lerp(a,b,ease(u))+u*(1-u)*h*((1-u)*v0-u*v1)

rex=json.loads((Path(__file__).resolve().parents[2]/'Source/joints.json').read_text())
base={k:A(*v[1])*.55 for k,v in rex.items()}

def motion(clip,t):
    if clip.startswith(('Drop','Board')):
        from seat import mount_pose
        return mount_pose(clip,t)
    w=t*2*pi
    air=clip=='Air'
    bP,bD=base,{k:I for k in base}
    stand=1.0
    p=sin(pi*t)**2 if air else 0.
    if clip in ('Walk','Run'):
        from stride import gait
        P,D=gait(t,clip=='Run')
        return bP|P,bD|D
    if air:
        x,y,z,lean,bank,yaw=spline(t,(0,0,-5,116,.24,0,0),(.3,0,-4,124,.27,.04,-.1),(.56,0,-3,120,.32,.01,-.13),(.82,0,-4,122,.19,-.02,-.04),(1,0,-5,113,.28,0,0))
    else:
        x,y,z,lean,bank,yaw=1.8*sin(w),-2.,122.5+.62*sin(2*w),.105+.022*sin(2*w),.021*sin(w),.026*sin(w)
    P={'pilot':A(x,y,z)}
    D={'pilot':rz(-yaw*.55)@ry(-.42*bank)@rx(.28*lean),
       'pilot_mid':rz(yaw*.28)@ry(bank*.55)@rx(.63*lean),
       'pilot_torso':rz(yaw)@ry(bank)@rx(lean),
       'pilot_neck':rz(.32*yaw)@ry(.45*bank)@rx(.28*lean-.04),
       'pilot_helm':rz((.13*sin(w) if clip=='Idle' else .24*yaw))@ry(.34*bank)@rx(-.18+.4*lean)}
    for k in ('pilot_mid','pilot_torso','pilot_neck','pilot_helm'):
        par=bones[k][0];P[k]=P[par]+D[par]@(bind[k]-bind[par])
    for s,tag in ((1,'_L'),(-1,'_R')):
        ankle=A(s*17.,s*5.+4.,19.27)
        wrist=A(s*43.,-9.+s*3,119.)
        toe=.0
        angle=-.09
        if air:
            ankle=A(s*19,6-s*24*p,21+(35+11*s)*p)
            wrist=A(s*(44+21*p),-10+s*30*p,123+(40-17*s)*p)
            toe=-.44*p
        else:wrist+=A(.6*s*sin(w),1.4*sin(w+s),.5*cos(w))
        for leg in (True,False):
            a,b,c=['pilot_'+k+tag for k in (['thigh','calf','boot'] if leg else ['arm','fore','wrist'])]
            par=bones[a][0]
            P[a]=P[par]+D[par]@(bind[a]-bind[par])
            target=ankle if leg else wrist
            l=length(bind[b]-bind[a]);m=length(bind[c]-bind[b])
            d=target-P[a]
            P[c]=P[a]+unit(d)*min(l+m-.14,max(abs(l-m)+.15,length(d)))
            hint=A(s*(.12+.6*(1-stand)),-1.,.11) if leg else A(s*(.55+.21*(1-stand)),1.,-.36)
            P[b]=solve(P[a],P[c],l,m,hint)
            for k,kid in [(a,b),(b,c)]:
                pole=A(s,-.045,.03) if leg else A(s,0,0)
                axis=A(s*(1-.25*(1-stand)),(.68 if k==a else .31)*(1-stand),.015) if leg else pole
                D[k]=basis(P[kid]-P[k],axis)@basis(bind[kid]-bind[k],pole).T
            if leg:D[c]=rz(.018*s)@rx(toe)
            else:
                D[c]=rz(-.16*s)@rx(angle)
                digit='pilot_digits'+tag
                P[digit]=P[c]+D[c]@(bind[digit]-bind[c])
                D[digit]=D[c]@ry(s*.36)
    for k,(par,*_) in bones.items():
        if k!='pilot':P[k]=P[par]+D[par]@(bind[k]-bind[par])
    return bP|P,bD|D

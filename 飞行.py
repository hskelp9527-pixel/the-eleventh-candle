"""坐标为毫米。纸蝶、焦点、星尘、镜中倒影与灯光共享同一条轨迹。"""
from math import sin, cos, pi, sqrt
from timing import KEYS
from 乐谱 import CENTRES,START
def ease(x):
    x=max(0.,min(1.,x)); return x*x*(3-2*x)
def step(f,a,b):return ease((f-a)/(b-a))
def lerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def perch(j):
    """A clear corner of each key, shared by the butterfly and its light."""
    x,y=CENTRES[j]
    return x+6.86,y-6.83,15.16
# Numbers are frame, x, y, z, wing radius, pitch, roll, yaw.
LEAD=[
 (1,-110.4,-22,88.2,5.14,-.12,-.34,-.16),(36,-109.6,-5.2,89,5.05,-.26,.21,-.08),
 (81,-106,13,80,5.05,-.06,-.22,-.11),(119,-106,10,74,5.1,-.14,.21,.21),
 (148,-102,6,68,4.7,-.32,-.23,-.2),(181,-108,-9,65,5.2,-.48,-.82,-.6),
 # Slip between the two handwritten lines. At macro scale the star is
 # barely four millimetres tall, so the guide folds its wings to pass it.
 (217,-111,-84,17,3.55,-.84,.64,-.12),(263,-101,-75.1,13.6,2.53,-.87,.39,.13),
 (316,-82.2,-73.6,12.3,1.98,-.83,.44,.12),(347,-79.1,-73.2,12.4,1.9,-.89,.05,0),
 (384,-63,-74.7,13.2,2.16,-.84,.72,-.19),(420,-39,-49,43,4.6,-.41,.52,-.6),
 (463,-35,9,70,4.5,-.42,-.33,.2),(506,-39,15,76,4.7,.12,.46,.16),
 (560,-33,16,68,4.55,-.19,-.26,.14),(611,-34,7,56,4.85,-.27,.41,-.16),
 (685,-45.5,-23,27,4.9,-.23,-.7,-.12),(731,-46,-28,37,5,-.22,.43,.28),
 (764,-47,-36.5,36,4.8,-.31,-.72,-.35),(783,-46,-41,25.8,4.14,-.31,-.63,-.6),
 (798,-52,-28,19.5,2.96,-.56,-.49,.15),(START-1,*perch(0),.02,-.9,-.1,.1),
 (START,*perch(0),0,-.9,0,0),
 (3495,130,-23,26,0,-.1,0,0),(3508,134,-26,32,2.9,-.24,.26,.12),
 (3527,143,-29,43,4.7,-.23,.57,.14),(3560,154,-23,58,5.55,-.35,-.26,-.17),
 (3590,145,-20,52.8,5.38,-.26,-.34,.03),(3600,143,-19,52.6,5.3,-.25,-.17,.05)
]
def leader(f):
    if START<=f<=3495:return (LEAD[22] if f<3495 else LEAD[23])[1:4],0.,(0,0,0)
    n=0
    while n<len(LEAD)-2 and LEAD[n+1][0]<f:n+=1
    a,b,c,d=[LEAD[max(0,min(len(LEAD)-1,k))] for k in range(n-1,n+3)]
    t=min(1.,max(0.,(f-b[0])/(c[0]-b[0])))
    def cubic(i):
        # Time-aware Hermite so a wing can hover without a jerk at the next beat.
        p=(c[i]-a[i])*(c[0]-b[0])/(c[0]-a[0])
        q=(d[i]-b[i])*(c[0]-b[0])/(d[0]-b[0])
        return b[i]+(c[i]-b[i])*t*t*(3-2*t)+t*(1-t)*(p*(1-t)-q*t)
    x,y,z,r,rx,ry,rz=map(cubic,range(1,8))
    # Follow the foil row parallel to the face of the card, including the
    # perspective shift due to the hovering distance above the paper.
    track=step(f,257,278)*(1-step(f,389,409))
    z+=track*((9.94-(y+70.08)*.83)-z)
    z+=4.8*step(f,377,395)*(1.-step(f,396,421))
    drift=.68-.47*step(f,210,255)*(1-step(f,383,415))
    return (x,y,z+drift*sin(f*.163)*min(1.,r/3)),max(r,0.),(rx,ry+.115*sin(f*.17),rz)
# Pairwise separation solved for the whole flight. The two sinusoidal
# displacements vanish at both endpoints and preserve the ignition time.
LANES=(
    (0,)*6,(0,)*6,
    (1.52,-.62,3.23,-1.55,.72,-.51),(.89,-2.99,.03,.29,.84,-.63),
    (2.13,-.23,-.01,-2.06,.81,-.36),(-.03,3.28,3.17,-.52,1.16,0.),
    (-4.25,1.09,2.91,-2.55,4.77,3.66),(-.64,-2.64,1.03,-.24,-5.33,-1.88),
    (-1.55,-5.64,-4.88,-1.29,1.55,-1.26),(-1.07,8.44,-.1,-.16,-1.68,-1.58))
def convoy(f,j):
    _,_,_,_,take,end,_=KEYS[j]
    dx=(-1 if j%2==0 else 1)*[6.35,9.45,10.55,9.45,6.35][j//2]
    dy=-9.75+(j//2)*4.87
    u=min(1.,max(0.,(f-take)/(end-take))); a=1.-u
    # First fly towards the audience, then circle the rim; keep clear of the standing doll.
    x0,y0,z0=perch(j)
    lanes=(28.18,45.11,32.34,54.82,58.6,63.78,89.8,73.82,98.63,106.71)
    x=x0*a*a+2*a*u*lanes[j]+u*u*(130+dx)
    y=y0*a*a-2*a*u*(58+21*cos(j*1.65))+u*u*(-23+dy)
    z=z0*a*a+2*a*u*(95+20*sin(1.87*j))+u*u*23.33
    arc=sin(u*pi)
    x+=5*arc*cos(u*9+j*1.7);z+=6*arc*sin(u*10+j*1.4)
    # The final pair must clear the stepping glove and the falling visor
    # before the convoy turns towards the plate.
    dt=f-take
    if j==8:
        dip=step(dt,0,14)*(1.-step(dt,18,75))
        x-=6.*dip; y-=10.*dip
    if j==9:
        y-=13.5*step(dt,0,25)*(1.-step(dt,35,106))
    x1,y1,z1,x2,y2,z2=LANES[j]
    arc2=sin(2*pi*u)
    x+=x1*arc+x2*arc2; y+=y1*arc+y2*arc2; z+=z1*arc+z2*arc2
    # One staggered wave. The first pair dive under the visor. The other
    # wings fold to points of light before crossing the birthday cake.
    def dip(a,b,c,d):
        return step(f,a,b)*(1.-step(f,c,d))
    if j==0:
        x+=9.*dip(2184,2228,2242,2288)
        z-=23.*dip(2254,2315,2324,2364)
    elif j==1:
        z-=22.*dip(2291,2347,2357,2391)
        y-=7.*dip(2272,2334,2350,2391)
    elif j==3:
        z-=10.*dip(2374,2415,2425,2445)
        y-=8.*dip(2357,2409,2425,2445)
    elif j==6:
        # The eighth key is directly under the doll's left temple.
        # Bank away as the wing opens, rejoin the arc after the jump.
        x-=6.5*dip(2299,2320,2356,2395)
        y-=3.*dip(2299,2320,2356,2395)
    elif j==9:
        y-=7.*dip(2411,2473,2526,2607)
    r=step(f,take,take+14)*(1-step(f,end-30,end-2))*(4.05+.34*sin(u*7+j))
    # At most three fully developed silhouettes at once. The ember remains
    # on the same physical path until it touches the wick.
    linger=100 if j<2 else 64
    r*=1.-.857*step(f,take+linger-35,take+linger)
    return (x,y,z),r,(-.27+.26*sin(u*16+j),.98-1.25*u+.32*sin(u*13+j),.45*cos(u*9+j))
def install(ns):
    from 金蝶 import make
    ns['col']('06 · 金蝶引路')
    obj,rot,loc,sz=map(ns.get,('obj','rot','loc','sz'))
    for i in range(11):
        o=obj('折光蝶 %02d'%i)
        if i==0:
            frames=sorted(set(range(1,START+1,2))|{START,3495,3600}|set(range(3495,3601,2)))
        else:
            a,b=KEYS[i-1][4:6]
            frames=sorted({1,a,b,3600}|set(range(a,b,2)))
        make(ns,o,i)
        for f in frames:
            p,r,ang=leader(f) if not i else convoy(f,i-1)
            loc(o,f,p);rot(o,f,ang);sz(o,f,max(.000001,r))


"""星愿版动作。以真实鞋底、掌形和骨架锚点约束每一帧，无帧间状态。"""
from math import sin,cos,atan2,asin,pi
import numpy as np
from timing import KEYS
from 乐谱 import NOTES,CENTRES,FIRST,height
from bisect import bisect_right

def smooth(a,b,f):
    t=min(1.,max(0.,(f-a)/(b-a)))
    return t*t*(3.-2.*t)
def span(f,a,b,c,d):
    return smooth(a,b,f)*(1.-smooth(c,d,f))
def mix(a,b,q):
    return a+(b-a)*q
def norm(x):return np.linalg.norm(x)
def unit(x):return x/max(1.e-10,norm(x))
def rz(t):
    a,b=cos(t),sin(t)
    return np.array([[a,-b,0.],[b,a,0.],[0.,0.,1.]])
def rx(t):
    a,b=cos(t),sin(t)
    return np.array([[1.,0.,0.],[0.,a,-b],[0.,b,a]])
def ry(t):
    a,b=cos(t),sin(t)
    return np.array([[a,0.,b],[0.,1.,0.],[-b,0.,a]])
def rigid(m,ids,pivot,rot,pos):
    base=m[pivot,:3,3].copy()
    adjust=rot@np.linalg.inv(m[pivot,:3,:3])
    m[ids,:3,3]=(m[ids,:3,3]-base)@adjust.T+pos
    m[ids,:3,:3]=adjust@m[ids,:3,:3]


BEAT_FRAMES=tuple(t for t,_,_ in NOTES)
TAKEOFF=BEAT_FRAMES[0]-26
def departure(i):
    if i<0:return TAKEOFF
    gap=BEAT_FRAMES[i+1]-BEAT_FRAMES[i]
    return BEAT_FRAMES[i]+(6 if gap<=20 else 10 if gap<=45 else gap-40)

def footpath(f):
    """25 次落脚在同一时基上。返回双脚中心 XY、鞋底高度、腾空量、预蹲量和跳跃方向。"""
    i=bisect_right(BEAT_FRAMES,f)-1
    if i<0:
        p=(-76.,-19.)
        depart=TAKEOFF
        z=initial=14.
        load=span(f,TAKEOFF-10,TAKEOFF-3,TAKEOFF,TAKEOFF+5)
    else:
        begin,_,j=NOTES[i]
        p=CENTRES[j]
        z=height(j,f)
        # The key supports the whole doll until the push-off. A repeated
        # pitch has a full vertical hop even though both XY anchors coincide.
        load=span(f,begin,begin+4,begin+4,begin+10)
        if i==len(NOTES)-1:
            return (*p,z,0.,load,0.,0.)
        gap=BEAT_FRAMES[i+1]-begin
        depart=departure(i)
        initial=height(j,depart)
        if gap>45:load+=.82*span(f,depart-10,depart-3,depart,depart+5)
    hit,_,k=NOTES[i+1]
    dest=CENTRES[k]
    dx,dy=dest[0]-p[0],dest[1]-p[1]
    length=(dx*dx+dy*dy)**.5
    vx,vy=dx/max(1.,length),dy/max(1.,length)
    if f<=depart:
        anticipate=smooth(depart-6,depart,f)
        return (*p,z,0.,load,vx*anticipate,vy*anticipate)
    t=(f-depart)/(hit-depart)
    u=t*(.65+.35*t*(3.-2.*t))
    air=4.*t*(1.-t)
    # Leave at the moving cap height; approach at the next cap's rest height.
    # Taller and longer arcs accompany the wide lateral leaps across the board.
    duration=hit-depart
    apex=7.4 if not length else 7.7+.098*length+.17*duration
    if duration>32:apex+=3.
    z=mix(initial,height(k,hit),t)+apex*air
    turn=1.-smooth(.56,1.,t)
    return (p[0]+dx*u,p[1]+dy*u,z,air,load,vx*turn,vy*turn)

def gesture(f):
    """脚钉在弹簧的升降面上。视线先行、骨盆后随，脚尖先于着地收回。"""
    i=bisect_right(BEAT_FRAMES,f)-1
    if i==len(NOTES)-1:return 0.,0.,0.,0.
    hit,_,k=NOTES[i+1]
    depart=departure(i)
    p=(-76.,-19.) if i<0 else CENTRES[NOTES[i][2]]
    dx,dy=np.subtract(CENTRES[k],p)
    side=dx/np.hypot(dx,dy) if dx else (-1. if (i&1) else 1.)*.64
    t=max(0.,(f-depart)/(hit-depart))
    gaze=side*smooth(depart-6,depart+3,f)*(1.-smooth(.59,1.,t))
    # Exchange the leading paw and the raised boot while passing the apex.
    arc=sin(pi*t)
    step=side*arc*(.97-.3*cos(pi*t))
    return gaze,step,arc,sin(2.*pi*t)

class Contact:
    def __init__(self,meta,verts,static,md,anim):
        self.id={v[0]:j for j,v in enumerate(meta)}
        def parent(p):return np.array([j for j,v in enumerate(meta) if v[-1]==p])
        self.head=parent('Head')
        self.body=parent('Body')
        self.boot=[parent(p) for p in ('Boot.L','Boot.R')]
        self.arms=[self.id['手套'],self.id['手套.001']]
        self.shins=[self.id['靴筒延展'],self.id['靴筒延展.001']]
        self.hd=self.id['云头 • 双峰']
        self.bd=self.id['小软甲']
        self.tag=self.id['11 • 唯一光条']
        self.tokens=[self.id['信使 '+x[0]] for x in KEYS]
        self.caps=[self.id['键顶'+('.%03d'%j if j else '')] for j in range(10)]
        self.q=self.id['Q']
        self.home=np.array([5.88,-14.36,-6.41])
        base=static[self.id['键床']]
        base[1,1]=1.205
        base[1,3]=-12.85
        for j,v in enumerate(meta):
            if v[0].startswith(('灯绳','接头','串灯')):static[j,1,3]+=7.4
        tags=verts[:,6].astype(int)
        self.hand=verts[tags==self.arms[0],:3].astype(float)
        self.handLength=np.ptp(self.hand[:,2])
        self.tread=[]
        for ids in self.boot:
            hh=np.linalg.inv(static[ids[0]])
            self.tread.append(np.concatenate([(verts[tags==i,:3]@(hh@static[i])[:3,:3].T+(hh@static[i])[:3,3]) for i in ids]))
        self.plate=self.id.get('声纹键')
        self.shine=self.id.get('语音波形.002')
        self.candleScale=6.40/np.ptp(verts[tags==self.tag,0])

    def apply(self,f,m):
        head=m[self.hd].copy()
        body=m[self.bd].copy()
        chest=body[:3,3].astype(float)
        face=head[:3,:3]
        yaw=atan2(body[1,0],body[0,0])
        nod=atan2(face[2,1],face[2,2])
        roll=-asin(min(1.,max(-1.,float(face[2,0]))))
        headyaw=atan2(face[1,0],face[0,0])
        for i in self.shins:
            # No extensible neck or extra limbs. Keep the spare bones in
            # place for editing the source rig, hidden with a subpixel scale.
            m[i,:3,:3]=np.eye(3)*1.e-6
            m[i,:3,3]=chest
        for j,(_,world,hit,pitch,lift,lit,out) in enumerate(KEYS):
            if FIRST[j]<=f<=lift+34:
                p=m[self.tokens[j],:3,3]
                p[:]+=(1.-smooth(lift,lift+34,f))*np.array([1.86,-1.83,.36])
                p[2]+=height(j,f)-14.
        open0=span(f,415,479,582,664)
        lean=span(f,1676,1800,2041,2158)
        rear=span(f,1763,1797,2042,2066)
        touch=span(f,1880,1981,2002,2039)
        count=span(f,2434,2465,2640,2696)
        spoon=span(f,2690,2736,2798,2846)
        wish=span(f,2830,2882,3000,3050)
        joy=span(f,3056,3090,3130,3180)
        blow=span(f,3185,3224,3250,3285)
        jump=span(f,3334,3371,3381,3413)
        press=span(f,3333,3373,3380,3414)
        wave=smooth(3542,3565,f)
        floor=0.
        air=0.
        stride=0.
        squat=0.
        musical=780<=f<=1676
        bank=pitch=0.
        if f<681:
            # The whole character comes through the glass. The paws follow
            # two short outward pulls; no individual limb is stretched to
            # span the depth of the display.
            yaw=.23*yaw+.08*sin(.033*f)
            yaw=mix(yaw,.05,smooth(650,680,f))
            headyaw=mix(yaw+.075*sin(.02*f),.05+.14*sin(.038*f),smooth(650,680,f))
            floor=max(14.,chest[2]-12.1)
            floor+=1.4*open0*sin(.063*f)
            stride=1.13*open0*sin(.18*f)
            if 605<=f<=646:chest[1]=mix(14.95,-1.,smooth(605,646,f))
        elif f<780:
            floor=m[self.q,2,3]+3.5
            squat=span(f,680,688,694,717)
            yaw=-.18*smooth(721,777,f)+.05
            headyaw=yaw+.14*sin(.038*f)*(1.-smooth(754,779,f))+.037*sin(.062*f)*smooth(754,779,f)
        elif musical:
            x,y,floor,air,squat,vx,vy=footpath(f)
            chest[:2]=[x,y]
            gaze,step,arc,phase=gesture(f)
            yaw=-.13*(1.-smooth(780,TAKEOFF,f))+.55*step
            headyaw=.68*gaze+.135*step+.037*sin(.062*f)
            nod=.092+.235*squat-.31*phase-.116*air-.077*vy
            roll=.19*step+.075*gaze*phase-.07*squat*gaze
            bank=.16*step+.045*vx*phase
            pitch=.15*squat-.11*phase-.09*vy*air
            stride=1.94*step
        elif f<=2160:
            # The last landing settles before stepping back onto the low deck.
            floor=mix(height(9,f),5.,rear)+3.0*sin(pi*lean)**2
            chest[0]=CENTRES[-1][0]-1.52*lean
            chest[1]=CENTRES[-1][1]+16.55*lean
            yaw=mix(.07*lean*sin(.025*f),.13,smooth(2130,2160,f))
            headyaw=mix(.037*sin(.062*f),yaw+.12*sin(.021*f),lean)
            headyaw+=.143*span(f,1820,1883,1891,1941)-.053*touch
            headyaw=mix(headyaw,.13+.053*sin(.029*f),smooth(2130,2160,f))
            nod=.145
            roll=.06*lean*sin(.023*f)
        elif f<2356:
            floor=14.
        elif f<3326:
            k=span(f,2355,2410,3265,3325)
            if f<=2412:
                t=(f-2355)/57
                floor=14.*(1.-t)+54.*t*(1.-t)
            elif f>=3265:
                t=(f-3265)/60
                floor=14.*t+74.*t*(1.-t)
            else:floor=0.
            squat=.62*span(f,3254,3262,3263,3271)+.33*span(f,2410,2416,2418,2426)
            headyaw=mix(headyaw,.06*sin(.05*f),smooth(3308,3325,f))
            chest[0]+=6.8*span(f,2355,2412,2418,2482)+5.3*span(f,2700,2750,2812,2867)+8.1*span(f,3200,3265,3266,3325)
            chest[1]=mix(chest[1],13.45-2.1*min(1.,abs(chest[0]-130.)/21.)**2,k)
            stride=1.2*span(f,2412,2430,2615,2655)*sin(f*.32)
            air=span(f,2355,2382,2383,2412)+span(f,3265,3287,3307,3325)
        else:
            floor=14.+14.6*jump
            chest[:2]=[85.5+5.6*jump,.18*jump]
            yaw=.58*span(f,3325,3362,3384,3416)
            headyaw=yaw+.28*press+.06*sin(.05*f)
            stride=-1.15*jump
        # Soft knees. The belly is attached to the upper boot surfaces even
        # at full stride; neither sole can rise in front of the chest logo.
        chest[2]=floor+10.92-.72*squat+.17*sin(.16*f)+.31*abs(stride)
        if musical:chest[2]+=1.29*arc+.64*abs(step)
        chest[2]+=.28*joy-.31*blow+.26*wish
        rn=rz(yaw)
        bodyRot=rn@ry(bank)@rx(.055*nod+.15*lean+pitch)
        rigid(m,self.body,self.bd,bodyRot,chest)
        if not musical:
            nod=max(-.21,min(.265,.63*nod))
            roll=max(-.075,min(.075,.46*roll))
        nod=mix(nod,.86+.054*sin(.027*f)-.007*touch,lean)
        if f>=3325:nod=.028+.076*press+.055*wave*sin(.23*f)
        headRot=rz(headyaw)@ry(roll)@rx(nod)
        offset=np.array([.2*sin(.036*f),-.98*nod,20.69-.19*squat+.11*sin(.095*f)])
        if musical:
            offset+=[2.35*step,-1.12*squat+1.23*phase,.32*arc-.47*squat]
        offset=mix(offset,np.array([.16*sin(.039*f)+.43*touch,-10.32+.25*touch,18.61+.28*sin(.056*f)+1.83*touch]),lean)
        headpos=chest+rn@offset
        rigid(m,self.head,self.hd,headRot,headpos)
        # Drive the sole from its real low point, including the tread pattern.
        for i,s in enumerate((-1,1)):
            ids=self.boot[i]
            toe=.085*air*s-.065*jump+.036*open0*sin(.21*f+s)
            rot=rn@rx(toe)
            p=chest+rn@np.array([4.70*s,-.24-.42*air*s,0.])
            if musical:
                rot=rn@ry(-s*.135*arc)@rx(.28*s*step-.14*phase)
                p=chest+rn@np.array([s*(4.70+.52*arc),-.24-2.05*s*step,0.])
            p[2]=floor+.001+max(0.,s*stride)-(self.tread[i]@rot[2]).min()
            rigid(m,ids,ids[0],rot,p)
        # Swing each one-piece paw about the shoulder. Rest pose is close
        # to 23 degrees from vertical. Local -Z points at the padded end.
        for i,s in enumerate((-1,1)):
            swing=.424+.042*sin(f*.071+s)+.65*air+.40*open0+.44*span(f,681,696,714,747)
            forward=.10+.16*open0
            swing+=.31*count+.66*joy+.16*spoon
            forward+=.50*wish+.35*count+.33*spoon+.22*blow
            if musical:
                swing+=.17*arc+.31*s*step-.21*squat
                forward+=-1.05*s*step+.54*phase-.44*squat
            if i:
                swing+=wave*(.88+.19*sin(f*.36))
            else:
                swing+=span(f,45,81,157,206)*(.47+.12*sin(.16*f))
            u=unit(np.array([s*sin(swing),-forward,-cos(swing)]))
            k=smooth(.41,1.37,swing)
            center=np.array([s*(10.39-1.9*k-.73*forward),0.,1.34-1.49*k-.32*forward])+3.12*u
            if musical:
                center+=[s*(.73*(forward-.1)+.87*arc+.41*s*step),0.,.12*s*step+.32*(forward-.1)]
            u=rn@u
            center=chest+rn@center
            length=10.9+.22*air
            if i and touch>0:
                u=unit(mix(u,np.array([-.275,-.995,.11]),touch))
                center=mix(center,chest+[11.04,-2.14,-.35],touch)
                length+=1.75*touch
            if i and press>0:
                u=unit(mix(u,np.array([.713,.70,.03]),press))
                center=mix(center,chest+[10.81,6.69,.65],press)
                length+=1.41*press
            axis=-u
            tangent=unit(np.cross(rn[:,1],axis))
            normal=np.cross(axis,tangent)
            rot=np.column_stack((tangent,normal,axis*(length/self.handLength)))
            if touch>0 or lean>0:
                hand=self.hand@rot.T
                # A rounded corner can be approached from the side. Only the
                # part of the actual palm above the key meets its glass top.
                over=(hand[:,1]+center[1]<8.86)&(hand[:,0]+center[0]<94.36)
                if np.any(over):
                    low=hand[over,2].min()
                    center[2]=max(center[2],14.035-low)
                    if i and touch>0:
                        center[2]=mix(center[2],14.035-low,touch**4)
            if i and press>0:
                far=(self.hand@rot[1]).max()
                center[1]=min(11.62-far,mix(center[1],11.62-far,press**4))
            m[self.arms[i],:3,:3]=rot
            m[self.arms[i],:3,3]=center
        # The face bar is a single rigid piece. Leave the visor along its
        # normal, turn in the air, and seat vertically in the brass socket.
        bar=m[self.tag]
        attached=headpos+headRot@self.home
        if f<=2869 or f>=3541:
            bar[:3,:3]=headRot
            bar[:3,3]=attached
        elif f<3014:
            t=smooth(2869,2935,f);u=smooth(2935,2989,f);v=smooth(2989,3013,f)
            p=mix(attached,np.array([134.,-17.,30.5]),t)+[0.,-1.7*sin(pi*t),3.45*sin(pi*t)]
            p=mix(p,np.array([130.,-23.,28.4]),u)+[0.,0.,1.4*sin(pi*u)]
            bar[:3,3]=mix(p,np.array([130.,-23.,20.49]),v)
            bar[:3,:3]=rz(headyaw*(1.-t)+.21*sin(pi*t))@ry((1.-t)*roll-u*pi*.5)@rx(nod*(1.-t))
        elif f<=3496:
            bar[:3,:3]=ry(-pi*.5)
            bar[:3,3]=[130.,-23.,20.49]
        else:
            t=smooth(3496,3541,f)
            bar[:3,3]=mix(np.array([130.,-23.,20.49]),attached,t)+[0.,-4.*sin(pi*t),10.*sin(pi*t)]
            bar[:3,:3]=rz(headyaw*t)@ry(roll*t-(1.-t)*pi*.5)@rx(nod*t)
        # Stretch the emissive wax 0.41 mm during the quarter-turn to
        # bridge the brass seat and blue wick. Relax it on the way home.
        bar[:3,0]*=mix(1.,self.candleScale,span(f,2935,2989,3496,3538))

"""Floating gold leaf, diffraction spikes, cooling sparks, and the last wish.
All particles occlude against the solid depth buffer and sit on the camera's focus curve.
"""
import numpy as np
from 飞行 import leader,convoy,step
from timing import KEYS
from 乐谱 import START, CENTRES, NOTES, height
from math import pi,tau
from gl import Program,Mesh,BlendFunc
class Stardust:
    def __init__(self):
        self.shader=Program("""
layout(location=0) in vec2 corner;
layout(location=1) in vec4 point;
layout(location=2) in vec4 hue;
uniform mat4 vp;uniform vec2 scale;
out vec4 ink;out vec2 st;
void main(){
    vec4 p=vp*vec4(point.xyz,1.);
    p.xy+=corner*point.w*scale;
    gl_Position=p;ink=hue;st=corner;
}
""","""
in vec4 ink;in vec2 st;out vec4 outColor;
void main(){
    vec2 q=abs(st);float d=dot(q,q);
    float f=exp(-d*8.)*.089+exp(-d*93.);
    float iris=pow(max(0.,1.-q.x-q.y),2.)*exp(-q.x*q.y*222.);
    float light=(ink.w<0.)?.36*exp(-d*5.6):f+iris*.92;
    outColor=vec4(ink.rgb*light*abs(ink.w),1.);
}
""")
        self.mesh=Mesh([2],[4,4]).send([[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]])
        rng=np.random.default_rng(20151211)
        self.r=rng.random((2500,9))
        self.gauss=rng.standard_normal((2500,3))
        self.lead=np.asarray([leader(f)[0] for f in range(1,3601)])
        self.flights=[np.asarray([convoy(f,j)[0] for f in range(row[4],row[5]+1)]) for j,row in enumerate(KEYS)]
        # A spare outline of the folded paper. Four stars on the long wing
        # and one swallowtail, far enough apart to read in the final wide.
        self.wing=np.array([[0,0],[.36,.39],[.96,.77],[.84,.18],[.56,0],
                            [.65,-.16],[.47,-.56],[.19,-.31],[0,0]])
    def show(self,f,vp,eye,idx,flame,bar,hand):
        g=self.gauss;r=self.r;queue=[]
        def emit(p,s,c,a):
            unit=np.empty((len(p),8),'f')
            unit[:,:3]=p;unit[:,3]=s;unit[:,4:7]=c;unit[:,7]=a
            queue.append(unit)
        amber=(3.4,1.25,.23);honey=(3.6,2.34,.71);cyan=(.077,1.76,3.83)
        # Flecks retain the same birth ID, velocity and size until they fade.
        # This keeps the line coherent even when the camera moves against it.
        def trail(cur,n,phase,radius,c,intensity):
            if len(cur)<2:return
            count=min(n,len(cur)-1)
            pts=cur[-1:-count-1:-1]
            k=np.arange(count);u=k/n
            born=f-k
            ids=(born+173*phase)%len(r)
            q=r[ids]
            a=.28*born+phase
            arc=np.column_stack((.12*np.sin(a),.115*np.cos(a),.135*np.sin(a+.75)))
            p=pts+radius*(arc*u[:,None]+g[ids]*u[:,None]**1.6*.16)
            p[:,2]-=radius*u*u*.39
            motion=np.linalg.norm(pts-cur[-2:-count-2:-1],axis=1)
            amp=intensity*(1-u)**1.74*np.clip(motion*.98+.21,.21,1.)
            emit(p,radius*(.31+.11*u),c,-amp*.156)
            # A glint every few frames, never a second copy of the wing.
            ok=(born%3)==phase%3
            emit(p[ok],radius*(.075+.26*q[ok,2]**2),c,amp[ok]*(.5+.61*q[ok,3]))
        if idx<0 and (f<START+14 or f>=3496):
            card=step(f,211,233)*(1.-step(f,388,421))
            scale=4.1-2.57*card
            gain=(1.-.54*card)*(.84*(1.-step(f,START-1,START+14)) if f<START+14 else .61)*(1-step(f,3558,3592))
            trail(self.lead[max(0,f-46,3495 if f>=3496 else 0):f],39,0,scale,
                  honey if f<START+14 else cyan,gain)
        if idx<0 and 2161<=f<=2640:
            for j,row in enumerate(KEYS):
                t=f-row[4]
                if 0<=t<row[5]-row[4]:
                    path=self.flights[j][:t+1]
                    glow=step(t,15,71)*(1.-step(f,row[5]-16,row[5]))
                    amp=(1.-step(f,row[5]-12,row[5]))*(.82-.34*step(f,2260,2350))
                    trail(path,23,j,2.84,amber,amp)
                    if glow>0:
                        emit(path[-1:],2.25,honey,.95*glow)
                        emit(path[-1:],3.4,amber,-.31*glow)
        if idx<0 and f<690:
            # Dust gathering at the glass seam when the character pulls free.
            k=np.arange(230);a=k*2.4
            u=(f-395.-r[k,4]*197.)/90.
            ok=(u>=0.)&(u<1.)
            u=u[ok];k=k[ok];a=a[ok]
            p=np.column_stack((-76+np.cos(a)*(18+15*u),24-u*18,78+np.sin(a)*(25+4*u)-24*u*u))
            emit(p,.21+1.4*r[k,0]**3,cyan,np.sin(u*pi)*.49)
        if idx<0 and START<=f<1720:
            # Each beat, including the repeated G and F notes, sheds one
            # short fan of sparks from the front lip of the depressed key.
            for beat,(hit,midi,j) in enumerate(NOTES):
                age=f-hit
                if not 0<=age<29: continue
                x,y=CENTRES[j]
                t=age/29.
                k=beat*16+np.arange(14)
                q=r[k]
                ang=np.linspace(-1.,1.,len(k))+.1*(q[:,2]-.5)
                z=height(j,f)+.14
                p=np.column_stack((x+ang*(7.+3.*t),y-7.86-t*(1.+q[:,1]),
                                   z+4*t*(1.-t)*(.6+2.3*q[:,3])))
                tint=honey if midi<73 else cyan
                emit(p,.22+.84*q[:,4]**2,tint,(1.-t)**1.45*(.45+.58*q[:,6]))
                pos=np.array([[x,y-8.1,z]])
                emit(pos,5.7,tint,-.37*(1.-t)**2)
        if idx>=0:
            k=np.arange(128)
            p=r[k,:3]*[14.,12.,5.22]+[CENTRES[idx][0]-7.,CENTRES[idx][1]-5.,7.39]
            p[:,2]+=.22*np.cos(f*.063+r[k,4]*tau)
            p[:,0]+=.36*np.sin(f*.029+r[k,5]*tau)
            if idx!=9 or f<2029:emit(p,.014+.075*r[k,6]**3,amber if idx%2==0 else cyan,.14+.34*np.sin(f*.08+r[k,2]*39.)**2)
            if idx==9 and 1957<f<2030:
                u=step(f,1957,1987)*(1.-step(f,1991,2029))
                k=np.arange(110);a=tau*k/110;d=(f-1957)*.064
                p=np.column_stack((93.9+d*np.cos(a),8.81+d*np.sin(a),np.full_like(a,14.035)))
                emit(p,.31,cyan,-u*.66)
        if idx<0:
            for j,m in enumerate(flame):
                t=KEYS[j][5] if j<10 else 3061
                if m[3]>.1:
                    emit(m[None,:3],5.4 if j<10 else 8.,amber if j<10 else cyan,-.22*m[3])
                if 0<=f-t<=55:
                    k=np.arange(15 if j<10 else 65)
                    q=r[k+j*40];u=(f-t)/55.
                    a=tau*q[:,0];d=(2.7+q[:,1]*4.9)*u*(1 if j<10 else 1.75)
                    p=m[None,:3]+np.column_stack((np.cos(a)*d,np.sin(a)*d,u*(3.+q[:,2]*11.)-6.5*u*u))
                    emit(p,.12+.62*q[:,3]**3,honey if j<10 else cyan,(1.-u)**1.8*(.75+q[:,2]))
            if 2853<=f<=3061 or 3496<=f<3555:
                k=np.arange(61);q=r[k]
                a=q[:,0]*tau+f*.093
                u=step(f,2853,2914)*(1-step(f,3002,3061)) if f<3400 else 1.-step(f,3523,3555)
                d=.34+u*(1.13+2.6*q[:,1])
                p=bar+np.column_stack((d*np.cos(a),d*np.sin(a),(q[:,3]-.5)*10.3+1.25*np.cos(a)))
                emit(p,.12+.65*q[:,2]**3,cyan,u*(.37+.63*np.cos(a)**2))
                emit(bar[None,:],7.,cyan,-.29*u)
            if 3170<f<3315 or f>3521:
                # The greeting is the visual centre. A pair of small,
                # symmetrical constellations are drawn only in its margins.
                reveal=step(f,3170,3221)*(1.-step(f,3296,3314))+step(f,3521,3543)
                seq=np.arange(8)[:,None]
                t=np.linspace(0.,1.,13)[None,:]
                line=(self.wing[:-1,None,:]*(1.-t[:,:,None])+
                      self.wing[1:,None,:]*t[:,:,None]).reshape(-1,2)
                draw=np.clip(9*reveal-(seq+t).ravel(),0.,1.)
                for sign in (-1,1):
                    for side in (-1,1):
                        x=110.+sign*87.+side*line[:,0]*(9.3+.65*np.sin(f*.067))
                        z=83.3+line[:,1]*10.7+.42*np.sin(f*.056)
                        p=np.column_stack((x,np.full_like(x,20.),z))
                        emit(p,.86,honey,-.16*draw)
                        emit(p[::13],np.array([1.9,1.7,3.7,1.7,2.,1.7,2.9,1.6]),
                             honey,.74*draw[::13]*(.8+.2*np.sin(f*.064+seq.ravel())))
        if not queue:return
        self.shader(vp=vp,scale=(np.linalg.norm(vp[0,:3]),np.linalg.norm(vp[1,:3])))
        BlendFunc(1,1)
        self.mesh.draw(np.concatenate(queue))
        BlendFunc(770,771)


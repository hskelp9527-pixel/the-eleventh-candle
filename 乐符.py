"""每一次按键的声部。拍点前无先导光，触键之后从键唇升起一枚音符。"""
def notes_on_stage():
    col('09 · 键上的华尔兹')
    brass=mat('旋律 • 金箔','ffb046',.255,.34,1.81)
    mint=mat('旋律 • 蓝珐琅','4ae3ff',.26,.23,1.94)
    hot=mat('旋律 • 亮边','fff8ba',.27,.35,2.19)
    # Every note originates at a key lip and clears the jumping path on the trailing side.
    for i,(start,midi,j) in enumerate(T.NOTES):
        x,y=T.CENTRES[j]
        echo=(i in (1,7,13,20))
        inst=mint if echo or i in (2,8,14,21) else brass
        if i==24:direction=-1
        else:
            dx=T.CENTRES[T.NOTES[i+1][2]][0]-x
            direction=1 if dx<0 else -1
            if dx==0:direction=1 if i in (0,6,12) else -1
        if i==18:direction=-1
        if i==19:direction=-1
        if i==13:direction=-1
        rootN=obj('音符 %02d · %s'%(i+1,T.LETTERS[j]),None)
        headN=ball('音头',(0,0,0),(2.18,.64,1.426),inst,rootN,32)
        headN.rotation_euler.y=-.44
        glint=ball('金箔反光',(-.38,-.603,.54),(.863,.077,.145),hot,rootN,16)
        glint.rotation_euler.y=-.41
        shaft=cyl('音干',(1.741,0,3.68),.285,6.98,inst,rootN,b=.12,seg=20)
        if i in (0,1,6,7,12,13,19,20):
            # Slightly curved lacquer flag.
            pts=[]
            for k in range(19):
                u=k/18
                pts.append((1.78+2.5*sin(1.86*u),0.,7.1-2.35*u-.48*sin(2*pi*u)))
            path('音钩',pts,.42,inst,rootN,False)
            ball('音钩尾',pts[-1],.418,inst,rootN,14)
        sz(rootN,1,.00001)
        for dt in (0,2,5,9,14,19,24,30,36,43,51,59,67):
            t=dt/67
            dist=6.0+direction*.2+17.2*ease(dt/11)+(13.5+2.3*sin(i*2.74))*sin(t*pi*.55)
            zz=14.36+(23.+(midi-67)*.82)*(t*(2.-t))+4.4*sin(t*pi)
            xx=x+direction*dist
            yy=y-10.32+(15.-y+10.32)*ease((dt-7)/27)
            loc(rootN,start+dt,(xx,yy,zz))
            rot(rootN,start+dt,(.03*sin(i+.1*dt),-.19*direction+.12*sin(7*t+i),.17*cos(i+5*t)))
            gain=(.88 if i%6 in (0,1) else 1.)*(1.095+.15*sin(6*t))
            sz(rootN,start+dt,max(.00001,ease(dt/10)*(1-ease((dt-36)/31))*gain))
notes_on_stage()


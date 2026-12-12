"""云朵的缝线、内嵌的曲面显示窗与一体式软手脚。尺寸与骨骼共用毫米。"""
def rounded(t,e):
    return math.copysign(abs(t)**e,t)

def loft(n,rings,material,parent,steps=64):
    vs=[]
    for z,rx,ry,dx,dy,e in rings:
        for i in range(steps):
            a=tau*i/steps
            vs.append((dx+rx*rounded(cos(a),e),dy+ry*rounded(sin(a),e),z))
    return mesh(n,vs,gridfaces(steps,len(rings)),material,(0,0,0),parent)

def mitten(parent):
    rs=[]
    for k in range(49):
        a=(k/48-.5)*3.1412;z=5.45*rounded(sin(a),.87)
        # A full rounded palm, soft transition into the narrower shoulder.
        v=z/5.45
        r=cos(a)**.68*(3.04-.53*v-.19*v*v+.09*exp(-((v+.28)/.31)**2))
        rs.append((z,r,r*1.023,0,0,.957))
    return loft('手套',rs,rub,parent,48)

def slipper(parent):
    rs=[(-3.31,2.92,3.68,0,-.23,.75),(-3.17,3.21,4.04,0,-.25,.74),
        (-2.94,3.39,4.29,0,-.27,.74),(-2.62,3.47,4.38,0,-.28,.77),
        (-2.14,3.5,4.42,0,-.29,.8),(-1.32,3.51,4.43,0,-.295,.83),
        (-.54,3.5,4.31,0,-.22,.86),(.18,3.43,4.07,0,-.133,.89),
        (.94,3.33,3.78,0,-.067,.92),(1.63,3.24,3.6,0,0,.94),
        (2.47,3.19,3.5,0,.05,.95),(3.01,3.09,3.39,0,.06,.95),
        (3.52,2.71,3.13,0,.07,.98),(3.88,1.97,2.41,0,.075,1.)]
    loft('靴',rs,rub,parent)
    rs=[(z,r,w,0,-.265,.766) for z,r,w in [(-3.68,2.84,3.59),(-3.64,2.98,3.8),
        (-3.55,3.15,3.97),(-3.39,3.28,4.13),(-3.2,3.36,4.228),(-3.04,3.39,4.263),(-2.96,3.28,4.09)]]
    loft('防滑底',rs,sole,parent)
    for i in range(-2,3):box('底纹',(0,i*1.25-.23,-3.68),(4.38-.35*i*i,.48,.16),trim,.075,parent)

def jacket(parent):
    # Soft rectangular chest. Compute its actual surface for the inset luminous stitch.
    def radius(z):
        t=z/5.9
        q=max(.00001,1-abs(t)**2.76)**(1/2.76)
        return (9.59-.48*t)*q,(7.28-.34*t)*q
    def surface(x,z):
        r,w=radius(z)
        return -w*max(0,1-abs(x/r)**2.52)**(1/2.52)
    rs=[]
    for k in range(59):
        z=5.9*sin((k/58-.5)*3.1414)
        r,w=radius(z)
        rs.append((z,r,w,0,0,2/2.52))
    loft('小软甲',rs,rub,parent,96)
    # The thickness of the embroidered mark follows the jacket even in a side view.
    def line(name,x0,z0,x1,z1,r):
        N=20;steps=28;v=[]
        dx=x1-x0;dz=z1-z0;l=math.hypot(dx,dz);dx/=l;dz/=l
        for j in range(steps+1):
            u=(j-5)/(steps-10);t=max(0,min(u,1))
            a=max(-1,min(1,(u-t)*(steps-10)/5))*1.5707
            span=cos(a)*r;offset=sin(a)*r
            for i in range(N):
                h=tau*i/N;w=cos(h)*span
                x=x0+(l*t+offset)*dx-w*dz;z=z0+(l*t+offset)*dz+w*dx
                v.append((x,surface(x,z)-.036+sin(h)*span*.385,z))
        return mesh(name,v,gridfaces(N,steps+1),ice,(0,0,0),parent)
    line('胸口常亮',1.53,-1.06,4.37,-1.06,.427)
    for j in (-1,1):line('胸针',-2.37,.19+j*1.49,-.63,.19,.399)
    
def mask_window(parent):
    # Recessed rim and padded piping surround a gently convex visor.
    cx=1.1;cz=-4.32
    def window(n,w,h,corner,mat,rings):
        poly=[]
        for j in range(4):
            for k in range(19):
                a=pi*.5*(j+k/18);ca=cos(a);sa=sin(a)
                poly.append(((1 if j in (0,3) else -1)*(w/2-corner)+corner*ca,(1 if j<2 else -1)*(h/2-corner)+corner*sa))
        v=[]
        for s,y in rings:
            for x,z in poly:
                v.append((s*x,y+.00198*(s*x)**2+.0031*(s*z)**2,s*z))
        return mesh(n,v,gridfaces(len(poly),len(rings)),mat,(cx,0,cz),parent)
    welting=mat('靛蓝包边','2543ae',.66)
    window('压缝',26.52,18.03,5.2,welting,[(.76,-7.5),(.94,-10.3),(.987,-11.65),(1,-12.53),(.997,-13.23),(.981,-13.77),(.969,-13.90),(.949,-13.97),(.922,-13.74)])
    window('陶瓷窄沿',25.41,17.07,4.7,trim,[(.86,-10.2),(.98,-12.55),(1,-13.50),(.998,-13.887),(.994,-14.025),(.987,-14.131),(.979,-14.168),(.958,-14.173),(.94,-14.05)])
    window('海军蓝内层',24.7,16.45,4.4,lens,[(.95,-12.44),(1,-13.88),(.995,-14.04),(.979,-14.13),(.967,-14.172)]+[(k/36,-14.172) for k in range(34,0,-1)])
    window('镜片',24.36,16.21,4.34,glass,[(.97,-14.11),(.985,-14.29),(.973,-14.44)]+[(k/36,-14.61) for k in range(34,0,-1)])
    # A single, rounded chevron, animated about its optical centre.
    z=2.98;x=1.642;r=.743
    t=math.atan2(2*x,z)
    path2=[(-x+r*cos(t),-z-r*sin(t)),(x+r*cos(t),-r*sin(t))]
    for i in range(1,21):
        a=(2*i/20-1)*t;path2.append((x+r*cos(a),r*sin(a)))
    for i in range(25):
        a=t+pi*i/24;path2.append((-x+r*cos(a),z+r*sin(a)))
    path2.append((x-r/cos(t),0))
    for i in range(25):
        a=pi-t+pi*i/24;path2.append((-x+r*cos(a),-z+r*sin(a)))
    poly=path2[:-1];N=len(poly)
    d=D.meshes.new('光标 · 连笔');d.from_pydata([(u,v,y) for v in (.38,-.217) for u,y in poly],[],gridfaces(N,2));d.update()
    bm=bmesh.new();bm.from_mesh(d)
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)<1e-5],offset=.127,segments=5,affect='EDGES')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(d);bm.free()
    eye=obj('Chevron',d,(-3.82,-14.282,-4.19),parent,ice)
    return eye


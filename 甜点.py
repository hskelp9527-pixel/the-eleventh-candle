"""法式莓果奶油蛋糕。所有尺寸与旋转装配台共用同一坐标系。"""
def _pastry():
    from random import Random
    from math import hypot, sin, cos, pi, tau, exp, sqrt, radians
    from mathutils import Vector
    R=Random(100026)
    rand=R.uniform
    top=17.19
    strawberry=tex(mat('草莓','db2333',.36,coat=.17,sub=.18),4.8,.135,.031,'950a20','f4392d')
    goldseed=mat('瘦果','f6b865',.43,sub=.14)
    mint=mat('薄荷','336647',.47,sub=.14)
    spring=mat('嫩叶','639f48',.52,sub=.17)
    rib=mat('叶脉','93b74d',.59)
    ivory=mat('杏仁白','fff0d1',.39,sub=.15)
    caramel=mat('蜜渍糖','e9994b',.34,.22,coat=.13)
    honeycomb=tex(mat('杏仁脆','9f5325',.52),3,.4,.09,'5f2c18','d0823e')
    def land(a,start,dur,height):
        p=a.location.copy()
        appear(a,start,5)
        for i in list(range(0,dur,2))+[dur]:
            loc(a,start+i,p+Vector((0,0,height*(1-(i/dur)**2))))
    def layer(z,r,h,m,f,grain):
        vs=[]
        N=168
        b=min(.39,h*.24)
        profile=[(r-b*1.16,0),(r-b*.46,b*.14),(r-b*.08,b*.54)]
        profile+=[(r,b+(h-2*b)*u/10) for u in range(11)]
        profile+=[(r-b*.08,h-b*.54),(r-b*.46,h-b*.14),(r-b*1.16,h)]
        for i,(rad,e) in enumerate(profile):
            for j in range(N):
                a=j*tau/N
                q=rad+grain*(.28*sin(11*a+z)+.22*sin(9*a-z)+rand(-.47,.47))
                k=e+grain*(rand(-.35,.35) if 0<i<len(profile)-1 else 0)
                vs.append((q*cos(a),q*sin(a),k-h*.5))
        o=mesh('海绵层',vs,gridfaces(N,len(profile)),m,(0,0,z+h*.5),cake)
        land(o,f,26,37)
        return o
    base=layer(2.55,18.61,4.65,crumb,2210,.114)
    filling=layer(7.19,18.87,1.41,cream,2226,.052)
    middle=layer(9.27,18.6,5.24,crumb,2258,.133)
    def glaze(upper):
        # A continuous meniscus joins the top to a skirt of individual drips.
        N=336
        m=cream if upper else jam
        z,r,q=(14.46,19.12,top) if upper else (8.51,19.19,9.28)
        dips=[]
        for i in range(28 if upper else 37):
            a=(i+rand(-.16,.16))*tau/(28 if upper else 37)
            dips.append((a,rand(.038,.071) if upper else rand(.025,.051),
                         rand(.32,2.84) if upper else rand(.09,1.19)))
        vs=[]
        for j in range(N):
            a=tau*j/N
            d=max(h*exp(-2*(1-cos(a-b))/w**2) for b,w,h in dips)
            e=z-.26-d
            edge=r+.075*sin(8*a+1.8)+.053*sin(21*a-.4)
            profile=[(18.14,z),(18.39,z),(18.50,e+.25),(18.62,e+.075),
                     (edge-.23,e),(edge-.068,e+.071),(edge+.019,e+.21),
                     (edge-.023,e+.29+.18*d),(edge-.034,z+.18),
                     (edge+.037 if upper else edge,z+.31)]
            if upper:
                profile+=[(edge+.05,16.04),(edge,16.54),(18.95,16.87),
                          (18.68,17.085),(18.22,top-.015),(17.88,top),(17.19,top),(16.26,top)]
            else:
                profile+=[(edge-.074,q-.147),(edge-.22,q-.06),(18.61,q),(18.23,q)]
            if not j:vs=[[] for _ in profile]
            for row,(rad,v) in zip(vs,profile):
                row.append((rad*cos(a),rad*sin(a),v-z))
        o=mesh('香草淋面' if upper else '覆盆子夹心',[p for row in vs for p in row],gridfaces(N,len(vs)),m,(0,0,z),cake)
        land(o,2274 if upper else 2242,26,37)
    glaze(False);glaze(True)
    for o,z,r,m in [(base,-1.81,18.62,honeycomb),(base,1.951,18.64,caramel),(middle,-2.28,18.623,honeycomb)]:
        ring('焦糖酥边',(0,0,z),r,.095,m,o,N=144)
    # Piping from a notched pastry tip. Cross sections rotate, lean, then taper.
    for j in range(36):
        phi=tau*(j+.5)/36;h=rand(2.06,2.65);n=40
        v=[]
        for k in range(21):
            u=k/20
            d=.014+(.72+.33*(1-exp(-18*u)))*(1-u**1.48)**.93
            for l in range(n):
                a=l*tau/n
                star=.877+.163*cos(8*a)+.03*cos(16*a)
                spin=a+.91*u+.19*sin(pi*u)
                x=cos(spin)*d*star*1.005-.31*u*u
                y=sin(spin)*d*star*1.62+.71*u**3
                v.append((x,y,h*u))
        o=mesh('香缇裱花',v,gridfaces(n,21),cream,(18.19*cos(phi),18.19*sin(phi),top-.106),cake)
        o.rotation_euler.z=phi
        appear(o,2300+int(j*.73),6)
    # Drum-shaped, raised rim to seat the pearls at their actual contact height.
    a=ring('裱花底线',(0,0,17.175),16.88,.135,cream,cake,N=180)
    appear(a,2302,13)
    # The skin and each achene use the same parameterisation. Radius is measured
    # along a curved strawberry profile, without intersecting sphere primitives.
    def berry(index):
        phi=tau*index/6
        pos=(14.71*cos(phi),14.71*sin(phi),top-.148)
        group=obj('草莓',None,pos,cake)
        group.rotation_euler.z=phi
        land(group,2300+6*index,18,23)
        height=rand(4.81,5.41)
        sign=1 if index%2 else -1
        phase=rand(.05,.43);slope=sign*rand(1.32,1.81)
        # Tangential lean opens a gap between each fruit and the candle row.
        def radius(u):
            return max(.002,(max(0.,sin(pi*(.032+u*.968)))**.424)*(3.114-2.21*u))
        def point(a,u,dent=0.):
            r=radius(u)*(1+.022*sin(3*a+1.7*u+phase)+.016*cos(5*a-2*u)) - dent
            return Vector((r*.796*cos(a)-.25*u,1.023*r*sin(a)+slope*u**1.31,height*u))
        bands=[]
        for j,count in enumerate([14,17,18,18,17,16,14,12,10,8,6]):
            z=.089+j*.082
            angles=[tau*(k+.5*(j%2)+rand(-.087,.087))/count+phase+.053*j for k in range(count)]
            bands.append([(a,z+rand(-.009,.009)) for a in angles])
        skin=[];sv=[];sf=[]
        n=108 if rich else 72
        levels=72 if rich else 48
        for j in range(levels+1):
            u=j/levels
            candidates=[(a,v,radius(v)) for row in bands for a,v in row if abs(u-v)<.069]
            for i in range(n):
                a=tau*i/n
                d2=min((2.*(1-cos(a-p))*(r/.172)**2+((u-v)/.042)**2 for p,v,r in candidates),default=22.)
                d=.136*exp(-1.25*d2)-.024*exp(-2.25*(d2-1.33)**2)
                skin.append(tuple(point(a,u,d)))
        mesh('果肉',skin,gridfaces(n,levels+1),strawberry,par=group)
        for row in bands:
            for a,u in row:
                t=(point(a+.01,u)-point(a-.01,u)).normalized()
                b=(point(a,u+.002)-point(a,u-.002)).normalized()
                norm=t.cross(b).normalized()
                b=norm.cross(t).normalized()
                ctr=point(a,u,.098)
                scale=rand(.82,1.08)
                k=len(sv);n=6
                for w,r in [(-.115,.021),(-.041,.072),(.042,.057),(.115,.009)]:
                    for l in range(n):
                        q=tau*l/n
                        sv.append(tuple(ctr+scale*(w*b+r*(cos(q)*t+sin(q)*norm))))
                sf.extend(tuple(k+i for i in face) for face in gridfaces(n,4))
        mesh('金色瘦果',sv,sf,goldseed,par=group)
        # Fresh leaves over the foot of the strawberry. Each has a folded blade,
        # serrated margin and a vein curving from the petiole to the tip.
        for j,(x,y,z,width) in enumerate([(-.44,-4.03,1.26,.76),(.74,-3.19,1.05,.54),
                                          (-1.51,-2.56,.61,.54),(-.37,3.65,.91,.71),(.71,2.85,1.36,.47)]):
            y*=sign
            end=Vector((x,y,z))
            src=Vector((0,.83 if y>0 else -.83,.204))
            axis=end-src
            side=Vector((-axis.y,axis.x,0)).normalized()
            vv=[];ff=[];spine=[]
            for k in range(19):
                u=k/18
                middle=src+axis*u+Vector((.14*sin(pi*u),0,.32*sin(pi*u)))
                spine.append(tuple(middle+Vector((0,0,.012))))
                for i in range(-2,3):
                    w=.5*i
                    l=width*(.012+sin(pi*u)**.81)*(.8 if k%2 and abs(i)==2 else 1.)
                    p=middle+w*l*side+Vector((0,0,l*(-.29*abs(w)+.37*w*sin(4*u+j))))
                    m=len(vv);vv.append(tuple(p))
                    if i>-2 and k:ff.append((m-6,m-1,m,m-5))
            mesh('薄荷叶',vv,ff,spring if j%3==1 else mint,par=group)
            path('叶纹',spine[1:-1:2],.018,rib,group,res=0)
    for j in range(6):berry(j)
    # The centre is reserved for the turning dial and the ten brass cups.
    # The gilded trails come to rest on the flat part of the icing.
    candles=[(s*r,-9.75+j*4.87) for j,r in enumerate([6.35,9.45,10.55,9.45,6.35]) for s in (-1,1)]
    for j in range(8):
        for i in range(6):
            a=tau*(j+.34)/8+.017*i*i
            r=5.17+1.15*i
            x,y=r*cos(a),r*sin(a)
            if min(hypot(x-u,y-v) for u,v in candles)<1.75:continue
            rad=rand(.066,.114)+i*.016
            o=ball('落糖',(x,y,top+rad*.86),rad,ivory if (i+j)%3 else caramel,cake,12)
            land(o,2315+j*3+i,19,13.6+i)
    # Preserve the original random stream for the objects modelled after dessert.
    for _ in range(29+3*(112 if rich else 42)):U(0,1)

_pastry()

def finish_pastry():
    """Seat decorations added later by 美术.py and 星盘.py."""
    from math import cos,sin,tau,hypot

    def seat(a,surface,scale=1.):
        # Growth happens from the contact plane rather than the mesh centre.
        # A tilted almond and an elliptical crumb have different support radii.
        basis=a.rotation_euler.to_matrix()
        depth=-min((basis@v.co).z for v in a.data.vertices)
        for f,s in list(tracks[a]['scale'].items()):
            sz(a,f,tuple(scale*u for u in s))
            loc(a,f,(a.location.x,a.location.y,surface+depth*s[2]*scale))
    for a in list(cake.children):
        x,y,z=a.location
        r=hypot(x,y)
        if a.name.startswith('糖珠'):
            a.location=(x*16.88/r,y*16.88/r,z)
            seat(a,17.283,.81)
        elif a.name.startswith('碎屑'):
            if r>23.17:
                a.location.x*=23.11/r
                a.location.y*=23.11/r
            seat(a,2.546)
        elif a.name.startswith('杏仁片'):
            seat(a,17.179)
        elif a.name.startswith('星糖'):
            seat(a,17.415)
    for j in range(6):
        phi=(j+.5)*tau/6
        x,y=14.4*cos(phi),14.4*sin(phi)
        a=ball('杏仁花托',(x,y,17.205),(.93,.93,.281),cream,cake,16)
        appear(a,2329+3*j,5)

"""十个雨夜音乐盒。所有造型均在各自键帽坐标下完成，按键的沉降会带动整座景。"""
from math import sin,cos,sqrt,pi,tau,hypot
from random import Random
from collections import defaultdict
from mathutils import Vector

def enhance(ns):
    D,mesh,obj,mat,box,ball,loc,rot,sz,path,ring,tracks = (
        ns[x] for x in "D mesh obj mat box ball loc rot sz path ring tracks".split())
    ns["col"]("03 · 十座星球")
    R=Random(112615)
    U=R.uniform
    F,W,C,M,B,Rf,H,A,S,V=[D.objects[x[1]] for x in ns['T'].KEYS]
    def kids(o,n):
        return sorted([a for a in o.children if a.name.startswith(n)],key=lambda a:a.name)
    def hide(a):
        a.hide_render=True
        a.hide_viewport=True
    def color(a,m):
        a.data=a.data.copy()
        a.data.materials[0]=m
    sky=mat('靛夜','08162e',.68)
    violet=mat('云翳','39476d',.6)
    smoke=mat('雪青','7ab0bf',.71)
    bark=mat('核桃木','753c30',.66)
    dark=mat('松影','083839',.67)
    pine=mat('蓝杉','186058',.76)
    leaf=mat('新芽','58a471',.67)
    herb=mat('苔原','40735a',.68)
    moon=mat('月珀','ffdb96',.37,glow=2.8)
    glow=mat('晨灯','ff9c42',.29,glow=2.1)
    fog=mat('星冰','93e7ff',.33,glow=1.46)
    wave=mat('水脉','38bad8',.23,.22,.35)
    steel=mat('群青','34577d',.34,.34)
    blue=mat('深潜','12628a',.24,.11,coat=.35)
    red=mat('枫糖','c63d32',.4,.21)
    cream=mat('骨瓷','ffedca',.39)
    ochre=mat('秋叶','e18a36',.44)
    smoke2=mat('暮霭','756290',.75)
    white=ns['snow']
    # Small scenic parts batched by parent and lacquer. No per-spark scene nodes.
    batches=defaultdict(lambda:([],[]))
    def face(o,m,v):
        a,b=batches[o,m];n=len(a);a.extend(v);b.append(tuple(range(n,len(a))))
    def column(o,m,p,q,r,t=None,N=6,phase=0):
        if t is None:t=r
        z=Vector(q)-Vector(p)
        x=z.normalized().cross(Vector((0,1,0)) if abs(z.y)<.85*z.length else Vector((1,0,0))).normalized()
        y=z.normalized().cross(x)
        a,b=batches[o,m];k=len(a)
        for u,w in [(p,r),(q,max(.002,t))]:
            for j in range(N):
                angle=phase+tau*j/N
                a.append(tuple(Vector(u)+w*(cos(angle)*x+sin(angle)*y)))
        for j in range(N):
            i=(j+1)%N
            b.append((k+j,k+i,k+i+N,k+j+N))
        b.extend([tuple(reversed(range(k,k+N))),tuple(range(k+N,k+2*N))])
    def post(o,m,x,y,z,h,r,t=None,N=8):
        column(o,m,(x,y,z),(x,y,z+h),r,t,N)
    def pane(o,m,x,y,z,w,h):
        face(o,m,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)])
    def star(o,m,x,y,z,r):
        face(o,m,[(x+cos(tau*k/8)*r*(.29 if k%2 else 1),y,z+sin(tau*k/8)*r*(.31 if k%2 else 1.36)) for k in range(8)])
    def strip(o,m,pts,r):
        for p,q in zip(pts,pts[1:]):column(o,m,p,q,r,N=5)
    def grass(o,x,y,h):
        for i in range(5):
            a=i*2.4+h+x
            w=h*U(.064,.16);l=h*U(.32,.82)
            dx,dy=cos(a)*w,sin(a)*w
            face(o,R.choice([pine,leaf,herb]),[(x+dx,y+dy,0),(x-dx,y-dy,0),(x+sin(a)*l,y-cos(a)*l,h*U(.55,1.2))])
    def fir(o,x,y,h):
        post(o,bark,x,y,0,h*.68,h*.047)
        for k in range(5):
            radius=h*(.245-.031*k)
            post(o,[dark,pine,dark,pine,leaf][k],x,y,h*(.15+.14*k),h*.32,radius,.013,9)
            for j in range(7):
                a=tau*j/7+k*.3
                px,py=x+cos(a)*radius,y+sin(a)*radius
                face(o,pine if j%3 else leaf,[(px,py,h*(.12+k*.14)),(px-sin(a)*radius*.4,py+cos(a)*radius*.4,h*(.184+k*.14)),(x,y,h*(.39+k*.14))])
    def back(o,m,stars=0):
        pane(o,m,0,7.92,2.94,15.96,5.94)
        for k in range(stars):
            star(o,moon if k%4==0 else fog,U(-7.7,7.7),7.85,U(.32,5.69),U(.015,.09))
    def hills(o,m,y,z,amp):
        pts=[(-7.96+i*.398,y,z+amp*(.7*sin(i*.47+y)+.3*sin(i*1.76))) for i in range(41)]
        for a,b in zip(pts,pts[1:]):face(o,m,[(a[0],y,0),(b[0],y,0),b,a])
    # I. Luminous creek, hanging lanterns and an opening through the trees.
    for a in kids(F,'风杉'):
        for b in a.children:hide(b)
    color(kids(F.parent,'内景地面')[0],dark)
    back(F,sky,65);hills(F,violet,7.6,3.7,.91);hills(F,pine,7.2,2.5,.74)
    ball('林月',(0,7.67,4.14),(1.18,.08,1.18),moon,F,24)
    for s in [-1,1]:
        for i in range(12):
            y=-5.42+i*1.04
            x=s*U(2.1,3.5)+.57*sin(y)
            fir(F,x,y,U(1.72,3.65))
            fir(F,s*U(4.6,6.37),y+.1,U(3,5.5))
            for k in range(17):
                px=s*U(1.19,5.6)+.56*sin(y*.82);py=y+U(-.6,.6)
                grass(F,px,py,U(.17,.57))
                if k<4:
                    h=U(.23,.55);post(F,cream,px,py,0,h,.039,.022)
                    post(F,glow if k%3==1 else red,px,py,h,.14,.135,.01)
    def bank(y,s):return .56*sin(y*.82)+s*(.9+.17*cos(y*1.53)),y,.031
    for i in range(50):
        y=-7.9+i*.3
        face(F,blue,[bank(y,-1),bank(y,1),bank(y+.3,1),bank(y+.3,-1)])
        for s in [-1,1]:
            a,b=bank(y,s),bank(y+.3,s)
            column(F,wave,a,b,.045,N=5)
        for j in range(3):
            x=U(-.63,.58)+.56*sin(y*.82);yy=y+U(0,.28)
            column(F,fog if j==1 else wave,(x,yy,.045),(x+U(.04,.45),yy,.047),U(.006,.015),N=4)
    fireflies=obj('穿林星河',None,(0,0,0),F)
    for k in range(85):
        a=U(0,tau);r=U(.22,1.72);y=U(-4,4)
        star(fireflies,moon,.48*sin(y)+cos(a)*r,y,2.17+sin(a)*r,U(.023,.08))
    for f,z in [(838,-.34),(900,.79)]:loc(fireflies,f,(0,0,z))
    # II. A single continuous tapered body with countershading and swept flukes.
    whale=kids(W,'鲸')[0]
    for a in whale.children:hide(a)
    for a in kids(W,'波纹'):hide(a)
    back(W,sky,53);hills(W,blue,7.41,1.36,.71)
    for a in kids(W.parent,'飞沫'):a.scale*=.7
    for material,phase in [(blue,-.31),(cream,pi+.31)]:
        vv=[];ff=[];N=21
        stations=[(-3.22,.63,.1,.13),(-2.8,.41,.22,.2),(-2.04,.04,.55,.48),(-1.2,.0,.87,.94),(-.41,0,1.11,1.18),(.54,.06,1.28,1.28),(1.2,.09,1.27,1.29),(2.12,.09,1.02,1.14),(2.69,.08,.81,.88),(3,.04,.54,.58),(3.18,.05,.23,.33),(3.225,.05,.015,.017)]
        for i,(x,z,w,h) in enumerate(stations):
            for j in range(N):
                angle=phase+(pi+.62 if phase<0 else pi-.62)*j/(N-1)
                vv.append((x,w*cos(angle),z+h*sin(angle)))
                u=i*N+j
                if i and j:ff.append((u-N-1,u-N,u,u-1))
        mesh('鲸弧',vv,ff,material,(0,0,0),whale)
    for s in [-1,1]:
        fluke=ball('鲸尾翼',(-3.4,.62*s,.64),(.51,1,.13),blue,whale,16);fluke.rotation_euler.z=-s*.39
        fin=ball('鲸胸鳍',(.05,s*1.1,-.44),(1.06,.36,.2),steel,whale,16)
        fin.rotation_euler=(0,-.39,-s*.53)
    ball('鲸眼',(1.93,-1.095,.17),.176,sky,whale,16)
    ball('星芒',(1.97,-1.255,.218),.052,moon,whale,12)
    for i in range(17):
        x=U(-1.91,1.81);w=1.24-.11*(x-.6)**2
        z=.49+U(-.13,.14)+.12*sin(5*x)
        ball('斑纹',(x,-w*sqrt(1-min(.9,z*z/(w*w))),z),(.098,.072,.064),wave,whale,8)
    wake=obj('浪弧',None,(0,0,.083),W)
    for k in range(33):
        a=U(0,tau);r=U(2.73,5.76)
        strip(wake,fog if k%5==0 else wave,[(r*cos(a+i*.085),r*sin(a+i*.085),.007) for i in range(R.randint(3,10))],U(.012,.043))
    for f,v in [(961,.31),(985,.81),(1016,1.26)]:sz(wake,f,(v,v,1))
    for i in range(2):
        spray=obj('溅起的星群',None,(-1.51+3.3*i,0,0),W)
        for j in range(84):
            a=U(0,tau);r=U(.37,2.72)
            h=U(.14,3.73)*(1-.16*r)
            star(spray,fog if j%3 else moon,r*cos(a),r*sin(a),h,U(.024,.093))
        for f,v,h in [(961,.12,.001),(977,.79,1),(993,1.23,.35),(1008,1.44,.001)]:
            sz(spray,f+i*26,(v,v,h))
    # III. Two rows of towers inside the train's swept envelope, plus a far skyline.
    for a in kids(C,'楼')+kids(C,'点灯'):hide(a)
    back(C,sky,40)
    for j in range(15):
        x=-7+j
        pane(C,violet,x,7.19,1.48,.96,2.86)
        for k in range(24):
            if R.random()<.43:pane(C,moon if k%4 else wave,x+(k%4-1.5)*.2,7.18,.19+(k//4)*.44,.091,.14)
    for j,(x,y,h) in enumerate([(-3.8,.8,2.55),(-2.29,.7,3.28),(-.8,1,1.92),(.7,.95,2.76),(2.2,.62,1.78),(3.7,.74,3.8),(-2.9,2.8,3.35),(-1.44,3.43,4.4),(0,3.45,5.12),(1.51,3.33,4.12),(2.94,2.8,3.3)]):
        tower=obj('摩天楼',None,(x,y,0),C)
        box('塔身',(0,0,h*.5),(1.31,1.26,h),[steel,sky,violet][j%3],0,tower)
        box('檐',(0,0,h+.067),(1.39,1.36,.14),bark,0,tower)
        box('塔冠',(0,0,h+.21),(.72,.74,.15),steel,0,tower)
        for k in range(int((h-.22)/.31)):
            for i in range(4):
                if R.random()>.72:continue
                m=R.choice([wave,moon,glow]) if k%5 else fog
                xx=(i-1.5)*.292;z=h-.22-k*.31
                pane(tower,m,xx,-.634,z,.179,.133)
                for s in [-1,1]:
                    a=s*.66
                    face(tower,m,[(a,xx-.085,z-.07),(a,xx+.085,z-.07),(a,xx+.085,z+.07),(a,xx-.085,z+.07)])
        if j in (1,5,7,8):
            post(tower,steel,0,0,h+.23,.49,.038,.021)
            ball('航标',(0,0,h+.74),.068,glow,tower,8)
        for f,z in [(1077+j*2,.11),(1092+j*2,1)]:sz(tower,f,(1,1,z))
    for k,tr in enumerate(ns['trains']):
        for i,car in enumerate(kids(tr,'车厢转向架')):
            # The wheel rims run on top of the rails, with clearance for the sleepers.
            car.location.z=.087
            if not k:
                for f in (1,3600):rot(car,f,(0,0,.017*(f-1115)+(2.3-i)*.34))
            for s in [-1,1]:
                box('车腰',(0,-5.95+s*.423,.432),(1.58,.023,.083),red if i<3 else cream,0,car)
                box('车顶镶边',(0,-5.95+s*.47,.993),(1.71,.024,.034),glow,0,car)
            if i==0:
                for s in [-1,1]:ball('前灯',(.857,-5.95+s*.23,.57),.078,moon,car,8)
    # IV. Alpine skyline. The wheel centre follows the exact cable gradient.
    def mountain(o,x,y,h,r,col):
        peak=(x-.26*r,y+.17*r,h)
        feet=[];snow=[]
        for i in range(10):
            a=tau*i/10; rr=r*U(.81,1)
            foot=(x+cos(a)*rr,y+sin(a)*rr,0)
            feet.append(foot)
            snow.append(tuple(Vector(foot).lerp(Vector(peak),U(.53,.79))))
        for i in range(10):
            face(o,col[i%len(col)],[feet[i-1],feet[i],snow[i],snow[i-1]])
            face(o,white,[snow[i-1],snow[i],peak])
    back(M,violet,37)
    for a in kids(M,'山'):hide(a)
    for x,y,h,r in [(-5.5,4.6,4.6,2.3),(-2.1,4,5.66,3.8),(2.8,4.4,5.1,3.4),(6.05,4.3,4.17,1.8),(-4.3,1.7,2.5,2.8),(1,1.44,2.74,2.87),(5.29,.93,3.26,2.58)]:
        mountain(M,x,y,h,r,[smoke,steel,smoke,violet])
    for i in range(26):fir(M,U(-6.8,6.8),U(-1.94,-1.25),U(.56,1.97))
    cabin=kids(M,'缆车')[0]
    for a in kids(cabin,'车窗'):color(a,glow)
    for a in kids(cabin,'吊杆'):a.scale.z=.71
    for f,x in [(1200,-6),(1261,5)]:loc(cabin,f,(x,-3,4+x/7-.99))
    column(cabin,steel,(0,-.17,.99),(0,.17,.99),.149,N=12)
    for x in [-.44,.44]:
        pane(cabin,cream,x,-.77,.18,.03,.64)
        pane(cabin,cream,x,-.77,.26,.68,.025)
    pane(cabin,cream,0,-.769,-.34,1.85,.056)
    post(cabin,moon,0,-.755,-.48,.15,.063)
    flakes=obj('山雪',None,(0,0,0),M)
    for i in range(171):star(flakes,white,U(-6.92,6.96),U(-5.47,5),U(1.59,5.77),U(.012,.057))
    loc(flakes,1196,(0,0,0));loc(flakes,1263,(.86,0,-1.41))
    # V. The balloon clears the dunes all along the ascent.
    rose=mat('晚霞','d77668',.71); sand=mat('琥珀','bd6941',.76)
    color(kids(B.parent,'内景地面')[0],ochre)
    back(B,smoke2,25)
    ball('暖阳',(-3,7.64,4),(1.33,.13,1.33),moon,B,24)
    hills(B,rose,7.25,2.73,.66);hills(B,sand,6.85,2.07,.66)
    for i,a in enumerate(kids(B,'沙丘')):
        a.location=[(-5.24,3.23,0),(0,3.59,0),(5.28,3.1,0),(-6.19,-2.11,0),(5.92,-1.19,0)][i]
        a.scale=(.77 if i<3 else .48,.87 if i<3 else .68,1.17 if i<3 else .53)
        color(a,sand if i%2 else ochre)
    balloon=kids(B,'热气球')[0]
    loc(balloon,1247,(-2,-2,.16));loc(balloon,1296,(1,-2,1.31))
    for s in [-1,1]:
        for t in [-1,1]:
            column(balloon,bark,(s*.42,t*.42,.81),(s*.76,t*.76,1.66),.023)
            column(balloon,ochre,(s*.5,t*.5,.82),(-s*.5,t*.5,.82),.046)
    for z in [.23,.36,.49,.62]:
        pane(balloon,sand,0,-.51,z,.95,.06)
    for s in [-1,1]:
        for j in range(4):
            x=s*U(3.86,4.57);y=U(-3.46,.55);h=U(.52,1.45)
            post(B,pine,x,y,0,h,.087)
            for k in [-1,1]:
                strip(B,pine,[(x,y,h*.5),(x+k*.21,y,h*.55),(x+k*.24,y,h*U(.71,1.06))],.059)
    # VI. Branching fans grow behind the shoal, keeping the front channel open.
    for a in kids(Rf,'鹿角'):hide(a)
    back(Rf,blue,62)
    hills(Rf,steel,7.2,2.46,.86)
    for a in kids(Rf,'鱼'):
        for f,(x,y,z) in list(tracks[a]['location'].items()):
            loc(a,f,(.844*x,y,z))
    for i in range(22):
        x=U(-6.35,6.35);y=U(.96,6.3)
        h=U(1.3,4.53)
        m=R.choice([rose,ochre,red,wave])
        post(Rf,m,x,y,0,.83*h,.18,.066)
        for s in [-1,1]:
            for j in range(2):
                dx=U(.29,.89)*s;z=h*(.23+.34*j)
                strip(Rf,m,[(x,y,z),(x+.87*dx,y,z+.12*h),(x+dx,y,z+.29*h)],.076)
                post(Rf,m,x+.76*dx,y,z+.104*h,h*.27,.057,.039)
        post(Rf,m,x,y,.75*h,.24*h,.071,.034)
    for j in range(187):
        x=U(-6.9,6.9);y=U(-5.9,6)
        grass(Rf,x,y,U(.25,.73) if y<1 else U(.66,1.31))
    for j in range(87):
        x=U(-6,6);y=U(-4.66,5.73);z=U(.64,5.4);r=U(.025,.119)
        strip(Rf,fog if j%5==0 else wave,[(x+r*cos(i*tau/9),y,z+r*sin(i*tau/9)) for i in range(10)],.01)
    # VII. A red mill hub with blue timber framing and fields of poppies.
    def mill(o,x,y,h):
        rotor=kids(o,'风车')[0];rotor.scale=(.91,)*3
        rotor.location.y=y-.78
        for blade in kids(rotor,'翼'):
            for side in [-1,1]:
                pane(blade,bark,.16*side,-.069,.30*h,.046,.49*h)
            for j in range(6):
                pane(blade,bark,0,-.069,(.056+.095*j)*h,.34,.03)
        post(o,red,x,y,h*.83,.64,.55,.06,15)
        column(o,red,(x,y-.88,.9*h),(x,y,.9*h),.167,N=10)
        for z in [.07,.33,.61,.79]:post(o,bark,x,y,h*z,.076,.678-z*.389,N=16)
        for z in [.99,1.89,2.68]:
            r=.68-z*.091
            pane(o,bark,x,y-r,z,.36,.48);pane(o,glow,x,y-r-.01,z,.254,.33)
            pane(o,bark,x,y-r-.019,z,.024,.34)
    mill(H,0,-1,4);mill(V,-3,2,4.1)
    back(H,smoke2,17);hills(H,pine,7.69,2.69,.77)
    color(kids(H.parent,'内景地面')[0],herb)
    for i in range(14):fir(H,U(-6.7,6.7),U(3.52,6.37),U(1.41,3.7))
    def flower(o,x,y,h,m):
        post(o,pine,x,y,0,h,.019,N=4)
        for j in range(5):
            a=tau*j/5;u=.14*cos(a);v=.14*sin(a)
            face(o,m,[(x,y,h),(x+u+.36*v,y+v-.36*u,h+.026),(x+u,y+v,h+.11),(x+u-.36*v,y+v+.36*u,h+.026)])
        post(o,ochre,x,y,h,.064,.041,N=5)
    for i in range(400):
        x=U(-6.44,6.44);y=U(-6.74,3.36)
        if abs(x-.77*sin(y))<1:continue
        grass(H,x,y,U(.1,.49))
        if i%2:flower(H,x,y,U(.42,.7),R.choice([rose,red,cream,ochre]))
    # VIII. Northern lights reflected between floes.
    back(A,sky,144)
    color(kids(A.parent,'内景地面')[0],steel)
    ball('冰月',(4.1,7.63,4.32),(.91,.1,.91),fog,A,24)
    for j in range(7):mountain(A,-6+j*2,6.12,U(1.26,2.51),1.65,[steel,smoke,violet])
    for j in range(90):
        x=U(-6.75,6.75);y=U(-6.25,4.81)
        column(A,R.choice([wave,smoke2,smoke,pine]),(x,y,.021),(x+U(.25,.97),y,.021),U(.013,.035),N=4)
    # IX. Spin the habitat in its own plane. A world-axis spin hides it edge-on.
    back(S,sky,202)
    planet=ball('落日',(4.1,6.18,3.74),(1.62,1.05,1.62),rose,S,24)
    a=ring('行星环',(4.1,6.18,3.74),2.01,.104,ochre,S,48);a.rotation_euler=(.26,-.21,0)
    station=kids(S,'空间站')[0]
    tilt=obj('轨道倾角',None,(0,0,2.96),S)
    tilt.rotation_euler.x=.584
    station.parent=tilt;station.location=(0,0,0);station.scale=(.937,)*3
    for f,t in [(1425,.18),(1484,2.98)]:rot(station,f,(0,0,t))
    for a in kids(station,'太阳翼')+kids(station,'电线'):a.location.z+=.25
    for j in range(36):
        a=tau*j/36;x=4.42*cos(a);y=4.42*sin(a)
        if j%3==0:post(station,steel,x,y,-.45,.9,.35,N=10)
        post(station,glow if j%3 else fog,x,y,.33,.16,.097)
    ring('居住舱舷窗',(0,0,.44),1.08,.08,fog,station,32)
    # X. The orchard has a swept rail corridor and two clear lamp lanes.
    color(kids(V.parent,'内景地面')[0],herb)
    homes=[(2.83,2.58),(-3.52,-1.71),(3.65,-.59)]
    for prefix in ['农舍','屋顶','门']:
        for a,(x,y) in zip(kids(V,prefix),homes):
            a.location.x=x;a.location.y=y-(.72 if prefix=='门' else 0)
    for x,y in homes:
        for s in [-1,1]:
            u=x+s*.505
            pane(V,bark,u,y-.719,.61,.412,.56)
            pane(V,glow,u,y-.727,.61,.318,.405)
            pane(V,bark,u,y-.739,.61,.036,.41)
            pane(V,bark,u,y-.74,.65,.32,.037)
        post(V,bark,x+.53,y+.18,1.23,.66,.132,N=4)
        post(V,red,x+.53,y+.18,1.85,.135,.177,N=4)
        pane(V,moon,x,y-.78,.68,.25,.154)
    for n in ['杉','木','花','雏菊','草叶']:
        for a in kids(V,n):hide(a)
    for j in range(19):
        x=-6.7+j*.75;y=7.01-.02*x*x
        fir(V,x,y,min(2.88,U(1.36,3.45)))
    for j in range(1293):
        x=U(-7.66,7.66);y=U(-7.72,7.61);r=hypot(x,y)
        if 5.19<r<6.73 or any(abs(x-u)<.94 and abs(y-v)<.86 for u,v in homes):continue
        if abs(x)<1.65 and -2.43<y<3.23 or hypot(x+3,y-2)<.83:continue
        grass(V,x,y,U(.09,.33))
        if j%7==0:flower(V,x,y,U(.23,.48),R.choice([cream,red,ochre]))
    for light in kids(V,'居民灯'):
        x,y,z=light.location
        post(V,steel,x,y,0,.073,.175,.148)
        post(V,ochre,x,y,.516,.092,.124,.097)
        light.data=light.data.copy()
        for v in light.data.vertices:v.co*=.847
    # The keyboard has a recessed switch well. Keep the rear ledge used by the feet.
    base=D.objects['键床']
    rear=box('后沿模板',(0,0,0),(197,11.1,5),ns['black'],1.55)
    base.data=rear.data.copy()
    for p in base.data.vertices:p.co.y+=24.45
    D.objects.remove(rear,do_unlink=True)
    base.location.y=-12.85;base.scale.y=1.205
    box('键盘底座',(0,-12.85,.518),(197,72.3,1.036),ns['black'],.46)
    box('前排底托',(0,-29.35,2.89),(197,39.3,4.22),ns['black'],1.31)
    for s in [-1,1]:
        box('外框',(s*96.7,.17,2.72),(3.6,21.21,4.56),ns['black'],.66)
    for shaft in [a for a in D.objects if a.name.startswith('轴心')]:
        parent=min(ns['keyroots'],key=lambda b:(b.location-shaft.location).length)
        for f,(x,y,z) in tracks[parent]['location'].items():
            upper=4.42+z
            loc(shaft,f,(x,y,(upper+1)/2))
            sz(shaft,f,(1,1,max(.035,(upper-1)/4)))
    for (o,m),(verts,faces) in batches.items():
        mesh('袖珍 '+o.name+'·'+m.name,verts,faces,m,(0,0,0),o,False)



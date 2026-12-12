"""桌边的灯、纸上的愿望和等待第十一根蜡烛的铜环。由 film.py 在烘焙之前载入。"""
col('05 · 愿望')
art=random.Random(2046)
honey=mat('鎏金','e6a84d',.25,.81)
patina=mat('铜','9b4c22',.36,.68)
velvet=mat('夜蓝绒布','183445',.88)
filament=mat('钨丝','ffb34a',.24,glow=4.5)
pearl=mat('珠白','fff6da',.32,coat=.3)
rose=mat('朱砂','ab2824',.54)
starMat=mat('星纸','fddc81',.31,.47)
def sparkle(n, x,y,z,r,m,par):
    v=[(cos(j*pi/4)*r*(1 if j%2==0 else .29),0,sin(j*pi/4)*r*(1.45 if j%2==0 else .33)) for j in range(8)]
    return mesh(n,v,[tuple(range(8))],m,(x,y,z),par,False)
# The folded paper carries ten foil stars and a small blue star in the middle.
for i in range(11):
    x=(i-5)*5.14
    sparkle('箔星',x,-.36,16.86,.61 if i!=5 else 1.01,honey if i!=5 else trim,card)
for k in (-1,1):
    box('压金',(k*40,-.32,18),(.15,.05,30),honey,0,card)
    for z in [3,33]:box('装饰线',(0,-.34,z),(80,.04,.22),honey,0,card)
    for j in range(2):sparkle('小星',k*(34-3*j),-.4,10+j*2,1.5-.74*j,rose if j else honey,card)
# A walnut and brass lamp, cotton cord, two books, pencil and confetti on the desk.
for s,x0 in [(-1,-214),(1,238)]:
    cyl('灯座',(x0,-2,3.5),21,7,patina,b=1,seg=64)
    cyl('灯杆',(x0,-2,49),1.9,92,honey,b=.4)
    for z in [9,72,82]:cyl('箍',(x0,-2,z),3.1,1,honey,b=.26)
    cyl('灯罩',(x0,-2,96),31,42,cream,top=.62,b=1.1,seg=72)
    ring('灯缘',(x0,-2,75),30.7,.65,honey)
    ball('灯珠',(x0,-2,75),5,filament)
    for i in range(38):
        ang=tau*i/38;rod('灯棱',(x0+30.8*cos(ang),-2+30.8*sin(ang),75),(x0+19*cos(ang),-2+19*sin(ang),117),.24,paper)
for j in range(2):
    a=obj('书页',None,(-145+j*3,-58,4.9+j*10));a.rotation_euler.z=-.25+j*.11
    box('书芯',(0,0,0),(45,67,8.4),paper,.55,a)
    for z in [-4.45,4.45]:box('精装',(0,0,z),(47,69,.77),velvet if j else rose,.28,a)
    box('脊',(23,0,0),(1.6,69,9.7),velvet if j else rose,.7,a)
    for y in [-26,-24,24,26]:box('书金',(23.8,y,0),(.09,.61,8.97),honey,.025,a)
for j in range(3):
    pen=obj('彩笔',None,(-30+5*j,-118-j*5,2.75));pen.rotation_euler=(0,pi/2,-.19+j*.09)
    cyl('铅笔',(0,0,0),2.6,107,[rose,velvet,honey][j],pen,b=.15,seg=6)
    cyl('笔尖',(0,0,57),2.54,7.1,wood,pen,.16,seg=16)
    cyl('石墨',(0,0,61),.48,1.8,black,pen,.14,seg=10)
    for zz in [-51,-49,-47]:cyl('笔扣',(0,0,zz),2.68,.85,honey,pen,b=.1,seg=12)
# Braided light string, each socket trails a little below the wire.
cable=[(x,19.2,7.4+2.6*sin(x*.09)+1.4*sin(x*.13)) for x in range(-187,196,2)]
path('灯绳',cable,.32,patina)
for j in range(1,len(cable),7):
    x,y,z=cable[j]
    cyl('接头',(x,y,z-1.05),.81,2.1,honey,seg=10)
    ball('串灯',(x,y,z-2.64),(1.62,1.62,1.97),filament,seg=12)
for j in range(122):
    x=art.uniform(-173,185);y=art.uniform(-123,20)
    if (abs(x)<101 and y>-52) or (x-X)**2+(y-Y)**2<28**2:continue
    foil=box('彩箔',(x,y,.15),(art.uniform(.27,1.3),art.uniform(1.1,3.3),.14),art.choice([rose,honey,trim,starMat]),.022)
    foil.rotation_euler.z=art.uniform(0,tau)
# Glass lip, brass rims and visible under-key light.
for i,base in enumerate(keyroots):
    for y in (-8.27,8.27):
        box('折射边',(0,y,13.87),(16.35,.062,.062),steel,0,base)
        box('折射边',(y,0,13.87),(.062,16.35,.062),steel,0,base)
    l=box('键灯',(0,-8.78,7.04),(12.55,.13,.26),filament,.06,base)
    appear(l,T.KEYS[i][2],5,T.KEYS[i][4])
for tr in trains:
    for i in range(72):
        a=i*tau/72
        o=box('枕木',(5.95*cos(a),5.95*sin(a),.053),(1.03,.17,.09),ink,.018,tr);o.rotation_euler.z=a
    for c in [x for x in tr.children if x.name.startswith('车厢转向架')]:
        for u in [-.79,.79]:box('尾灯',(u,-6.394,.41),(.09,.07,.13),filament,.021,c)
for j in range(96):
    a=tau*art.random();r=art.uniform(3.1,5.35)
    x=r*cos(a);y=r*sin(a);h=art.uniform(.19,.55)
    rod('花枝',(x,y,0),(x+.07,y,h),.018,pine,meadow)
    ball('雏菊',(x+.07,y,h),(.092,.097,.051),art.choice([pearl,marigold,coral]),meadow,8)
for j in range(14):
    a=ball('飞沫',(0,0,0),art.uniform(.063,.165),water,keyroots[1],12)
    start=964+int(art.random()*8);dur=art.randrange(22,38);appear(a,start,3,start+dur)
    w=art.uniform(0,tau);h=art.uniform(1.3,4.6)
    for k in range(0,dur+2,2):
        u=k/dur;loc(a,start+k,((1+4*u)*cos(w),(1+4*u)*sin(w),7.12+4*h*u*(1-u)))
# The middle socket stays empty until the screen cursor fits into it.
for i,(x,y) in enumerate([(a.x-X,a.y-Y) for _,_,a in flights]+[(0,0)]):
    on=T.KEYS[i][5] if i<10 else 2360
    a=ring('烛台',(x,y,17.31),1.05 if i<10 else 1.42,.186,honey,cake)
    appear(a,on-35,9)
    if i<10:
        for j in range(3):
            a=ring('烫金蜡圈',(x,y,18.27+j*1.44),.765,.047,honey,cake,N=24)
            appear(a,on-11,6)
        for j in range(4):
            u=j*1.571+.32
            a=ball('蜡泪',(x+.703*cos(u),y+.703*sin(u),21.68),(.167,.166,.28+art.random()*.61),wax[i//2],cake,12)
            appear(a,on-6,8)
    else:
        a=cyl('空槽',(0,0,17.23),1.26,.12,patina,cake,b=.051);appear(a,2324,10)
        for j in range(12):
            u=tau*j/12
            a=ball('刻度',(2.28*cos(u),2.28*sin(u),17.25),(.118,.124,.09),honey,cake,10)
            appear(a,2328+j,6)
# Wire stars on the cake, curls of chocolate, a narrow ribbon.
for j in range(53):
    u=j*tau/53
    a=ball('糖珠',(16.76*cos(u),16.76*sin(u),17.72),(.42,.42,.41),honey if j%3==0 else pearl,cake,12)
    appear(a,2325+j//2,7)
for z in (4.86,5.7,10.74):
    a=ring('糖线',(0,0,z),18.578,.12,cream,cake);appear(a,2290,6)
for j in range(72):
    u=tau*art.random();rr=art.uniform(19.9,23.48)
    a=ball('碎屑',(rr*cos(u),rr*sin(u),2.705),(.115,.155,art.uniform(.09,.28)),crumb,cake,8)
    appear(a,2236+j%51,6)
# The sound icon sends two expanding rings out over the glass.
for i in range(2):
    halo=ring('声环',(106.1,11.31,40.16),3.53,.135,ice)
    halo.rotation_euler.x=pi/2
    f=3373+i*14;appear(halo,f,2,f+31)
    for j in range(3,31,3):sz(halo,f+j,1+j*.078)
# Final sparks are born at the eleventh wick, not at the camera.
for j in range(36):
    phi=art.uniform(0,tau);r=art.uniform(3,12);h=art.uniform(3.8,12.7)
    a=ball('蓝火星',(0,0,0),art.uniform(.065,.205),ice,seg=8)
    start=3061+j%7;appear(a,start,2,start+43)
    for k in range(0,44,3):
        u=k/43
        loc(a,start+k,(X+cos(phi)*r*u,Y+sin(phi)*r*u,26+u*h*2-u*u*h*1.67))
        sz(a,start+k,.04+sin(pi*u)**.64)


"""手作糖霜星盘。三个圆环复现贺卡中空着的那颗星。"""
def build(ns):
    from math import sin,cos,pi,tau
    from random import Random
    R=Random(62611)
    D,col,obj,box,ball,mat,ring,path,mesh,rod,appear,rot,sz,loc,card,cake,honey,patina,pearl,cream,ink,trim=map(ns.get,
       'D col obj box ball mat ring path mesh rod appear rot sz loc card cake honey patina pearl cream ink trim'.split())
    col('07 · 许愿星盘')
    china=mat('孔雀珐琅','125064',.33,.33)
    bright=mat('砂金','ffce69',.25,.72,.12)
    sugar=mat('蜜桃奶霜','ffd3af',.45)
    choc=mat('可可','441d25',.37)
    white=mat('杏仁糖','fff6d9',.47)
    # Raised and fluted brass socket on the cake.
    def insert(a,f=2330):
        appear(a,f,8)
        return a
    bezel=obj('天球仪',None,(0,0,17.265),cake)
    appear(bezel,2323,15)
    for r,w,m in [(1.59,.072,bright),(1.77,.085,china),(1.91,.065,bright),(2.81,.043,bright),(3.03,.024,patina)]:
        ring('表圈',(0,0,0),r,w,m,bezel)
    for j in range(48):
        a=tau*j/48;d=.16 if j%4 else .50
        rod('时标',((2.8-d)*cos(a),(2.8-d)*sin(a),0),(2.8*cos(a),2.8*sin(a),0),.033,patina,bezel)
        if j%6:continue
        v=[]
        for k in range(8):
            x=3.19+(.92 if k%2==0 else .34)*cos(tau*k/8);y=(.36 if k%2==0 else .14)*sin(tau*k/8)
            v.append((x*cos(a)-y*sin(a),y*cos(a)+x*sin(a),.006))
        mesh('罗盘星',v,[tuple(range(8))],bright,par=bezel,smooth=False)
    for f,r in [(1,0),(2340,0),(2607,pi/2),(2624,pi/2+.12),(2643,pi/2),(2990,pi/2),(3061,tau),(3090,tau+.13),(3200,tau)]:
        rot(bezel,f,(0,0,r))
    # A geometric dark-blue piping band with hand-applied four-pointed gold leaf.
    for z in (5.1,6.06):
        insert(ring('束带金线',(0,0,z),18.79,.071,bright,cake,N=144),2242)
    insert(ns['cyl']('宝蓝糖带',(0,0,5.58),18.76,.91,china,cake,b=.06,seg=144),2236)
    for j in range(52):
        a=tau*j/52;x,y=cos(a),sin(a)
        s=.36 if j%2==0 else .22
        v=[(18.78*x-s*y*cos(k*pi/4)*(.26 if k%2 else 1),18.78*y+s*x*cos(k*pi/4)*(.26 if k%2 else 1),5.58+s*sin(k*pi/4)*(.26 if k%2 else 1)) for k in range(8)]
        insert(mesh('金箔菱花',v,[tuple(range(8))],bright,par=cake,smooth=False),2246+j//4)
    for j in range(10):
        _,_,e=ns['flights'][j];x=e.x-ns['X'];y=e.y-ns['Y']
        frame=ns['T'].KEYS[j][5]
        points=[]
        for k in range(72):
            a=k*.235+j
            points.append((x+.774*cos(a),y+.774*sin(a),17.55+4.42*k/71))
        insert(path('铜糖丝',points,.027,bright,cake,res=1),frame-6)
    for j in range(6):
        phi=(j+.5)*tau/6
        x,y=14.4*cos(phi),14.4*sin(phi)
        for k in range(4):
            a=phi+k*tau/4
            t=ball('杏仁片',(x+cos(a)*.83,y+sin(a)*.83,17.5),(1.15,.45,.29),white if k%2 else sugar,cake,16)
            t.rotation_euler=(0,-.16,a)
            insert(t,2331+3*j+k)
        insert(ball('星糖',(x,y,17.84),.44,bright,cake,16),2337+3*j)
    # Small cutout between two concentric circles, echoed by the gnomon of the cake.
    for k in range(11):
        a=D.objects['箔星'+('.%03d'%k if k else '')]
        a.scale=(1.48,1,1.28) if k!=5 else (1.05,1,.96)
        if k==5:
            a.hide_render=True
            pts=[]
            for j in range(8):
                angle=j*pi/4
                pts.append((cos(angle)*(1.78 if not j%2 else .48),-.393,16.86+sin(angle)*(1.99 if not j%2 else .57)))
            path('留白',pts,.104,trim,card,True)
    for i in (-1,1):
        for j in (-1,1):
            # letterpress corner ornaments
            pts=[(i*(38.9-4*u),-.33,18+j*(13.77-.67*sin(pi*u))) for u in [k/22 for k in range(23)]]
            path('回纹',pts,.083,honey,card)
            pts=[(i*(38.9-.67*sin(pi*u)),-.33,18+j*(13.77-4*u)) for u in [k/22 for k in range(23)]]
            path('回纹',pts,.083,honey,card)
    # keep a single circular invitation key instead of the editing toolbar
    for n in ('编辑','笔','隔断','底板','输入'):
        D.objects[n].hide_render=True
    ui=D.objects['白色操作条']
    button=ns['cyl']('声纹键',(10,0,0),5.08,1.2,china,ui,b=.28,seg=64)
    button.rotation_euler.x=pi/2
    ring('声纹圈',(10,-.53,0),4.91,.135,bright,ui).rotation_euler.x=pi/2
    for c in ui.children:
        if c.name.startswith('语音波形'):
            c.data=c.data.copy();c.data.materials[0]=ns['ice']
    appear(ui,3358,8,3392)
    ns["sz"](ui,3383,1.)
    for ob in list(D.objects):
        if ob.name.startswith('年款'):ob.location.z=-9.
        if ob.name.startswith(('星屑','糖线')):ob.hide_render=True


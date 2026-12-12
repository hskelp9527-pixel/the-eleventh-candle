# The Eleventh Candle • build in factory-startup only
from pathlib import Path
import sys,os
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import studio as st
exec(compile((here/'studio.py').read_text('utf8').split("if __name__==")[0],str(here/'studio.py'),'exec'))
from collections import defaultdict
rng=random.Random(11122015);U=rng.uniform
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
final='2k' in args
rich='rich' in args or final
setup();device();palettes()
rigdata,cues=T.build();T.validate(rigdata,cues)
col('EC_SIGNAL_RIG')
for f,n,_,_ in cues:S.timeline_markers.new(n,frame=f)
tracks=defaultdict(dict)
def key(a,k,f,v):
    if type(v) in (int,float):v=[v]
    tracks[a].setdefault(k,{})[f]=tuple(v)
def loc(a,f,p):key(a,'location',f,p)
def rot(a,f,p):key(a,'rotation_euler',f,p)
def sz(a,f,s):key(a,'scale',f,(s,)*3 if type(s) in (int,float) else s)
def appear(a,f,dt=6,end=None):
    s=tuple(a.scale);sz(a,1,.00001);sz(a,f-1,.00001);sz(a,f+dt,s)
    if end:sz(a,end-1,s);sz(a,end,.00001)
def bake():
    for a,d in tracks.items():
        action=D.actions.new(a.name+'_60')
        anim=a.animation_data_create();anim.action=action;slot=action.slots.new(a.id_type,a.name);anim.action_slot=slot
        bag=action.layers.new('Act').strips.new(type='KEYFRAME').channelbags.new(slot)
        for path,vals in d.items():
            ks=sorted(vals)
            for i in range(len(vals[ks[0]])):
                v=[(k,vals[k][i]) for k in ks];v=[x for j,x in enumerate(v) if j==0 or j==len(v)-1 or v[j-1][1]!=x[1] or v[j+1][1]!=x[1]]
                c=bag.fcurves.new(path,index=i);c.keyframe_points.add(len(v));c.keyframe_points.foreach_set('co',[z for pair in v for z in pair])
                for x in c.keyframe_points:x.interpolation='LINEAR'
                c.update()
def clamp(x):return min(1,max(0,x))
def ease(x):
    x=clamp(x);return x*x*(3-2*x)
def tween(f,*pts):
    if f<=pts[0][0]:return pts[0][1]
    for (a,x),(b,y) in zip(pts,pts[1:]):
        if f<=b:
            t=ease((f-a)/(b-a));return x+(y-x)*t
    return pts[-1][1]
def poses(f,*pts):return V([tween(f,*[(k,x[i]) for k,*x in pts]) for i in range(len(pts[0])-1)])
for name,props in rigdata.items():
    sign=obj(name)
    for prop,curve in props.items():
        sign[prop]=float(curve[0][1])
        for f,val in curve:key(sign,'["'+prop+'"]',f,val)
def gate():
    g=D.node_groups.new('玻璃界面 • 世界坐标投影','GeometryNodeTree')
    for a in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=a,socket_type='NodeSocketGeometry')
    new=g.nodes.new;ln=g.links.new
    gi=new('NodeGroupInput');go=new('NodeGroupOutput');inf=new('GeometryNodeObjectInfo');ln(new('GeometryNodeSelfObject').outputs[0],inf.inputs[0])
    tp=new('FunctionNodeTransformPoint');ln(new('GeometryNodeInputPosition').outputs[0],tp.inputs[0]);ln(inf.outputs[0],tp.inputs[1])
    sp=new('ShaderNodeSeparateXYZ');ln(tp.outputs[0],sp.inputs[0])
    at=new('ShaderNodeMath');at.operation='SUBTRACT';at.inputs[1].default_value=25;ln(sp.outputs[1],at.inputs[0])
    mx=new('ShaderNodeMath');mx.operation='MAXIMUM';mx.inputs[1].default_value=0;ln(at.outputs[0],mx.inputs[0])
    mult=new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=-.993;ln(mx.outputs[0],mult.inputs[0])
    cv=new('ShaderNodeCombineXYZ');ln(mult.outputs[0],cv.inputs[1]);plus=new('ShaderNodeVectorMath');ln(tp.outputs[0],plus.inputs[0]);ln(cv.outputs[0],plus.inputs[1])
    inv=new('FunctionNodeInvertMatrix');ln(inf.outputs[0],inv.inputs[0]);rel=new('FunctionNodeTransformPoint');ln(plus.outputs[0],rel.inputs[0]);ln(inv.outputs[0],rel.inputs[1])
    setp=new('GeometryNodeSetPosition');ln(gi.outputs[0],setp.inputs['Geometry']);ln(rel.outputs[0],setp.inputs['Position']);ln(setp.outputs[0],go.inputs[0])
    for a in list(cl.objects):
        if a.type=='MESH':a.modifiers.new('Screen plane','NODES').node_group=g
root,ar,compress,head,bar=rig(rich)
home=bar.location.copy()
# Look, register, then move. A brief compression of the LED reads as a blink.
eye_led=D.objects['Chevron']
for k,x,z in [(1,1,.86),(53,1,1),(81,.94,1.17),(126,1,1),(152,1,.89),(167,1,1.07),(214,1,1),(414,.98,.91),(464,1,.98),(489,1.06,.69),(528,1,1.09),(584,.99,.92),(645,.93,1.16),(671,1.04,1.14),(701,1.05,.72),(747,.97,.93),(765,1,1.1),(809,1,1),(951,1.02,.94),(987,.91,1.18),(1017,.99,.6),(1063,1,1.02),(1168,1,1.14),(1223,1,1),(1650,1,1),(1818,.98,.84),(1884,1,1.13),(1940,1,1.05),(2021,.95,1.13),(2257,1.02,1.08),(2346,1,.93),(2582,1,.97),(2632,1.09,.67),(2645,.99,1.14),(2730,1,.97),(2763,1.08,.67),(2812,.92,1.19),(2860,1,1),(2901,.96,1.12),(3015,1,1),(3057,1.09,.75),(3069,.91,1.14),(3138,1,1),(3186,1,.95),(3211,1.08,.52),(3248,1,1),(3358,1,.92),(3410,1,1.05),(3514,.95,1.15),(3547,1,1.03),(3572,.98,1.1),(3596,1,1)]:
    sz(eye_led,k,(x,1,z))
for k in [95,186,461,555,682,732,1024,1181,1860,2271,2419,2737,2846,3086,3337,3556]:
    for d,w,h in [(-6,1,1),(-2,1.04,.24),(0,1.087,.153),(2,1.085,.17),(6,.955,1.08),(10,1,1)]:
        sz(eye_led,k+d,(w,1,h))

hairs=D.objects['轮廓短毛']
breeze=hairs.shape_key_add(name='吹拂')
for n in range(2,len(breeze.data),3):
    p=breeze.data[n].co
    ramp=clamp((p.z+9)/19)
    p.y+=ramp*(.091+.042*sin(14*p.x));p.z-=ramp*.038
for k,v0 in [(1,0),(3426,0),(3431,1),(3439,.55),(3442,.81),(3454,.28),(3470,.41),(3486,0)]:
    key(breeze.id_data,'key_blocks["吹拂"].value',k,v0)
water=mat('凝水','ace0ff',.085,.18,trans=.74,coat=.42)
drop=ball('湾 • 残留',(-8.27,-14.16,-9.22),(1.2,.48,1.3),water,head)
appear(drop,995,1);sz(drop,1014,(1,1,1));sz(drop,1040,(1.66,.8,.4))
for j in range(8):
    x=-7+U(-2.6,2.6);a=ball('水痕',(x,-14.12,-8.1+U(-1,1)),(.15,.10,U(.14,.52)),water,head,12);appear(a,1016+j)
shins=[ball('靴筒延展',(0,0,0),(2.79,2.82,1),rub,root,28) for _ in range(2)]
for sh in shins:sh.rotation_mode='QUATERNION';sz(sh,1,.00001);sz(sh,605,.00001);sz(sh,685,.00001)
gate()
side=obj('侧面审查',D.cameras.new('Side'));side.data.lens=66;side.location=(21,-20,62);side.rotation_euler=(V((-76,21,64))-side.location).to_track_quat('-Z','Y').to_euler()
col('02 · 夜雨工作台')
wood=tex(mat('榉木','ad7b52',.49),.55,.23,.07,'94654a','e0b583',(.065,1,2))
box('木桌',(0,0,-5),(1400,790,10),wood,2)
ink=mat('墨水','5d302a',.66);paper=tex(mat('棉纸','fae7cb',.7),9,.17,.02)
for j in range(4):
    path('咖啡印',[(72+(34+j*.23+U(-.09,.09))*cos(i*.035),-89+(34+j*.23)*sin(i*.035),.023) for i in range(18+j*2,169)],.052,ink,res=1)
for i in range(66):
    a=box('纸屑',(U(-172,185),U(-110,-54),.12),(U(.5,2.1),U(.25,.8),.12),paper);a.rotation_euler.z=U(0,6)
card=obj('卡片',None,(-75,-84,.3));card.rotation_euler.x=rad(57)
box('贺卡',(0,0,18),(87,.54,36),paper,.24,card)
font='C:/Windows/Fonts/Inkfree.ttf'
label('手写上','Happy 11th Birthday,',(0,-.36,23.7),72,ink,card,font=font)
label('手写下','OpenAI!',(0,-.36,10.5),34,ink,card,font=font)
# Fold on the far side of the ridge. The second inscription faces the glass.
backcard=obj('卡片背页',None,(0,0,36),card);backcard.rotation_euler.x=rad(65);backcard.scale.z=.55
box('背页',(0,0,-18),(87,.48,36),paper,.22,backcard)
for line,z,width in [('Happy 11th Birthday,',-12,71),('OpenAI!',-25,34)]:
    a=label('背页字',line,(0,.32,z),width,ink,backcard,font=font);a.rotation_euler.z=pi
for z in [3,33]:box('烫边',(0,-.3,z),(80,.05,.18),ink,0,card)
for f,r in [(1,57),(3427,57),(3440,61),(3451,54),(3480,58),(3512,57)]:
    rot(card,f,(rad(-r),0,0))
    rot(backcard,f,(rad(r+8),0,0))
    sz(backcard,f,(1,1,cos(rad(r))/cos(rad(8))))
screen=mat('屏幕','0b172a',.076,.48,.045,coat=.61)
box('显示器',(0,29,146),(460,6,196),black,2.8)
box('玻璃底',(0,25.97,149),(453,.77,193),screen,.31)
box('边框',(0,24.1,49.75),(459,4,4.65),black,.96)
box('下沿金属线',(0,22.08,48.1),(456,.2,.32),steel,.09)
for i in range(13):
    path('指纹',[(-103+(2+i*.26)*cos(.09*x),25.54,75+(3+i*.34)*sin(.09*x)) for x in range(3+i,54-i)],.026,transparent(mat('指印'+str(i),'7d8394',.52),.85),res=1)
ui=obj('白色操作条',None,(96,12.6,40.2));pillow('底板',(0,0,0),33,10,1,4.5,snow,ui,.05)
path('编辑',[(-6,-.66,-1.9),(-10,-.66,-1.9),(-10,-.66,2),(-8,-.66,2)],.31,black,ui)
path('笔',[(-8.7,-.66,-.7),(-5.9,-.66,2.2)],.48,black,ui)
box('隔断',(0,-.68,0),(.15,.05,5.6),trim,0,ui)
for j in range(5):
    a=box('语音波形',(7.9+j*1.13,-.82,0),(.68,.25,[1.65,3.6,5,3.15,1.6][j]),black,.12,ui)
    for f in range(3366,3455,3):sz(a,f,(1,1,1+.42*sin((f-3366)*.3+j)*sin(pi*(f-3366)/90)))
lcd=mat('显示暖白','fff1cf',.42,glow=1.7)
greeting=obj('祝福',None,(110,24,87));appear(greeting,3121,19)
label('标题','Happy 11th Birthday, OpenAI!',(0,0,4),144,lcd,greeting,font='C:/Windows/Fonts/georgia.ttf')
label('年款','2015–2026',(0,0,-8),36,lcd,greeting,font='C:/Windows/Fonts/georgia.ttf')
qw=label('输入','qw',(-50,24,65),16,ice);appear(qw,685,1,841)
light('显示器冷光',(-70,12,131),'b3d7ff',172000,129,(0,-40,0))
light('暖光 • 台灯',(184,-49,123),'ffcd93',293000,98,(45,-24,12))
light('窗光',(-112,-96,139),'cee1ff',289000,127,(-58,0,21))
light('镜面长窗',(2,-143,74),'c1dbff',94000,85,(0,0,25))
light('逆光',(110,19,110),'94caff',134000,58,(112,-30,30))
for j in range(4):
    a=box('窗格',(-115+j*58,-184,110),(53,.65,121),mat('窗格光'+str(j),'c2dfff',.45,glow=1.4));a.visible_camera=False
for k in range(3):
    city=mat('远灯'+str(k),['fdac62','66b9fc','ffd996'][k],glow=3)
    for j in range(24):ball('散景',(U(-450,450),U(190,255),U(5,175)),U(1.5,6),city,seg=10)
for j in range(55):
    p=V((U(-283,283),120,U(18,150)));w=U(.3,1.4);a=ball('雨',(p.x,120,p.z),(w,.7*w,w*1.7),water,seg=12)
    loc(a,1,p);loc(a,3600,p+V((U(-3,3),0,-U(4,95))))
col('03 · 键盘')
cap=tex(mat('PBT','39465c',.57),13,.25,.017);legend=mat('镭刻','e3e7ee',.46,glow=.25)
box('键床',(0,-19,2.5),(197,60,5),black,2.3)
for row,letters in enumerate(['QWERTYUIOP','ASDFGHJKL;']):
    for i,ch in enumerate(letters):
        if ch in T.LETTERS:continue
        base=obj('轴 '+ch,None,(-85.5+i*19+4.7*row,-19*(row+1),0))
        box('键柱',(0,0,6),(15,15,5),black,1,base);box(ch,(0,0,10.5),(17.8,17.8,7),cap,1.65,base)
        label('字符',ch,(0,0,14.07),3.8,legend,base,False)
        label('前缘刻字',ch,(0,-8.96,10.52),2.7,legend,base,True)
        if row==0 and i<2:
            for f,z in [(1,0),(680,0),(685,-3),(691,-1.6),(699,.38),(706,0)]:loc(base,f,(-85.5+i*19,-19,z))
for i,ch in enumerate('1234567890'):
    if ch in T.LETTERS:continue
    base=obj('轴 '+ch,None,(-85.5+i*19,0,0))
    box('键柱',(0,0,6),(15,15,5),black,1,base)
    box('普通键 '+ch,(0,0,10.5),(17.8,17.8,7),cap,1.65,base)
    label('字符',ch,(0,0,14.07),3.8,legend,base,False)
    label('前缘刻字',ch,(0,-8.96,10.52),2.7,legend,base,True)
jade=mat('草','57a957',.65);pine=mat('针叶','176565',.63);coral=mat('珊瑚','ee6352',.46)
marigold=mat('金盏','ffc336',.46);ocean=mat('海湾','096c9d',.23,.16,coat=.35);violet=mat('深空','303460',.45)
berry=mat('车厢','cb3134',.28,.1,coat=.34)
keyroots=[];tokens=[];trains=[]
def tree(par,x,y,h):
    cyl('木',(x,y,h*.25),h*.063,h*.5,ink,par,seg=8)
    for i in range(3):cyl('杉',(x,y,h*(.39+i*.18)),h*(.27-.046*i),h*.53,pine if i!=1 else jade,par,.025,seg=9)
def fan(par,x,y,h):
    cyl('塔',(x,y,h*.43),.65,h*.86,paper,par,.48,seg=16);rotor=obj('风车',None,(x,y-.6,h*.9),par)
    for k in range(4):
        a=obj('翼',None,(0,0,0),rotor);a.rotation_euler.y=pi*k/2
        box('白漆',(0,0,h*.3),(.32,.11,h*.49),snow,.028,a)
        if k==2:box('剥落',(.1,-.062,h*.44),(.12,.022,.18),ink,0,a)
    rot(rotor,1,(0,0,0));rot(rotor,3600,(0,60,0));ball('轮毂',(0,-.13,0),.23,berry,rotor,12)
def train(par,center):
    tr=obj('列车轨道',None,center,par);trains.append(tr)
    for rr in (5.6,6.3):ring('钢轨',(0,0,.07),rr,.055,steel,tr)
    for j in range(4):
        t=obj('车厢转向架',None,(0,0,0),tr)
        box('尾车' if j==3 else '列车',(0,-5.95,.59),(1.71,.84,.85),berry if j==3 else paper,.115,t)
        box('车顶',(0,-5.95,1.04),(1.79,.94,.13),black,.045,t)
        for x in (-.46,0,.46):
            box('窗',(x,-5.95,.67),(.33,.87,.31),gold,.05,t)
            if x:cyl('轮',(x,-5.95,.22),.19,.96,black,t,seg=12).rotation_euler.x=pi/2
        for f in (1,3600):rot(t,f,(0,0,(f-1561)*.017+(3-j)*.34))
for i,row in enumerate(T.KEYS):
    name,world,down,note,take,lightf,out=row;x,ky=T.CENTRES[i]
    base=obj('键 '+name,None,(x,ky,0));keyroots.append(base)
    for f,d in rigdata[T.ident(row)]['press']:loc(base,f,(x,ky,-3*d))
    cyl('轴心',(x,ky,4),3.4,4,steel);box('轴座',(0,0,5.5),(17.7,17.7,2.45),black,.8,base)
    box('内景地面',(0,0,6.72),(16.2,16.2,.64),[jade,ocean,black,snow,marigold,ocean,jade,violet,black,jade][i],.28,base)
    for j in [-1,1]:
        box('侧壁',(j*8.44,0,10),(.64,17.26,6.4),crystal,.25,base)
        box('侧壁',(0,j*8.44,10),(16.3,.64,6.4),crystal,.25,base)
    box('键顶',(0,0,13.48),(17.64,17.64,1.04),crystal,.48,base)
    label('数字 '+name,T.LETTERS[i],(0,0,14.058),3.65,legend,base,False)
    # Matte caps lift their blackout after contact, revealing a tiny vitrine.
    cap0=box('哑光键 '+name,(0,0,10.43),(17.82,17.82,7.12),cap,1.04,base)
    for t,k in [(1,1.),(down,1.),(down+2,.975),(down+6,.00001)]:sz(cap0,t,k)
    cut=mat('键圈 '+name,'ffd887' if i%2==0 else '7beaff',.29,glow=2.6)
    ringpts=[]
    for corner in range(4):
        for s in range(17):
            ang=(corner+s/16)*pi/2
            ringpts.append(((7.55 if corner in (0,3) else -7.55)+1.21*cos(ang),(7.55 if corner in (0,1) else -7.55)+1.21*sin(ang),0))
    edge=path('节拍灯 '+name,ringpts,.135,cut,base,True);edge.location.z=13.82
    sz(edge,1,.00001)
    for t,p,j in T.NOTES:
        if j!=i:continue
        for dt,s in [(0,.00001),(1,.946),(3,1),(12,1),(17,.00001)]:sz(edge,t+dt,s)
    label('键前 '+name,T.LETTERS[i],(0,-8.99,10.52),2.7,legend,base,True)
    w=obj(world,None,(0,0,7.06),base)
    pt=ball('信使 '+name,(x+5,ky-5,14.8),.94,gold);tokens.append(pt);appear(pt,down,8,lightf)
    l=light('微光',(3,-3,4),['ffe29d','66d9ff','ffbe6d','daedff','ffda71','48ddff','ff995d','78ffdf','a798ff','ffed92'][i],0,2,None,w)
    for f,e in [(1,0),(down-(90 if i==0 else 4),0),(down,54),(down+75,14)]:key(l.data,'energy',f,e)
    if i==0:
        for j in range(29):
            a=obj('风杉',None,((1 if j%2 else -1)*U(1.6,6.6),U(-6,6),0),w);tree(a,0,0,U(1.7,5.1))
            for f,z in [(836,0),(860,(-1)**j*.25),(888,0)]:rot(a,f,(0,z,0))
        for j in range(12):
            a=ball('萤火',(0,0,0),.15,gold,w,10);loc(a,842+j, (U(-1,1),5,.7));loc(a,910+j,(U(-1,1),-4,U(3,5.5)))
    if i==1:
        whale=obj('鲸',None,(0,0,0),w)
        ball('鲸背',(0,0,0),(3.3,1.23,1.3),trim,whale);ball('腹',(0,0,-.54),(3.07,1.11,.92),snow,whale)
        for j in [-1,1]:ball('鲸尾',(-3.34,.71*j,.58),(.84,1.15,.24),trim,whale)
        ball('鳍',(.54,-1.2,-.26),(.94,.48,.32),trim,whale);ball('瞳',(1.95,-1,.28),.16,black,whale)
        for f,z,ang in [(961,-1.25,-.4),(985,3.4,-.24),(1001,2,.5),(1024,-1,.8)]:loc(whale,f,((f-984)*.115,0,z));rot(whale,f,(0,ang,0))
        for j in range(3):ring('波纹',(0,0,.1),3.7+j*.78,.061,ice,w)
    if i==2:
        for j in range(13):
            x1=U(-4.2,4.2);y=U(-1.5,5);h=U(1.7,5.5)
            box('楼',(x1,y,h/2),(1.5,1.25,h),violet,.09,w)
            for k in range(3):appear(box('点灯',(x1,y-.64,h-.56-.42*k),(1,.09,.2),gold,0,w),1081+j*3,2)
        train(w,(0,0,0))
    if i==3:
        for j in range(6):cyl('山',(U(-5,5),U(-1,5),2.4),U(2,3.7),U(3,5.6),snow,w,.02,seg=7)
        rod('缆线',(-7,-3,3),(7,-3,5),.054,black,w);a=box('缆车',(0,0,0),(2,1.5,1.5),berry,.26,w);loc(a,1200,(-6,-3,2.2));loc(a,1261,(5,-3,3.8))
        if final:
            for j in (-1,1):box('车窗',(.44*j,-.75,.18),(.68,.021,.64),violet,.01,a)
            rod('吊杆',(0,0,.41),(0,0,1.12),.061,black,a)
            box('顶棚',(0,0,.72),(2.12,1.6,.166),ink,.066,a)
    if i==4:
        for j in range(5):ball('沙丘',(U(-4,4),U(-4,3),0),(3.5,3,1.6),marigold,w)
        a=obj('热气球',None,(0,0,0),w)
        for j in range(10):ball('气囊',(.94*cos(.628*j),.94*sin(.628*j),2.7),(.87,.86,1.78),coral if j%2 else snow,a,16)
        box('篮',(0,0,.45),(1,1,.85),ink,.1,a);loc(a,1247,(-2,-2,-.5));loc(a,1296,(1,-2,1.4))
    if i==5:
        for j in range(18):
            x1=U(-6,6);y=U(-5,4);h=U(1.2,4);path('鹿角',[(x1,y,0),(x1,y,h*.6),(x1+.64,y,h)],.18,coral,w)
        for j in range(6):
            a=ball('鱼',(0,0,0),(.79,.283,.391),marigold if j%2 or not final else coral,w,20)
            ph=j*2.37
            for f in range(1290,1352,3):
                u=(f-1290)/60;loc(a,f,(-5.7+11.4*u+2.05*sin(ph),-2.7+2.1*cos(ph),2.87+1.45*sin(ph+1.84*u)+.09*sin(u*14)))
                rot(a,f,(0,.19*cos(ph+1.84*u),.27*sin(u*11+ph)))
            if final:
                for sign in [-1,1]:
                    h=ball('尾鳍',(-.847,0,.155*sign),(.347,.07,.165),coral,a,12);h.rotation_euler.y=sign*.48
                ball('鱼眼',(.41,-.233,.078),.082,black,a,10)
                ball('眼光',(.437,-.299,.095),.027,snow,a,8)
    if i==6:fan(w,0,-1,4);tree(w,-4,2,3.3);tree(w,4.7,-2,3.9)
    if i==7:
        for j in range(4):
            a=path('极光',[(x*.4,1+j*.8,3+j*.45+sin(x*.24+j*.58)) for x in range(-17,18)],.18,ice if j%2 else jade,w);loc(a,1380,(0,0,-2));loc(a,1425,(0,0,.2))
        for j in range(6):ball('冰浮',(U(-6,6),U(-5,0),0),(1.6,1.2,.33),snow,w,12)
    if i==8:
        a=obj('空间站',None,(0,0,2.7),w);ring('环',(0,0,0),4.42,.34,snow,a)
        ball('舱室',(0,0,0),1.16,steel,a)
        for j in range(6):rod('辐条',(0,0,0),(4.42*cos(j*pi/3),4.42*sin(j*pi/3),0),.2,ice,a)
        rot(a,1425,(.48,0,0));rot(a,1484,(.65,0,2.8))
        if final:
            for u in [-1,1]:
                panel=box('太阳翼',(u*2.64,0,0),(2.1,.88,.12),violet,.03,a)
                for z in (-.36,0,.36):box('电线',(u*2.64,z,.077),(2.13,.037,.04),gold,0,a)
                for j in (-1,0,1):box('电线',(u*2.64+j*.58,0,.079),(.038,.93,.04),gold,0,a)
            for k in range(22):
                angle=k*2.4;ball('星系',(6.22*cos(angle),4.8+1.9*sin(angle),.9+(k*1.11)%4),.034+(k%4)*.017,ice,w,8)
    if i==9:
        meadow=w;train(w,(0,0,0));fan(w,-3,2,4.1)
        for x1,y in [(3,3.5),(-4,-2.2),(4,-1)]:
            box('农舍',(x1,y,.62),(1.62,1.42,1.24),paper,.06,w);cyl('屋顶',(x1,y,1.49),1.52,.96,berry,w,.001,seg=4).rotation_euler.z=pi*.25
            box('门',(x1,y-.72,.44),(.47,.1,.84),ink,0,w)
        for j in range(28):tree(w,U(-6.95,6.9),U(5.4,6.85),U(1,3.8))
        grass=[];fl=[]
        for j in range(3200 if rich else 980):
            x1=U(-7.8,7.8);y=U(-7.8,7.8);h=U(.09,.47)
            if 5.35<sqrt(x1*x1+y*y)<6.55:continue
            k=len(grass);grass.extend([(x1-.033,y,0),(x1+.033,y,0),(x1+.077,y+.06,h)]);fl.append((k,k+1,k+2))
            if j%31==0:ball('花',(x1,y,h),(.105,.1,.075),paper if j%3 else marigold,w,8)
        mesh('草叶',grass,fl,mat('金麦','c2c950'),(0,0,0),w,False)
        for x1 in (-1.33,1.33):
            for j in range(18):
                y=2.9-j*.36 if j<15 else 2.9-(j-14)*.32;xx=x1 if j<15 else x1-(j-14)*.34
                a=ball('居民灯',(xx,y,.77),.194,gold,w,12);appear(a,1984+j*4,5)
                # The little lights rise above their keepers and hang as a vertical 11.
                for frame0 in [2018,2029,2038,2048,2058,2068,2084,2101,2131,2158]:
                    v=ease((frame0-2022-j*.65)/48)
                    drift=sin(pi*v)*.14*sin(j*.31)
                    loc(a,frame0,(xx+drift, y*(1-v)+.18*v, .77+v*(.33+(y+2.18)*.785)+.021*v*sin(frame0*.085+xx)))
                cyl('居民',(xx,y,.29),.136,.53,ink,w,.66,seg=8)
col('04 · 十一')
X,Y=130,-23
cake=obj('装配台',None,(X,Y,0));rot(cake,2170,(0,0,-tau));rot(cake,2350,(0,0,0))
porc=mat('瓷','ebe8da',.21,coat=.32);brass=mat('镀金','efb056',.23,.78)
cyl('瓷碟',(0,0,1.41),25,2.3,porc,cake,b=.72,seg=128);ring('金线',(0,0,2.61),23.6,.19,brass,cake)
crumb=tex(mat('蜂蜜胚','da8f4e',.7,sub=.12),3.2,.72,.25,'a75626','ffd792')
cream=tex(mat('奶油','ffebd4',.55,sub=.16),5,.24,.034,'f0c8a4','fff7e4')
jam=mat('果酱','b32230',.24,sub=.16)
exec(compile((here/'甜点.py').read_text('utf8'),str(here/'甜点.py'),'exec'))
# A low, linen-covered notebook puts the mirror close to the height of the icing.
cover=tex(mat('布封','33466a',.65),9,.13,.02)
box('记事本内页',(101,-83,7.48),(33,61,13.9),paper,1.02)
for z0 in (.56,14.64):box('书封',(101,-83,z0),(34,62,.82),cover,.38)
box('书脊',(84.4,-83,7.56),(1.3,62,14.35),cover,.64)
for zz in (4.67,6.1,9.6,12.2):box('页线',(101,-113.57,zz),(32,.08,.08),ink)
spoon=obj('甜点勺',None,(104,-66,18.45));spoon.rotation_euler=(rad(-5),rad(6),rad(-10))
bowl=ball('凸勺背',(0,0,0),(8.5,12,2.1),mat('镜银','dee8ff',.035,1),spoon,64)
handle=box('勺柄',(0,-28,-7.41),(4.3,38,1.1),steel,.53,spoon);handle.rotation_euler.x=rad(14.8)
wick=mat('炭','291c24');wax=[mat('蜡 '+str(i),c,.4,sub=.14) for i,c in enumerate(['f2a16a','ffc89d','ceedeb','ffe1ad','dd987b'])]
fire=transparent(mat('焰缘','ff811d',.35,glow=6),.23)
whitecore=mat('明芯','ffe396',.39,glow=10)
smokemat=transparent(mat('细烟','bebed5',.86,glow=.13),.83)
flights=[]
for i in range(11):
    center=i==10
    if not center:
        row=T.KEYS[i];name,world,down,note,take,lightf,out=row
        x=(-1 if i%2==0 else 1)*[6.35,9.45,10.55,9.45,6.35][i//2];y=-9.75+(i//2)*4.87
        a=cyl('蜡 '+name,(x,y,19.68),.77,5.14,wax[i//2],cake,b=.13,seg=28);appear(a,lightf-25,19)
        a=cyl('芯 '+name,(x,y,22.59),.107,1,wick,cake,seg=10);appear(a,lightf-7,6)
        z=22.83;pt=tokens[i];A=V((T.CENTRES[i][0]+5,T.CENTRES[i][1]-5,14.8));E=V((X+x,Y+y,z+.5));M=(A+E)*.5+V((0,12*sin(i*1.4),74+4.5*i))
        flights.append((A,M,E))
        for f in list(range(take,lightf,4))+[lightf]:
            t=(f-take)/(lightf-take);loc(pt,f,A*(1-t)**2+2*M*t*(1-t)+E*t*t)
        for j in range(1,6):
            a=ball('星屑',(0,0,0),.59-j*.09,gold,seg=10);appear(a,take+j*2,3,lightf)
            for f in range(take+j*2,lightf+4,8):
                t=clamp((f-take-j*2)/(lightf-take));loc(a,f,A*(1-t)**2+2*M*t*(1-t)+E*t*t)
    else:x=y=0;z=23.56;lightf=3061;out=3496
    a=obj('火焰 %02d'%(i+1),None,(X+x,Y+y,z))
    v=[]
    for j in range(17):
        u=j/16;r=(sin(pi*u)**.67)*(1.23-.88*u)+.009
        for k in range(18):
            ang=k*tau/18;v.append((cos(ang)*r+.38*u*u,sin(ang)*r,3.95*u))
    shape=mesh('外焰',v,gridfaces(18,17),cyan if center else fire,(0,0,0),a)
    shape.visible_shadow=False
    ball('亮焰',(0,-.14,1.13),(.58,.6,1.2),ice if center else whitecore,a,16).visible_shadow=False
    ll=light('蓝光源' if center else '烛光',(0,0,1.42),'39bcff' if center else 'ff963e',0,.97,None,a)
    power=64 if center else 12
    for f,vv in [(1,0),(lightf-1,0),(lightf,1),(out-4,1),(out,0)]:key(ll.data,'energy',f,power*vv)
    appear(a,lightf,0);sz(a,out,.00001)
    for f in list(range(lightf,out-4,5))+[out-4]:
        wind=ease((f-3427-i*2)/12);rot(a,f,(-1.29*wind,.068*sin(f*.113+i*3),0));sz(a,f,(1,1,1+.068*sin(f*.26+i)+wind*.3))
    smoke=obj('烟丝 %02d'%i,None,(X+x,Y+y,z));appear(smoke,out,0)
    for j in range(2):
        path('袅袅',[(.11*j+.063*k*sin(k*.25+i+.2*j),.087*k+.65*sin(.3*k+i),.43*k*(1+.19*sin(i*5.6))) for k in range(36)],.09+.021*j,smokemat,smoke,res=2)
    for f in range(out,3610,5):
        dt=(f-out)/60;sz(smoke,f,(.48+dt*.28,.56+dt*.21,.01+dt*.65));rot(smoke,f,(-.43*exp(-dt*2),.12*sin(dt*4+i),dt*.56))
    if center:blue_flame=a;blue_light=ll
if final:exec(compile((here/'美术.py').read_text('utf8'),str(here/'美术.py'),'exec'))
def global_pose(f):
    pos=poses(f,(1,-76,42,56),(230,-76,40.6,55),(415,-76,38,54),(486,-76,30,54),(527,-76,31,54),(565,-76,23,55),(603,-76,15,59),(642,-76,1,59),(646,-76,-1,58),(680,-76,-19,14),(685,-76,-19,11),(699,-76,-19,14.38),(711,-76,-19,14))
    nod=tween(f,(1,0),(96,.22),(199,.13),(257,.43),(352,.1),(422,.3),(550,.13),(645,-.06),(685,-.19),(723,.13),(791,.24))
    roll=.035*sin(f*.036);yaw=tween(f,(1,.07),(122,-.13),(300,0),(351,-.32),(404,.12),(483,.15),(523,.03),(576,1.13),(614,1.01),(662,-.05),(735,.1),(781,-.52))
    bounce=0;air=0;step=0;tip=0
    if 609<=f<=646:pos.y=15-(f-609)*16/37
    if 646<=f<=680:
        u=(f-646)/34;pos.z=58-44*u*u;pos.y=-1-18*u
    if f>=792:
        yaw=.17;nod=.16;pos=V((-76,-19,14))
        for i,row in enumerate(T.KEYS):
            keyx=-85.5+i*19;down=row[2];jump=down-(34 if i<3 else 31)
            if f<jump:
                bounce=-2.1*ease((f-jump+9)/9);break
            if f<down-5:
                u=(f-jump)/(down-5-jump);air=4*u*(1-u);pos=pos.lerp(V((keyx,0,14)),u);pos.z+=air*(12 if i<3 else 9.25);step=sin(tau*u);roll=.16*step;nod=.17-.25*air;break
            press=T.at(rigdata[T.ident(row)]['press'],f);pos=V((keyx,0,14-3*press));bounce=-2*press+1.21*exp(-((f-down-12)/4)**2)
        yaw+=.067*sin(f*.076)
        if 961<f<1066:nod=tween(f,(961,.22),(987,-.28),(1000,-.13),(1041,.14));roll+=.099*sin(f*.24)
    if 1676<=f<2161:
        q=tween(f,(1494,0),(1550,1),(1650,.96),(1742,.41),(1801,.69),(1900,1),(1950,.89),(2030,1),(2070,0))
        pos=V((85.5,15.8*tween(f,(1494,0),(1547,1),(2040,1),(2160,0)),14));nod=1.38*q;roll=.1*sin(f*.042);yaw=.04
    if f>=2161:
        pos=poses(f,(2161,85.5,0,14),(2355,85.5,0,14),(2412,103,0,0),(2486,116,8,0),(2545,139,8,0),(2600,157,0,0),(2640,151,4,0),(2700,132,6,0),(2759,107,1,0),(2800,107,1,0),(2848,125,5,0),(2910,129,3,0),(3000,130,1,0),(3160,130,1,0),(3235,120,2,0),(3325,85.5,0,14),(3600,85.5,0,14))
        for l,h,ht in [(2355,2412,15),(3265,3325,16)]:
            if l<=f<=h:pos.z+=ht*sin(pi*(f-l)/(h-l))
        yaw=tween(f,(2161,.13),(2320,.79),(2455,.55),(2540,-.18),(2620,-.72),(2700,.03),(2759,.04),(2830,-.11),(2880,0),(3130,0),(3220,.32),(3325,0),(3365,1.56),(3385,1.54),(3419,0),(3550,0))
        nod=tween(f,(2161,.08),(2325,-.22),(2455,.28),(2620,.31),(2645,-.17),(2700,.21),(2760,.48),(2848,.08),(2925,.18),(3040,.28),(3135,.14),(3202,.32),(3224,0),(3344,.21),(3359,-.33),(3419,.04),(3541,.05),(3556,.31),(3572,-.085),(3590,.015))
        bounce=-4*exp(-((f-2760)/23)**2)+.67*sin(f*.32)*int(2400<f<2630);tip=3.4*exp(-((f-3374)/12)**2)
        roll+=tween(f,(2620,0),(2651,.22),(2705,-.08),(2762,.32),(2860,-.1),(2940,0),(3225,-.25),(3320,.13),(3390,0),(3555,0),(3581,-.17))
    if final:
        # Hesitate over the unlit well, glance at the card, then look down into the spoon.
        nod+=tween(f,(2495,0),(2605,.14),(2625,.25),(2649,-.17),(2700,-.07),(2726,.1),(2800,0))
        roll+=tween(f,(140,0),(175,-.075),(242,.14),(349,0),(2610,0),(2635,-.17),(2665,.05),(2790,0),(2815,-.21),(2850,.12),(2878,0),(3015,0),(3056,-.09),(3073,.15),(3116,0))
        bounce+=tween(f,(2612,0),(2634,-1.35),(2648,1),(2673,0),(2797,0),(2812,2.1),(2833,0),(3056,0),(3070,3.1),(3086,-1),(3112,0))
        if 2360<f<2640:step+=.52*sin((f-2360)*.247)*ease((f-2360)/30)*ease((2640-f)/20)
        if 3173<=f<=3234:nod+=.36*sin((f-3173)/61*pi)**2
        if 1518<=f<2161:yaw+=.27*sin((f-1518)*.019)*sin((f-1518)/643*pi)
    return pos,nod,roll,yaw,bounce,air,step,tip
def perform(f):
    pos,nod,roll,yaw,bn,air,step,tip=global_pose(f)
    bn+=tween(f,(1,0),(678,0),(685,-4.7),(698,-1.9),(739,-3),(773,0))
    loc(root,f,pos);rot(root,f,(0,0,yaw));M=Euler((0,0,yaw)).to_matrix()
    body=V((0,0,12.1+bn*.61+tip));hd=V((.48*sin(f*.05),-1.8*nod,33.5+bn+tip+.3*sin(f*.12)))
    if 1676<=f<2161:hd.z-=nod*(10.5-6*exp(-((f-1876)/57)**2));hd.y-=pos.y*.75
    if 1<=f<616:hd.y-=tween(f,(1,0),(397,0),(480,3.6),(525,1.9),(590,4))
    if 2740<=f<2810:hd.z-=3.4*exp(-((f-2760)/22)**2)
    hr=Euler((nod,roll,.053*sin(f*.029))).to_quaternion()
    bones=ar.pose.bones
    def joint(i,p,q,s=(1,1,1)):
        nm='pose.bones["'+bones[i].name+'"].'
        key(ar,nm+'location',f,p);key(ar,nm+'rotation_quaternion',f,q);key(ar,nm+'scale',f,s)
    joint(0,hd,hr);joint(1,body,Euler((nod*.28,0,0)).to_quaternion(),(1-bn*.022,1-bn*.014,1+bn*.048))
    for k in compress:key(k.id_data,'key_blocks["'+k.name+'"].value',f,tween(f,(1,0),(440,0),(480,1),(522,.28),(555,.87),(593,0)))
    face=pos+M@(hd+hr@home)
    steak=V((X,Y,20.34));bend=tween(f,(2869,0),(2935,1),(2989,1),(3013,1),(3496,1),(3541,0))
    peel=tween(f,(2869,0),(2897,1),(2935,0))
    hand=V((130,-21.3,24.12))
    a=tween(f,(2869,0),(2935,1));b=tween(f,(2989,0),(3013,1))
    center=face.lerp(hand,a).lerp(steak,b);center.y-=2.2*peel
    angle=rad(T.at(rigdata[T.CORE]['cursor_angle_deg'],f))
    if f>=3496:
        v=ease((f-3496)/45);center=steak.lerp(face,v);center.z+=10*sin(pi*v);center.y-=4*sin(pi*v)
    loc(bar,f,center);bar.rotation_mode='QUATERNION'
    key(bar,'rotation_quaternion',f,(M.to_quaternion()@hr).slerp(Euler((0,-angle,.36*peel)).to_quaternion(),max(bend,peel)))
    for i,sg in enumerate([-1,1]):
        shoulder=body+V((sg*8.65,0,1.42))
        handpos=body+V((sg*(14.3+air*2),-2.31, -4+air*6+1.1*sin(f*.06+sg)))
        def reach(target,v):return handpos.lerp(V(target),v)
        if f<674:
            grip=tween(f,((36 if i==0 else 350),0),((79 if i==0 else 413),1),(600,1),(661,0))
            d=4*sum(exp(-((f-h)/4.3)**2) for h in [145,181]) if i==0 else 0
            # Solve the glove tip against the rounded front lip in world space.
            anchor=V((-76+sg*12,20.1+d,55))
            load=tween(f,((61 if not i else 395),0),((75 if not i else 412),1),(575,1),(607,0))
            if load>0:
                start=pos+M@shoulder
                def gap(z):
                    b=anchor.copy();b.z=z
                    ax=(b-start).normalized()
                    half=((b-start).length+5.1)*.5
                    centre=(start+b)*.5
                    # Distances to the upper front fillet of the bezel.
                    def distance(t):
                        n=V((0,-sin(t),cos(t)))
                        return (centre-V((0,23.06,51.115))).dot(n)-.96-sqrt(3.22**2+(half*half-3.22**2)*ax.dot(n)**2)
                    return max(distance(j*pi/32) for j in range(17))
                lower=49;upper=58
                for _ in range(11):
                    z0=(lower+upper)*.5
                    if gap(z0)>-.105:upper=z0
                    else:lower=z0
                anchor.z+=load*(lower-anchor.z)
            handpos=reach(M.transposed()@(anchor-pos),grip)
        if 988<=f<=1058 and i==0:handpos=reach((-6+3*sin(f*.32),-16,25),tween(f,(988,0),(1007,1),(1036,1),(1058,0)))
        if 1890<f<2185 and i:
            handpos=reach((5+3*sin(f*.147),-16,3.1),tween(f,(1890,0),(1981,1),(2150,1),(2185,0)))
        if 2445<=f<=2685:
            j=clamp((f-2455)/160);handpos=reach((sg*(4+3*sin(j*pi)),-14,22+1.5*sin(j*tau*10)),tween(f,(2445,0),(2463,1),(2649,1),(2685,0)))
        if 2624<=f<2701:handpos=reach((sg*6,-14,22),tween(f,(2624,0),(2647,1),(2688,1),(2701,0)))
        if 2700<=f<=2848:handpos=reach((sg*7,-11,12.5+5*sin(f*.15)),sin(pi*(f-2700)/148))
        if 2842<=f<=3050:
            ext=tween(f,((2883 if i==0 else 2842),0),((2933 if i==0 else 2870),1),(3006,1),(3050,0))
            handpos=reach(M.transposed()@(center-pos)+V((sg*(3.21+cos(angle)),.3,-.58)),ext)
        if 3200<=f<=3282 and not i:handpos=reach((-7,-15,23),tween(f,(3200,0),(3226,1),(3258,1),(3282,0)))
        if 3290<=f<=3355 and i:handpos=reach((19,-6,14),sin(pi*(f-3290)/65))
        if 3335<=f<=3414 and i:handpos=reach(M.transposed()@(V((106,10.2,40.2))-pos),tween(f,(3335,0),(3373,1),(3380,1),(3414,0)))
        if f>=3540 and i:
            ft=min(3570,f)+3.9*math.tanh(max(0,f-3570)/3.9)
            handpos=reach((20+2.15*sin(ft*.37),-7,22+2.55*sin(ft*.32)),ease((f-3545)/17))
        if final:
            if 691<=f<779:handpos=reach((sg*16,-7,14+3*sin(f*.19)),sin((f-691)/88*pi))
            if 2592<f<2697:handpos=reach((sg*10,-9,22+sg*2),tween(f,(2592,0),(2629,1),(2656,.92),(2697,0)))
            if 3060<f<3173:handpos=reach((sg*12,-10,21+sg*2),sin((f-3060)/113*pi)**.72)
        delta=handpos-shoulder;length=delta.length
        direction=delta.normalized()
        # Keep the outer mitten rounded during a reach
        q=V((0,0,-1)).rotation_difference(direction)
        joint(2+i,(shoulder+handpos)*.5,q,(1,1,(length+5.1)/12.7))
        foot=V((sg*4.72,0,3.76));fr=0
        if 432<f<667:
            kick=1-ease((f-598)/31)
            foot.y+=4.8*sin(f*.24+sg)*kick;foot.z+=(2.15+1.9*cos(f*.247+sg))*kick
            if f>=606:
                # Slow the last toe at the screen. Solve in world space, taking yaw into account.
                g=tween(f,(606,0),(638,1),(645,1),(667,0))
                toe=25.69-abs(cos(yaw))*4.55-abs(sin(yaw))*3.64-.84*max(0,f-645)
                if i==0:toe-=8.3
                foot.y+=g*(toe-pos.y-sin(yaw)*foot.x)/max(.4,cos(yaw))
        if 667<f<774:
            sit=tween(f,(667,0),(681,1),(737,1),(774,0));foot.y-=7.3*sit;foot.z+=1.65*sit;fr=1.23*sit
        foot.z+=max(0,sg*step*2.6)+tip*.48;foot.y+=air*sg*3
        if 2400<=f<2640:foot.z+=max(0,sg*sin(f*.32))*2.3
        if 606<=f<=684:
            hip=body+V((sg*4.2,0,-3.1));ankle=foot+V((0,0,1.6));dv=ankle-hip
            sh=shins[i];loc(sh,f,(hip+ankle)*.5);key(sh,'rotation_quaternion',f,V((0,0,1)).rotation_difference(dv.normalized()))
            k=tween(f,(606,.00001),(616,1),(663,1),(684,.00001))
            sz(sh,f,(k,k,(dv.length*.5+1.55)*k))
        joint(4+i,foot,Euler((fr+step*.38-tip*.11,0,0)).to_quaternion())
    if f==995:return pos+M@(hd+hr@V((-8.27,-14,-9.58))-V((0,1,0)))
for f in sorted(set(range(1,3601,3))|set(range(58,88))|set(range(130,193))|set(range(580,720))|set(range(795,1508))|set(range(2840,3055))|set(range(3418,3601))|{995,3373,3541}):
    res=perform(f)
    if f==995:hit=res
splash=ball('水珠',(0,0,0),.99,water);appear(splash,965,3,995)
for f in range(965,996):
    u=(f-965)/30;loc(splash,f,V((-66.5,-3,12)).lerp(hit,u)+V((0,0,9*sin(pi*u))))

from 摄影 import lens as newLens, CUTS
def compose(f):
    t=(f-1)/60;P=global_pose(f)[0];x=P.x
    def shot(p,q,l=55,s=26,focus=None):
        camera(p,q,l,s,focus)
        loc(cam,f,cam.location);rot(cam,f,cam.rotation_euler)
        key(cam.data,'lens',f,l);key(cam.data,'dof.focus_distance',f,cam.data.dof.focus_distance);key(cam.data,'dof.aperture_fstop',f,cam.data.dof.aperture_fstop)
    def blend(a,b,v):return V(a).lerp(V(b),v)
    if final and (rec:=newLens(f)) is not None:
        p,q,l,targ,stp=rec
        shot(p,q,l,54/stp,targ)
    elif final and f<=216:
        u=ease((f-1)/215)
        shot(blend((-131,-166,101),(-83,-123,79),u),blend((-82,23,79),(-76,22,81),u),53+1*u,24)
    elif final and 217<=f<421:
        u=tween(f,(217,0),(305,1),(339,1),(420,.83))
        shot(blend((-111,-233,64),(-67,-207,51),u),(-75,-74,16.6),53+2*u,34)
    elif final and 421<=f<=684:
        u=ease((f-421)/240);v=ease((f-647)/35)
        eye=blend((10,-115,95),(39,-109,85),u)
        shot(blend(eye,(-29,-147,62),v),blend((-76,18,81),(-76,-19,38),v),44,32)
    elif final and 685<=f<=840:
        u=ease((f-685)/155)
        shot(blend((-105,-140,57),(-94,-145,92),u),(-76,-15,41),45,23)
    elif final and 841<=f<1216:
        i=min(2,(f-841)//120);n=f-841-120*i;px=-85.5+19*i
        jump=3*T.at(rigdata[T.ident(T.KEYS[i])]['press'],f)
        k=[59,49,61][i]
        if n<k:
            u=ease(n/k)
            shot((px-1.65+u*3.24,-8.42,10.16-jump+.18*u),(px,0,9.11-jump+(i==1)*.52),[17.8,21.7,18.5][i],80)
        else:
            u=ease((n-k)/(120-k))
            shot((x+24-6*u,-126+8*u,55+11*u),(x,-4,42+u*5),40.6+u*1.5,30)
    elif final and 1216<=f<1486:
        i=min(8,3+(f-1216)//45); u=(f-1216)%45/45
        px=-85.5+i*19
        if i in (3,5,7,8):
            # A complete beat inside one key, cut on the same note as the footfall.
            dz=3*T.at(rigdata[T.ident(T.KEYS[i])]['press'],f)
            ax=px+(-2.45+u*4.9)
            shot((ax,-8.35,10.52+.84*u-dz),(px,-.22,9.85-dz),15.1+1.5*u,82)
        else:
            shot((x+17,-134,79),(x+1,-1,42),42,35)
    elif final and 1486<=f<1561:
        u=ease((f-1486)/74)
        shot(blend((98,-128,101),(50,-221,195),u),blend((84,1,33),(12,-2,17),u),41,42)
    elif final and 1561<=f<=1698:
        u=ease((f-1561)/137)
        shot(blend((85.5,-8.11,8.86),(89.42,-6.77,8.58),u),blend((85.52,-5.89,7.73),(83,1,8.93),u),20+4*u,80)
    elif final and 1699<=f<=1812:
        u=ease((f-1699)/113)
        shot(blend((86.7,-5.5,8.65),(85.47,-4.68,8.23),u),blend((82.4,1.95,10.2),(85.5,0,15.5),u),16.2,102)
    elif final and 1813<=f<=2028:
        u=ease((f-1813)/215)
        shot(blend((85.47,-4.18,8.41),(84.5,-4.48,8.18),u),blend((85.5,2,21),(85.5,3,30),u),12.2+1.1*u,102)
    elif final and 2029<=f<=2160:
        u=ease((f-2029)/131);shot((85.5,-1.15+u,13.4),(85.5,0,7.6),15+2*u,71)
    elif final and 2161<=f<=2262:
        u=ease((f-2161)/101);shot((7,-217+22*u,117),(19+15*u,-6,28),35,31)
    elif final and 2263<=f<=2454:
        u=ease((f-2263)/191);shot(blend((74,-186,94),(148,-161,98),u),blend((114,-12,27),(128,-16,23),u),46+10*u,32)
    elif final and 2455<=f<=2614:
        u=ease((f-2455)/159)
        shot(blend((162,-84,127),(125,-62,124),u),(130,-20,19),52+5*u,36)
    elif final and 2615<=f<=2652:
        shot((125,-38,82),(130,-23,17.45),66+5*ease((f-2615)/37),35)
    elif final and 2653<=f<=2700:
        shot((-79,-196,36),(-75,-72,17),46+2*ease((f-2653)/47),27)
    elif final and 2701<=f<=2770:
        u=ease((f-2701)/69);shot((131,-95,52+9*u),(114,-22,23),48,24)
    elif final and 2771<=f<=2837:
        u=ease((f-2771)/66);shot((96+3*u,-114,56),(104,-65.3,19.6),65+6*u,57)
    elif final and 2838<=f<=3013:
        u=ease((f-2838)/175)
        shot(blend((118,-95,36),(146,-93,47),u),blend((129,-12,27),(130,-21,22),u),65,36)
    elif final and 3014<=f<=3120:
        u=ease((f-3014)/106);shot(blend((140,-77,44),(147,-107,58),u),(130,-19,25),60,26)
    elif final and 3121<=f<=3314:
        u=ease((f-3121)/193);shot(blend((153,-129,54),(116,-224,88),u),blend((130,-7,25),(111,-9,46),u),52-15*u,32)
    elif final and 3315<=f<=3413:
        u=ease((f-3315)/98);shot((163-14*u,-94,71),(96,4,45),48,30)
    elif final and 3414<=f<=3520:
        u=ease((f-3414)/106);shot(blend((151,-107,55),(116,-138,58),u),blend((130,-21,23),(114,-17,32),u),55-11*u,32)
    elif final and f>=3521:
        u=ease((f-3521)/55);shot(blend((116,-217,81),(108,-249,94),u),(110,0,45.5),38+1.4*u,38)
    elif 2653<=f<=2700:
        u=ease((f-2653)/47)
        shot((-96,-217+6*u,75),(-76,-72,16),61+3*u,21)
    elif t<3.6:
        u=ease(t/3.6);shot((-141+55*ease(t/1.4),-114-1*u,155-80*ease(t/1.4)),(-97+21*ease(t/1.4),24,75-3*u),49+2*u,25)
    elif t<7:
        u=tween(f,(217,0),(270,1),(323,1),(411,0));shot((-100,-196,83),blend((-76,10,67),(-75,-74,16),u),53,24,blend((-76,23,69),(-75,-74,16),u))
    elif t<11.4:
        u=ease((f-633)/49);shot(blend((33,-77,82),(-28,-128,56),u),blend((-76,20,76),(-76,-19,36),u),43,32)
    elif t<14:shot((-102,-146,74),(-77,-13,39),43,23)
    elif t<20.25:
        i=min(2,int((t-14)/2));u=t-14-2*i;lift=tween(u,(0,0),(.36,0),(.88,0),(1.48,1),(2,1)) if i!=1 else tween(u,(0,0),(.39,0),(.52,0),(1.13,1),(1.84,1))
        px=-85.5+19*i
        low=V((px+1,-9.54,10.02-3*T.at(rigdata[T.ident(T.KEYS[i])]['press'],f)))
        raiseup=ease(min(1,lift/.18))
        back=ease((lift-.17)/.83)
        pos=low.lerp(V((px+1,-9.56,18.6)),raiseup).lerp(V((x+12,-109,54)),back)
        shot(pos,blend((px,0,9.49),(x,-5,38),back),20+25*back,90-51*back)
    elif t<25.3:
        shot((x+23,-103,101),(x+4,-1,31),40,35)
    elif t<26:
        shot((4,-209,210),(2,0,12),43,47)
    elif t<33.8:
        u=tween(t,(26,0),(27.5,.13),(28.4,.28),(29.8,.82),(31.15,1),(33.8,1))
        a=poses(t,(26,85.5,-7.84,11.84),(27.5,87.5,-5.15,8.33),(28.4,87,-4.6,7.64),(30.2,85.6,-4.45,7.54),(33.8,84.2,-4.62,7.83))
        b=poses(t,(26,85.5,-5.95,7.65),(27.5,90.6,-2.8,7.85),(28.4,82.5,1.7,9.3),(30.1,85.5,0,19),(33.8,86,1,24))
        shot(a,b,26-11*u,130,blend(b,(85.5,0,19),u))
    elif t<36:shot((85.5,-1.35,12.86),(85.5,0,7.4),15,80)
    elif t<40.9:
        u=ease((t-36)/4.9);shot(blend((4,-287,152),(107,-161,109),u),blend((18,-4,31),(116,-16,33),u),40+6*u,34)
    elif t<45:
        u=ease((t-40.9)/4.1);shot(blend((175,-141,139),(125,-131,86),u),(130,-14,24),45,39)
    elif t<52:
        u=tween(t,(45,0),(46.7,.18),(47.72,.77),(49.82,.95),(51.8,1))
        shot(poses(t,(45,72,-125,64),(46.6,95,-114,56.45),(47.8,126,-98,37),(49.9,137,-95,48),(52,144,-108,62)),poses(t,(45,117,-20,18),(46.6,104,-64.6,21.4),(47.8,126,-13,25),(50,130,-20,23),(52,130,-17,24)),48+10*u+47*exp(-((t-46.6)/.37)**2),46+45*exp(-((t-46.6)/.40)**2))
    else:
        u=ease((t-52)/1.43);shot(blend((144,-108,62),(106,-263,101),u),blend((130,-17,24),(110,0,47),u),68-25*u,36)
shotframes=[1,217,421,685,841,961,1081,1216,1519,1561,2029,2161,2455,2653,2701,3121,3601]
if final:
    shotframes=[1,217,421,685,841,900,961,1010,1081,1142,1216,1261,1306,1351,1396,1441,1486,1561,1699,1813,2029,2161,2263,2455,2615,2653,2701,2771,2838,3014,3121,3315,3414,3521,3601]
    shotframes=CUTS
    for i,f in enumerate(shotframes[:-1]):S.timeline_markers.new('镜头 %02d'%(i+1),frame=f)
for s,e in zip(shotframes,shotframes[1:]):
    for f in list(range(s,e,2))+[e-1]:compose(f)
if final:
    from 星球 import enhance
    from 飞行 import install
    from 星盘 import build
    exec(compile((here/'乐符.py').read_text('utf8'),str(here/'乐符.py'),'exec'))
    for a in D.objects:
        if a.name.startswith(('飞沫','水痕','湾 • 残留')):a.hide_render=True
    enhance(globals())
    build(globals())
    if 'finish_pastry' in globals():finish_pastry()
    install(globals())
bake()
for j,a in enumerate([bar,head,drop,bowl,blue_flame]):
    a.pass_index=j+1
    for c in a.children:c.pass_index=j+1
if (here/'混音.wav').exists():
    seq=S.sequence_editor_create()
    sound=seq.strips.new_sound('Score 48k',str(here/'混音.wav'),1,1)
    S.render.use_sequencer=False
for file in ('乐符.py','屏中画.glsl','乐谱.py','针脚.glsl','软雕.py','甜点.py','美术.py','studio.py','timing.py','film.py','score.py','星盘.py','金蝶.py','星球.py','摄影.py','接触.py','飞行.py','取景.py','放映.py','微光.frag','雨幕.glsl','天幕.frag','镜头.frag','显影.frag','材质.vert','gl.py','星尘.py','check.py'):
    if (here/file).exists():D.texts.load(str(here/file),internal=True)
S.frame_set(1);C.view_layer.update()
for scr in D.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.clip_end=5000;area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
print('SCENE',len(S.objects),'objects',len(D.actions),'actions',flush=True)
if final:quality('test',2560,64)
else:quality('master',3840,512)
B.context.preferences.filepaths.save_version=0
B.ops.file.pack_all()
B.ops.wm.save_as_mainfile(filepath=str(here/('第十一根蜡烛_星愿版.blend' if final else '第十一根蜡烛.blend' if rich else '动作.blend')),compress=True)
if 'test' in args:
    S.render.use_motion_blur=False;quality('test',672,8)
    for f in [2797,2760,2731,2650,2701,2869,2935,3091,3583]:
        S.frame_set(f);shoot('定稿前/%04d.png'%f)

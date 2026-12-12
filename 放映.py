"""Render 60 unique evaluated poses per second. Requires WGL 4.5 and FFmpeg."""
from gl import *
import json,os,sys,time,math,subprocess,argparse
from pathlib import Path
from PIL import Image
from timing import KEYS
from 乐谱 import NOTES,CENTRES,FIRST
from 接触 import Contact
from 星尘 import Stardust
from 摄影 import lens as newLens, CUTS
from 飞行 import leader,convoy
os.chdir(Path(__file__).resolve().parent)
ap=argparse.ArgumentParser()
ap.add_argument('directory',type=Path);ap.add_argument('--width',type=int,default=2560)
ap.add_argument('--frames');ap.add_argument('--output',type=Path);ap.add_argument('--first',type=int,default=1);ap.add_argument('--last',type=int,default=3600)
ap.add_argument('--ss',type=float,default=1.)
ap.add_argument('--bake-poses',action='store_true')
ap.add_argument('--nvenc',action='store_true')
opt=ap.parse_args();root=opt.directory
W=opt.width;H=W*9//16
rw=int(W*opt.ss)//16*16;rh=rw*9//16
reg('BindBufferBase','uuu')
reg('Uniform4fv','iip')
reg('ColorMask','bbbb')
from gl import BindBufferBase,Uniform4fv,ColorMask
def unit(x):return np.asarray(x)/np.linalg.norm(x)
def view(eye,to,up=(0.,0.,1.)):
    d=unit(np.array(eye)-to);r=unit(np.cross(up,d));u=np.cross(d,r)
    a=np.eye(4);a[:3,:3]=np.array([r,u,d]);a[:3,3]=-a[:3,:3]@eye
    return a
def projection(lens,aspect=16/9,n=.085):
    far=1200.
    return np.array([[lens/18.,0,0,0],[0,lens/18.*aspect,0,0],[0,0,-(far+n)/(far-n),-2*far*n/(far-n)],[0,0,-1,0]])
def ramp(a,b,x):
    q=min(1,max(0,(x-a)/(b-a)));return q*q*(3.-2.*q)
def setupmip(t):
    ActiveTexture(33984+t.unit);BindTexture(3553,t.id)
    TexParameteri(3553,10241,9987);GenerateMipmap(3553)
def get(f):return Path(f).read_text('utf8')
start=time.monotonic()
screen='out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}'
shad=Program(get('材质.vert'),'out vec4 col; void main(){col=vec4(1.);}')
shader=Program(get('材质.vert'),get('微光.frag').replace('#include "雨幕.glsl"',get('雨幕.glsl')).replace('#include "针脚.glsl"',get('针脚.glsl')).replace('#include "屏中画.glsl"',get('屏中画.glsl')))
sky=Program(screen,get('天幕.frag'))
dof=Program(screen,get('镜头.frag'))
tone=Program(screen,get('显影.frag'))
fs=Mesh([]);fs.n=3
stars=Stardust()
sm=Target(3072 if W>=1600 else 1536,3072 if W>=1600 else 1536,0,True,32856)
raw=Target(rw,rh,2);mirror=Target(1536,1536,4)
velocity=Tex(8,rw,rh,33327) # RG16F
raw.bind(False);FramebufferTexture2D(36160,36065,3553,velocity.id,0)
both=(U*2)(36064,36065)
single=(U*1)(36064)
DrawBuffers(2,byref(both))
prevBuffer=gen(GenBuffers)
lastVP=None;lastFrame=None;lastMatrices=None
focus=Target(rw,rh,6,False)
final=Target(W,H,7,False,32856)
meta=json.loads((root/'objects.json').read_text('utf8'))
load=lambda name:np.load(root/(name+'.npy'),mmap_mode='r')
md=load('moving');static=load('static').copy();anim=load('m');cams=load('cam')
tri=load('i');verts=load('v')
names=[x[0] for x in meta]
baked=(root/'scene.json').exists() and json.loads((root/'scene.json').read_text('utf8'))['baked']
contact=Contact(meta,verts,static.copy() if baked else static,md,anim)
tags={'榉木':1,'矢车菊 • 短绒':2,'绒丝':3,'软胶':4,'黑镜':5,'屏幕':6,'PC • 厚壁':7,'焰缘':8,'蓝焰':9,
'蜂蜜胚':10,'奶油':11,'草莓':12,'棉纸':13,'海湾':14,'PBT':15,'镜银':16,'钨丝':19,'显示暖白':20,'布封':21,'凝水':22,'针叶':23,'金麦':24}
obj=np.zeros((len(meta),28),'f'); emitting=[];flames=[];exclude=[];noShadow=[]
for j,(name,mat,group,info,parent) in enumerate(meta):
    m=tags.get(mat,0)
    if parent.startswith('卡片') or name.startswith(('书脊','记事本','页线','书封','凸勺背','勺柄')):piece=-3
    elif name.startswith('手套'):piece=2
    elif name.startswith('靴'):piece=3
    else:piece=0
    if name.startswith('勺柄'):m=42
    if name.startswith('灯罩'):m=17
    if name.startswith('箔星'):m=38
    if name.startswith('留白'):m=39
    if name.startswith('空槽'):m=40
    if mat.startswith('蝶 ·'):m=41
    if name.startswith('信使'):info[5]=4.6
    if name.startswith('金箔菱花'):info[5]=.54
    if name.startswith('灯绳'):info[5]=.045
    if name.startswith('鱼') and mat!='石墨':m=26
    if name.startswith('极光'):m=27
    if name.startswith('内景地面'):m=28 if mat in ['深空','石墨'] else m
    if name.startswith('舱室'):m=29
    if name.startswith('云头'):headIndex=j
    if name.startswith('轮廓短毛'):hairIndex=j
    if name.startswith('星屑'):info[5]=5.3
    if name.startswith('亮焰'):exclude.append(j)
    if name.startswith('外焰'):flames.append(j)
    if name.startswith('蓝火星'):m=18
    if name.startswith('草叶'):m=35
    if name.startswith('11 •'):cursor=j
    if mat.startswith('蜡 '):m=13
    if mat=='冰蓝' and group.startswith('01'):info[5]=1.43
    if mat=='蜜糖':info[5]=3.
    if name.startswith('居民灯'):info[5]=4.8
    if name.startswith('窗.'):info[5]=1.72
    if name.startswith('串灯'):info[5]=3.45
    if m in [6,7,8,9,18,20,22] or info[5]>.5 or name.startswith(('镜片','显示器','边框','底板','灯罩','灯棱')):noShadow.append(j)
    obj[j,16:24]=info;obj[j,24:]=[m,int(group.startswith('01')),int(group.startswith('03') or parent.startswith(('键 ','列车','车厢'))),piece]
hero=[i for i,x in enumerate(meta) if x[2].startswith('01') and i!=cursor]
drops=[i for i in hero if meta[i][1]=='凝水']
assert len(flames)==11
flames.sort(key=lambda x:meta[x][-1])
print('Scenes',len(obj),'vertices',len(verts),'triangles',len(tri),flush=True)
ids=verts[tri[:,0],6].astype(np.int32)
transparent=(obj[:,24]==7)
ok=np.ones(len(meta),bool);ok[exclude]=False
solid=ok&~transparent
cast=solid.copy();cast[noShadow]=False
reflect=solid.copy()
for i,(name,*_) in enumerate(meta):
    if name.startswith(('凸勺背','勺柄','记事本','书封','书脊','灯绳','窗.')):reflect[i]=False
# Index geometry once. On macro shots the near wall is removed as on a physical cutaway set.
keyId=np.argmin(((static[:,None,:2,3]-np.array(CENTRES)[None,:,:])**2).sum(2),axis=1)
which=load('keyboard') if (root/'keyboard.npy').exists() else np.full(len(obj),-1,int)
real=which>=0
keyId[real]=which[real]
obj[:,22:24]=0.
for o in np.flatnonzero(real):
    name=names[o]
    obj[o,22]=FIRST[which[o]]
    if name.startswith(('数字 ','键前','哑光键','轴座','键灯','节拍灯')):obj[o,23]=1.
stagevis=[]
for j,(name,mat,group,info,parent) in enumerate(meta):
    if name.startswith('袖珍 '):obj[j,27]=1
    if name.startswith('内景地面'):obj[j,27]=2
    if name.startswith('缆线'):obj[j,27]=3
    if group.startswith('03') and (which[j]>=0 or not (root/'keyboard.npy').exists()) and not name.startswith(('前缘刻字','键顶','侧壁','键前','哑光键','节拍灯','普通键','字符','数字 ','折射边','键床','键柱','轴座','轴心','外框','键灯','前排底托','键盘底座','信使','星屑')):
        stagevis.append(j)
stagevis=np.array(stagevis)
stageIdx=[]
for i in range(10):
    mask=np.zeros(len(meta),bool)
    mask[stagevis[keyId[stagevis]==i]]=True
    if i==9:mask[hero+[cursor]]=True
    if i==1:
        for idx,item in enumerate(meta):
            if item[0].startswith('袖珍 Whale·深潜'):mask[idx]=False
    if i==8:
        for idx,item in enumerate(meta):
            if item[0].startswith('内景地面'):mask[idx]=False
    stageIdx.append(mask&solid)
data=Mesh([3,3,1]).send(verts)
BindVertexArray(data.va);BindBuffer(34963,data.idx)
groups=[np.ascontiguousarray(tri[mask[ids]],'uint32') for mask in (cast,solid,transparent,reflect,*stageIdx)]
allidx=np.ascontiguousarray(np.concatenate(groups),'uint32')
offset=np.cumsum([0]+[x.nbytes for x in groups]).tolist()
BufferData(34963,allidx.nbytes,allidx.ctypes.data,35044)
def draw(i):
    BindVertexArray(data.va);DrawElementsInstanced(4,groups[i].size,5125,offset[i],1)
buf=gen(GenBuffers)
sun=unit([.543,-.488,.683])
def shadows(q,w):
    v=view(q+sun*320,q)
    pr=np.diag((2./w,2./w,-2./700.,1.));pr[2,3]=-1.
    return pr@v
mist=Program("""
layout(location=0) in vec2 box;
layout(location=1) in vec4 center;
layout(location=2) in vec4 rgba;
uniform mat4 vp;uniform vec2 factor;
out vec4 tint;out vec2 uv;
void main(){
 vec4 a=vp*vec4(center.xyz,1.);
 a.xy+=box*center.w*factor;gl_Position=a;
 uv=box;tint=rgba;
}""","""
in vec2 uv;in vec4 tint;
out vec4 frag;
void main(){
 float q=dot(uv,uv);
 float f=max(0.,exp(-3.8*q)-.023);
 frag=vec4(tint.rgb,f*tint.a);
}""")
billboard=Mesh([2],[4,4]).send([[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]])
rnd=np.random.default_rng(1121)
dust=rnd.uniform(0,1,(374,5))
def particles(f,vp,eye):
    items=[]
    # Cool curls of smoke. New smoke starts at each wick at its own extinction cue.
    for j,k in enumerate(flames):
        start=KEYS[j][6] if j<10 else 3496
        if f<start:continue
        x,y,z=static[k,:3,3];age=(f-start)/60
        for p in range(min(58,f-start+1)):
            u=age-p/60
            if u>1.7:continue
            wind=(1.-math.exp(-u*4.5))
            a=j*2.17+u*7.35+age*1.64
            dx=u*(.76*math.cos(a)+.73*math.sin(u*4.-.57*j))
            dy=wind*(1.52+.45*math.sin(a))+u*math.cos(a*.7)
            h=u*(8.8+.98*math.sin(j*1.24))+.14*math.sin(a)*u
            spread=.16+u*.47+u*u*.39
            alpha=.13*(1.-ramp(.2,1.64,u))*(1.-ramp(19,58,p))/(1.+u)
            items.append((x+dx,y+dy,z+h,spread,.56,.66,.77,alpha))
    # Warm motes float through the shafts of light. Their depths govern defocus.
    a=dust[:,0]*416.-194.+np.sin(dust[:,4]*12.+f*.009)*1.73
    b=dust[:,1]*119.-100.
    z=3.+dust[:,2]*101.+3.4*np.sin(dust[:,3]*8.+f*.011)
    bright=.04+.18*(.5+.5*np.sin(dust[:,3]*17.+f*.058))**3
    if not(815<=f<=2160):
        for i in range(len(a)):
            if (a[i]-eye[0])**2+(b[i]-eye[1])**2+(z[i]-eye[2])**2<900.:continue
            items.append((a[i],b[i],z[i],.036+dust[i,4]**3*.24,2.5,1.35,.51,bright[i]))
    if not items:return
    mist(vp=vp,factor=(np.linalg.norm(vp[0,:3]),np.linalg.norm(vp[1,:3])))
    billboard.draw(np.array(items,'f'))
def evaluated(f):
    static[md]=anim[f-1]
    if baked:
        rec=newLens(f)
        a=cams[f-1]
        return a[:16].reshape(4,4),a[:16].reshape(4,4)[:3,3],float(a[16]),float(a[17]),rec
    # Angle the back of the spoon to put its centre on the bisector of the two sightlines.
    if f>1038:
        s0=1.-.999999*ramp(1038,1081,f)
        for i in drops:static[i,:3,:3]*=s0
    k=names.index("凸勺背")
    t0,t1=np.deg2rad([-17.7,-2.0]);u,w0=math.sin(t0),math.cos(t0);s,c=math.sin(t1),math.cos(t1)
    static[k,:3,:3]=np.array([[c,u*s,s*w0],[0,w0,-u],[-s,c*u,c*w0]])
    # The bowl touches the notebook at its lowest point. The tapered handle
    # runs to the near left corner instead of disappearing through the pages.
    bowl=static[k]
    bowl[2,3]=19.265
    handle=static[names.index('勺柄')]
    joint=np.array([103.94,-75.83,22.36]);edge=np.array([87.7,-109.8,15.639])
    d=unit(joint-edge);right=unit(np.cross(d,np.array([0.,0.,1.])))
    handle[:3,0]=right*.88;handle[:3,1]=d*np.linalg.norm(joint-edge)/38.
    handle[:3,2]=np.cross(right,d)
    handle[:3,3]=.5*(joint+edge)
    contact.apply(f,static)
    for j,row in enumerate(KEYS):
        if row[4]<=f<=row[5]:
            M=static[contact.tokens[j]]
            M[:3,3]=convoy(f,j)[0]
            M[:3,:3]*=1.-.87*ramp(row[4],row[4]+12,f)*(1.-ramp(row[5]-16,row[5],f))
    for name in ['标题','年款']:
        if f>=3121:
            j=names.index(name)
            static[j,:3,:3]=anim[3599,np.searchsorted(md,j),:3,:3]
            static[j,:3,3]=anim[3599,np.searchsorted(md,j),:3,3]
    a=cams[f-1];cx=a[:16].reshape(4,4);eye=cx[:3,3]
    focal,dist,aperture=a[16:]
    direction=newLens(f)
    if direction:
        eye,at,focal,focus_at,fstop=direction
        eye=np.array(eye)
        cx=np.linalg.inv(view(eye,np.array(at)))
        dist=np.linalg.norm(eye-focus_at)
    elif 2771<=f<2838:focal*=1.085
    if 1813<=f<=2028:
        h=static[headIndex]
        centre=h[:3,:3]@np.array([1.1,-14.15,-4.32])+h[:3,3]
        u=ramp(1813,1883,f)
        # Slightly below the middle until the visor comes into view.
        dist=dist*(1-u)+np.linalg.norm(eye-centre)*u
        if u:
            at=np.array(at)*(1-u)+(centre+np.array([0.,.45,1.55]))*u
            at+=np.array([1.26,2.5,-1.8])*ramp(1920,1984,f)
            cx=np.linalg.inv(view(eye,at))
            focal=focal*(1-u)+np.clip(.48*dist,7.7,10.8)*u
    return cx,eye,focal,dist,direction

def pose(f):
    return evaluated(f)
def render(f):
    global lastFrame,lastMatrices,lastVP
    cx,eye,focal,dist,direction=pose(f)
    if direction:fstop=direction[-1]
    obj[:,:16]=static.transpose(0,2,1).reshape(len(meta),16)
    BindBuffer(37074,buf);BufferData(37074,obj.nbytes,obj.ctypes.data,35040);BindBufferBase(37074,2,buf)
    near=min(20.,max(.062,float(dist)*.078));vp=projection(focal,n=near)@np.linalg.inv(cx)
    micro=1720<=f<2161
    idx=9 if micro else -1
    w=38 if micro else 204 if 780<=f<1720 or 2161<=f<2455 or 3121<=f<=3314 or f>=3521 else 113
    target=eye-cx[:3,2]*dist
    light=shadows(target,w)
    vals=[(440,0),(480,1),(522,.28),(555,.87),(593,0)]
    press=float(np.interp(f,*zip(*vals)))
    night=.51*ramp(2240,2450,f)+.28*ramp(2450,2620,f)-.14*ramp(3060,3082,f)+.19*ramp(3430,3500,f)
    if f<2161:night=.46+.24*(1.-ramp(614,788,f)) if not micro else .37
    if 2161<=f<2450:night+=.46*(1.-ramp(2161,2449,f))
    if f>=2450:night+=.14
    pos,rad,_=leader(f)
    cmat=np.zeros((11,4),'f')
    for j,k in enumerate(flames):
        t=static[k]
        cmat[j,:3]=t[:3,3]+1.43*t[:3,2]
        cmat[j,3]=min(1.,np.linalg.norm(t[:3,2]))*(1.+.075*math.sin(j*23.7+f*.16))
    ClearColor(0,0,0,0);Enable(2929);DepthMask(1);Disable(3042)
    sm.bind();shad(vp=light,frame=f,press=press,stage=idx);draw(0 if not micro else 4+idx)
    origin=np.array([104.,-66.,19.265]);aim=static[headIndex,:3,3]+static[headIndex,:3,:3]@np.array([1.1,-14.15,-4.32])
    mvp=projection(14,1.)@view(origin,aim)
    lights=np.zeros((10,4),'f')
    if 2161<=f<2608:
        for j in range(10):
            path,radius,_=convoy(f,j);lights[j]=[*path,radius]
    if lastFrame!=f-1 or f in CUTS:
        lastVP=vp.copy();lastMatrices=static.copy()
    before=np.ascontiguousarray(lastMatrices.transpose(0,2,1))
    BindBuffer(37074,prevBuffer);BufferData(37074,before.nbytes,before.ctypes.data,35040);BindBufferBase(37074,3,prevBuffer)
    kw=dict(lastVP=lastVP,stage=idx,guide=(*pos,rad),lightVP=light,frame=f,press=press,night=night,scaleShadow=w,feetA=static[names.index('靴'),:3,3],feetB=static[names.index('靴.001'),:3,3],headXYZ=static[headIndex,:3,3],shadowTex=sm.d,mirrorVP=mvp,cursor=static[cursor,:3,3])
    # Each depression is a separate lighting event, including the repeated notes.
    voices=[]
    for t,pitch,o in reversed(NOTES):
        if 0<=f-t<=54:
            voices.append((*CENTRES[o],float(f-t),float(pitch)))
    while len(voices)<3:voices.append((0.,0.,-1.,0.))
    kw.update(voice0=voices[0],voice1=voices[1],voice2=voices[2])
    kw.update(inHood=np.linalg.inv(static[headIndex]),inJacket=np.linalg.inv(static[contact.bd]),handA=static[contact.arms[0],:3,3],handB=static[contact.arms[1],:3,3])
    def paint(eye,vp,stage):
        shader(eye=eye,vp=vp,**kw,**{'pass':stage})
        Uniform4fv(GetUniformLocation(shader.id,b'motes[0]'),10,lights.ctypes.data)
        Uniform4fv(GetUniformLocation(shader.id,b'candles[0]'),11,cmat.ctypes.data)
    ClearColor(.019,.04,.085,1)
    if 2771<=f<=2837:
        mirror.bind();paint(origin,mvp,1);draw(3)
    raw.bind(False)
    DrawBuffers(2,byref(both));ClearColor(0.,0.,0.,0.);Clear(16640)
    kw['mirrorTex']=mirror.c
    if micro or 780<=f<1720:
        DrawBuffers(1,byref(single))
        Disable(2929);DepthMask(0)
        sky(inverseView=np.linalg.inv(vp),stage=idx,frame=f);fs.draw()
        Enable(2929);DepthMask(1)
        DrawBuffers(2,byref(both))
    paint(eye,vp,0);draw(1 if not micro else 4+idx)
    DrawBuffers(1,byref(single))
    ColorMask(1,1,1,0)
    Enable(3042);DepthMask(0);BlendFunc(770,771)
    if not micro:draw(2)
    particles(f,vp,eye)
    stars.show(f,vp,eye,idx,cmat,static[cursor,:3,3],static[contact.arms[1],:3,3])
    ColorMask(1,1,1,1)
    Disable(3042);DepthMask(1);Disable(2929)
    setupmip(raw.c)
    focus.bind()
    sharp=2.35 if micro else 1.9 if 2161<=f<=2454 or 3121<=f<=3314 or f>=3521 else 2.68
    if direction:sharp=fstop
    dof(src=raw.c,depth=raw.d,motion=velocity,size=(rw,rh),frame=f,lens=focal,focus=dist,sharp=sharp,nearZ=near);fs.draw()
    setupmip(focus.c)
    final.bind();tone(rgba=focus.c,size=(rw,rh),frame=f,exposure=.86);fs.draw()
    if GetError():raise RuntimeError('OpenGL rendering failure')
    lastVP=vp.copy();lastMatrices=static.copy();lastFrame=f
    return final.read()
if opt.bake_poses:
    selected=sorted(set(hero+[cursor]+contact.tokens+[i for i,n in enumerate(names) if n.startswith(('灯绳','串灯','接头','勺柄','凸勺背','键床','标题','年款'))]))
    poses=np.empty((3600,len(selected),4,4),'f')
    camera=np.empty((3600,19),'f')
    for f in range(1,3601):
        cx,eye,focal,dist,direction=pose(f)
        poses[f-1]=static[selected]
        camera[f-1]=[*cx.ravel(),focal,dist,54/direction[-1]]
    assert np.isfinite(poses).all() and np.isfinite(camera).all()
    np.savez(root/'展映矩阵.npz',poses=poses,camera=camera,names=np.array(names)[selected])
    print('Baked',poses.shape,camera.shape)
if opt.frames:
    for f in map(int,opt.frames.split(',')):
        pic=render(f)
        Image.fromarray(pic).save(root/('%04d.jpg'%f),quality=96,subsampling=0)
    print('Still seconds',time.monotonic()-start)
if opt.output:
    cfg=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n','-f','rawvideo','-s',str(W)+'x'+str(H),'-pix_fmt','rgb24','-framerate','60','-i','pipe:0','-ss','%.9f'%((opt.first-1)/60),'-i','混音.wav','-map','0:v:0','-map','1:a:0','-t','%.9f'%((opt.last-opt.first+1)/60),'-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','15','-threads','10','-x264-params','aq-mode=3:aq-strength=0.82','-g','120','-bf','3','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',str(opt.output)]
    if opt.nvenc:
        import imageio_ffmpeg
        cfg[0]=imageio_ffmpeg.get_ffmpeg_exe()
        cfg[cfg.index('-c:v'):cfg.index('-g')]=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','17.8','-b:v','0','-maxrate','60M','-bufsize','108M','-multipass','fullres','-spatial-aq','1','-aq-strength','7','-rc-lookahead','18','-profile:v','high']
    pipe=subprocess.Popen(cfg,stdin=subprocess.PIPE)
    stamp=time.monotonic()
    try:
        for f in range(opt.first,opt.last+1):
            pipe.stdin.write(render(f))
            if f%120==0 or f==opt.first: print(f,'of',opt.last,'elapsed',round(time.monotonic()-stamp,1),flush=True)
    finally:
        pipe.stdin.close();rc=pipe.wait()
    if rc:raise RuntimeError('ffmpeg exit '+str(rc))
    print('COMPLETE',opt.output,flush=True)

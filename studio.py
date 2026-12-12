import bpy as B, bmesh, sys,os,math,random,time,json,shutil
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,exp,radians as rad
from mathutils import Vector as V,Matrix,Euler,Quaternion
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import timing as T
C=B.context; D=B.data
def setup():
    global S,cam,cl
    B.ops.wm.read_factory_settings(use_empty=True)
    S=C.scene; S.name='The Eleventh Candle'; cl=S.collection
    S.unit_settings.system='METRIC';S.unit_settings.scale_length=.001
    r=S.render;r.engine='CYCLES';r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
    r.fps=60;r.fps_base=1;S.frame_start=1;S.frame_end=3600;r.use_persistent_data=True
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.world=D.worlds.new('夜色');S.world.use_nodes=True
    S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.085,.12,.22,1)
    S.world.node_tree.nodes.get('Background').inputs[1].default_value=.42
    S.cycles.seed=1112;S.cycles.use_animated_seed=False
    cam=obj('摄影机',D.cameras.new('Vista'));S.camera=cam;cam.data.clip_start=.015;cam.data.clip_end=4000
    cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
def device():
    pref=C.preferences.addons['cycles'].preferences
    for kind in ['OPTIX','CUDA']:
        try:
            pref.compute_device_type=kind;pref.get_devices()
            good=[d for d in pref.devices if d.type==kind]
            if good:
                for d in pref.devices:d.use=d.type==kind
                C.scene.cycles.device='GPU';print('Device',kind,good[0].name,flush=True);return
        except Exception as e:print(e)
    C.scene.cycles.device='CPU'
def col(n):
    global cl
    cl=D.collections.new(n);S.collection.children.link(cl)
def obj(n,data=None,p=(0,0,0),parent=None,m=None):
    a=D.objects.new(n,data);cl.objects.link(a);a.parent=parent;a.location=p
    if m and not len(data.materials):data.materials.append(m)
    return a
def rgb(h):
    if type(h)!=str:return h
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(n,h,r=.45,metal=0,glow=0,trans=0,coat=0,sub=0):
    a=D.materials.new(n);a.use_nodes=True;b=a.node_tree.nodes.get('Principled BSDF');c=(*rgb(h),1)
    a.diffuse_color=c
    for k,v in [('Base Color',c),('Roughness',r),('Metallic',metal),('Emission Color',c),('Emission Strength',glow),('Transmission Weight',trans),('Coat Weight',coat),('Coat Roughness',.1),('Subsurface Weight',sub),('Subsurface Scale',.6),('IOR',1.49)]:b.inputs[k].default_value=v
    return a
def tex(m,sc,strength,dist,lo=None,hi=None,stretch=None):
    nt=m.node_tree;mk=nt.nodes.new;ln=nt.links.new;b=nt.nodes.get('Principled BSDF')
    n=mk('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=4
    tc=mk('ShaderNodeTexCoord');vec=tc.outputs['Object']
    if stretch:
        u=mk('ShaderNodeVectorMath');u.operation='MULTIPLY';u.inputs[1].default_value=stretch;ln(vec,u.inputs[0]);vec=u.outputs[0]
    ln(vec,n.inputs[0]);d=mk('ShaderNodeBump');d.inputs['Strength'].default_value=strength;d.inputs['Distance'].default_value=dist
    ln(n.outputs[0],d.inputs['Height']);ln(d.outputs[0],b.inputs['Normal'])
    if lo:
        ramp=mk('ShaderNodeValToRGB');a,z=ramp.color_ramp.elements
        a.position=.24;z.position=.75;a.color=(*rgb(lo),1);z.color=(*rgb(hi),1)
        ln(n.outputs[0],ramp.inputs[0]);ln(ramp.outputs[0],b.inputs['Base Color'])
    return m
def transparent(m,amt):
    nt=m.node_tree;mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=amt
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0]);return m
def mesh(n,v,f,m,p=(0,0,0),par=None,smooth=True):
    d=D.meshes.new(n);d.from_pydata(v,[],f);d.update()
    if smooth:d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    return obj(n,d,p,par,m)
cache={}
def primitive(n,k,p,size,m,par=None,b=0,seg=24):
    key=k,tuple(size),m.name,b,seg
    if key in cache:return obj(n,cache[key],p,par)
    if k=='box' and b:
        b=min(b,min(size)*.49);v=[];f=[];idx={}
        half=V(size)*.5;inner=half-V((b,b,b))
        def ix(pos):
            key=tuple(round(x,6) for x in pos)
            if key not in idx:
                c=V([max(-a,min(a,x)) for a,x in zip(inner,pos)])
                idx[key]=len(v);v.append(c+(pos-c).normalized()*b)
            return idx[key]
        for axis in range(3):
            j=(axis+1)%3;l=(axis+2)%3
            for side in (-1,1):
                grid=[]
                for u in range(10):
                    for w in range(10):
                        pt=V((0,0,0));pt[axis]=side*half[axis]
                        for a,i in [(j,u),(l,w)]:pt[a]=(-half[a]+i*b/4) if i<5 else (half[a]-(9-i)*b/4)
                        grid.append(ix(pt))
                        if u and w:f.append((grid[-12],grid[-2],grid[-1],grid[-11])[::side])
        a=mesh(n,v,f,m,p,par);cache[key]=a.data;return a
    bm=bmesh.new()
    if k=='box':bmesh.ops.create_cube(bm,size=1)
    elif k=='ball':bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=max(6,seg//2),radius=1)
    else:bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=1,radius2=float(k),depth=1)
    bmesh.ops.scale(bm,vec=size,verts=bm.verts[:])
    bm.normal_update()
    if b:bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:] if k=='box' else [e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<.001],offset=b,segments=6,affect='EDGES')
    bm.normal_update()
    for f in bm.faces:f.smooth=(k=='ball' or (k!='box' and abs(f.normal.z)<.999) or (b and len(f.verts)<6))
    d=D.meshes.new(n);bm.to_mesh(d);bm.free();cache[key]=d
    return obj(n,d,p,par,m)
def box(n,p,s,m,b=0,par=None):return primitive(n,'box',p,s,m,par,b)
def ball(n,p,s,m,par=None,seg=24):return primitive(n,'ball',p,(s,s,s) if type(s) in (float,int) else s,m,par,0,seg)
def cyl(n,p,r,h,m,par=None,top=1,b=0,seg=48):return primitive(n,top,p,(r,r,h),m,par,b,seg)
def path(n,pts,r,m,par=None,loop=False,res=3):
    d=D.curves.new(n,'CURVE');d.dimensions='3D';d.resolution_u=2;d.bevel_depth=r;d.bevel_resolution=res;d.use_fill_caps=True
    sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
    for a,v in zip(sp.points,pts):a.co=(*v,1)
    sp.use_cyclic_u=loop;return obj(n,d,(0,0,0),par,m)
def ring(n,p,rad,r,m,par=None,N=72):
    a=path(n,[(rad*cos(i*tau/N),rad*sin(i*tau/N),0) for i in range(N)],r,m,par,True);a.location=p;return a
def rod(n,a,b,r,m,par=None):
    u,v=V(a),V(b);o=cyl(n,(u+v)/2,r,(u-v).length,m,par,seg=12);o.rotation_euler=(v-u).to_track_quat('Z','Y').to_euler();return o
def label(n,txt,p,w,m,par=None,upright=True,font=None):
    d=D.curves.new(n,'FONT');d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.003;d.bevel_depth=.001;d.resolution_u=8
    if font and Path(font).is_file():d.font=D.fonts.load(font,check_existing=True)
    a=obj(n,d,p,par,m);a.rotation_euler.x=pi/2 if upright else 0
    tmp=a.to_mesh();xs=[v.co.x for v in tmp.vertices];a.to_mesh_clear()
    a.scale=(min(w/(max(xs)-min(xs)),5.8 if len(txt)==1 else 1e4),)*3;return a
def light(n,p,c,w,s=0,target=None,par=None):
    d=D.lights.new(n,'AREA' if target else 'POINT');d.energy=w;d.color=rgb(c);a=obj(n,d,p,par)
    if target:
        d.shape='RECTANGLE';d.size=s;d.size_y=s*.6;a.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    else:d.shadow_soft_size=s
    return a
def camera(p,q,lens=65,stop=18,focus=None):
    cam.location=p;cam.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    cam.data.dof.focus_distance=(V(focus if focus!=None else q)-V(p)).length;cam.data.dof.aperture_fstop=.001*stop
def palettes():
    global blue,fur,rub,sole,lens,trim,ice,snow,cyan,black,gold,crystal,glass,steel
    blue=tex(mat('矢车菊 • 短绒','3863fa',.78),13,.28,.028,'1942ca','648fff')
    blue.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.085
    fur=mat('绒丝','628aff',.73);rub=tex(mat('软胶','477afa',.78,sub=.034),16,.24,.023)
    sole=mat('鞋底','152876',.74);trim=mat('滚边','14275c',.34,.16)
    lens=tex(mat('黑镜','141f45',.145,.25,coat=.22),2,.03,.002,stretch=(1,1,60))
    glass=transparent(mat('微弧玻璃','ebf9ff',.055,trans=1,coat=.05),.975)
    crystal=transparent(mat('PC • 厚壁','bde6ff',.075,trans=.94,coat=.23),.88)
    ice=mat('冰蓝','65eaff',.28,glow=1.65);cyan=mat('蓝焰','27baff',.26,glow=6)
    snow=mat('瓷白','e6edff',.29,coat=.27);black=mat('石墨','172139',.38,.32);gold=mat('蜜糖','ffad47',.32,glow=5);steel=mat('银','ccd5df',.11,1)
def gridfaces(n,k,cap=True):
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]
    if cap:fs.extend([tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))])
    return fs
def pillow(n,p,w,h,dep,corner,m,par,bulge=.3):
    outline=[]
    for a in range(4):
        for j in range(13):
            t=(a+j/12)*pi/2
            outline.append(((w/2-corner)*(1 if a in (0,3) else -1)+corner*cos(t),(h/2-corner)*(1 if a<2 else -1)+corner*sin(t)))
    layers=[(.1,dep*.5),(.95,dep*.5),(1,dep*.28),(1,-dep*.18),(.99,-dep*.39),(.965,-dep*.5)]+[(f,-dep*.5-bulge*(1-f*f)) for f in (.87,.68,.5,.3,.12,.025)]
    v=[(x*s,y,z*s) for s,y in layers for x,z in outline]
    return mesh(n,v,gridfaces(len(outline),len(layers)),m,p,par)
exec(compile((ROOT/'软雕.py').read_text('utf8'),str(ROOT/'软雕.py'),'exec'))
def hood(par,rich):
    pts=[(.35,14.64),(-2.15,16.35),(-5.16,16.69),(-8.43,16.21),(-11.2,14.26),(-12.7,11.61),(-13.02,9.47),(-15.23,8.98),(-18.21,6.94),(-20.27,3.71),(-21.03,.37),(-20.89,-3.24),(-20.02,-5.66),(-18.88,-6.79),(-18.74,-9.12),(-17.55,-11.87),(-14.69,-14.54),(-11.79,-15.69),(-7,-16.07),(-.18,-16.14),(7.63,-16.07),(12.44,-15.76),(15.62,-14.03),(17.83,-11.66),(18.94,-8.95),(19,-6.04),(20.45,-4.16),(21,-1.18),(20.62,1.79),(19.4,4.34),(17.59,6.28),(15.01,7.73),(14.62,9.84),(13.05,12.43),(10.44,14.51),(7.47,15.65),(4.42,15.74),(2.15,15.36)]
    pts=[V((a,b)) for a,b in pts];out=[]
    for i,c in enumerate(pts):
        a,b,d,e=pts[i-1],c,pts[(i+1)%len(pts)],pts[(i+2)%len(pts)]
        for j in range(5):
            t=j/5;out.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    def loc(i,t):
        x,z=out[i];q=cos(t)**.49
        # Hand-shaped lobes carry through the sides of the head.
        valley=exp(-((x-.42)/2.16)**2)*max(0,z-10)/5
        return V((x*q,-13.61*sin(t),z*q+.19*sin(t)-.52*valley*sin(2*t)**2))
    K=55;N=len(out);v=[loc(i,(j/(K-1)-.5)*3.138) for j in range(K) for i in range(N)]
    a=mesh('云头 • 双峰',v,gridfaces(N,K),blue,(0,0,0),par)
    a.shape_key_add(name='Basis');k=a.shape_key_add(name='贴框挤压')
    for pt in k.data:pt.co.x*=1-.15*(abs(pt.co.x)/21)**2;pt.co.z*=1.032
    rng=random.Random(5021);hv=[];hf=[]
    for j in range(93000 if rich else 5300):
        i=rng.randrange(N);t=rng.uniform(-1.36,1.37);u=rng.random()
        x=loc(i,t);y=loc((i+1)%N,t);p=x.lerp(y,u)
        no=(y-x).cross(loc(i,t+.008)-x).normalized()
        if no.dot(p)<0:no=-no
        q=p+no*rng.uniform(.115,.32)+V((rng.uniform(-.07,.07),0,rng.uniform(-.08,.02)))
        b=V((no.z,no.x,no.y))*(.016 if rich else .025);j=len(hv)
        hv.extend([p-b-no*.025,p+b-no*.025,q]);hf.append((j,j+1,j+2))
    h=mesh('轮廓短毛',hv,hf,fur,(0,0,0),par,False);h.shape_key_add(name='Basis');hk=h.shape_key_add(name='挤压')
    for pt in hk.data:pt.co.x*=1-.15*(abs(pt.co.x)/21)**2;pt.co.z*=1.032
    k.value=hk.value=0;a.active_shape_key_index=h.active_shape_key_index=0
    print('key',k.value,[max(p.co.x for p in y.data) for y in a.data.shape_keys.key_blocks]);return k,hk
def rig(rich=False):
    col('01 · Codex')
    root=obj('Codex');ad=D.armatures.new('Codex 骨架');ar=obj('表演骨架',ad,parent=root);C.view_layer.objects.active=ar
    B.ops.object.mode_set(mode='EDIT')
    parts=['Head','Body','Arm.L','Arm.R','Boot.L','Boot.R']
    for name in parts:
        b=ad.edit_bones.new(name);b.head=(0,-1,0);b.tail=(0,0,0)
    B.ops.object.mode_set(mode='OBJECT')
    joints=[]
    for name in parts:
        a=obj(name,None,parent=ar);a.parent_type='BONE';a.parent_bone=name;joints.append(a)
    head,body,L,R,F,G=joints
    keys=hood(head,rich)
    mask_window(head)
    cursor=box('11 • 唯一光条',(5.88,-14.36,-6.41),(5.99,.84,1.47),ice,.414)
    jacket(body)
    for x in (L,R):mitten(x)
    for x in (F,G):slipper(x)
    bones=list(ar.pose.bones)
    for b,p in zip(bones,[(0,0,33.5),(0,0,12.25),(-12,0,11),(12,0,11),(-4.75,0,3.76),(4.75,0,3.76)]):b.location=p
    bones[2].rotation_quaternion=Euler((0,.42,0)).to_quaternion();bones[3].rotation_quaternion=Euler((0,-.42,0)).to_quaternion()
    return root,ar,keys,head,cursor
def quality(mode='test',width=768,samples=12):
    r=S.render;r.resolution_x=width;r.resolution_y=width*9//16;r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB';r.image_settings.compression=12
    c=S.cycles;c.samples=samples;c.max_bounces=6;c.transmission_bounces=5;c.transparent_max_bounces=12;c.diffuse_bounces=2;c.glossy_bounces=3
    c.use_adaptive_sampling=samples>=32;c.adaptive_threshold=.009;c.use_denoising=True;c.denoiser='OPTIX' if c.device=='GPU' else 'OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    if mode=='master':
        c.max_bounces=12;c.transparent_max_bounces=24;c.diffuse_bounces=4;c.transmission_bounces=10
        c.denoiser='OPENIMAGEDENOISE';r.use_motion_blur=True;r.motion_blur_shutter=.42
        r.image_settings.media_type='MULTI_LAYER_IMAGE';r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP'
        l=S.view_layers[0];l.use_pass_z=True;l.use_pass_glossy_direct=True;l.use_pass_glossy_indirect=True;l.use_pass_object_index=True;l.cycles.denoising_store_passes=True
def shoot(fn):
    start=time.perf_counter();S.render.filepath=str(ROOT/fn);B.ops.render.render(write_still=True);print('SHOT',fn,round(time.perf_counter()-start,3),flush=True)
def portrait():
    setup();device();quality(width=864,samples=24);palettes()
    root,ar,keys,head,cursor=rig(True);cursor.parent=head
    col('02 · 试光');box('地面',(0,0,-2.05),(800,800,4),mat('台','535e77'),1)
    light('窗',(-47,-38,91),'d9ecff',117000,80,(0,0,24));light('暖',(55,-31,42),'ffce9b',39000,49,(0,0,24));light('边',(-11,43,63),'a9d9ff',94000,48,(0,0,27))
    light('补',(0,-62,28),'adcaff',4800,27,(0,0,20))
    box('实物尺寸开关',(35,0,4),(18,18,8),black,1.4);box('键面',(35,0,10),(17.6,17.6,6.5),crystal,1.8)
    cam.data.type='ORTHO';cam.data.ortho_scale=104;cam.data.dof.use_dof=False
    print('shoe',len(D.objects['靴'].data.polygons),[tuple(f.normal) for f in list(D.objects['靴'].data.polygons)[-6:]])
    for i,t in enumerate([0,pi/2,pi,-.66]):
        root.rotation_euler.z=t;camera((0,-173,25 if i<3 else 67),(0,0,25));shoot('造型/试装'+str(i)+'.png')
if __name__=='__main__':portrait()

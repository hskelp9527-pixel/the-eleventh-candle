"""把放映器的最终世界矩阵反解回 Blender 原始骨架。
用法：blender -b 原始工程.blend --python-exit-code 2 -P 烘焙修正.py -- 缓存目录
缓存目录提供 展映矩阵.npz，输出到该目录中的同名工程，不覆盖源工程。
在已有烘焙副本上用相同命令并追加 --verify 可只进行复查。
"""
from pathlib import Path
import sys, hashlib, time
import bpy as B
from mathutils import Matrix
import numpy as np

D=B.data
S=B.context.scene
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]).resolve()
archive=folder/'展映矩阵.npz'
source=Path(D.filepath).resolve()
target=folder/source.name
basedir=Path(__file__).resolve().parent
stamp=time.monotonic()
with np.load(archive,allow_pickle=False) as z:
    names=z['names'].tolist()
    poses=z['poses']
    camera=z['camera']
N=3600
assert poses.shape==(N,len(names),4,4) and camera.shape==(N,19)
assert np.isfinite(poses).all() and np.isfinite(camera).all()
assert len(names)==len(set(names)) and all(k in S.objects for k in names)
assert S.frame_start==1 and S.frame_end==N
assert S.render.fps==60
world={k:poses[:,i] for i,k in enumerate(names)}
O=D.objects
inv=np.linalg.inv
frame_numbers=np.arange(1,N+1,dtype=np.float32)
key_total=0
def log(*v):
    print('[EC]',round(time.monotonic()-stamp,2),*v,flush=True)

def storage(item):
    """Preserve the source action in the file for editorial comparison."""
    if item.animation_data and item.animation_data.action:
        item.animation_data.action.use_fake_user=True
    item.animation_data_clear()
    action=D.actions.new(item.name+'·展映')
    anim=item.animation_data_create()
    anim.action=action
    slot=action.slots.new(item.id_type,item.name)
    anim.action_slot=slot
    return action.layers.new('展映').strips.new(type='KEYFRAME').channelbags.new(slot)

def channel(bag,path,values,index=0):
    global key_total
    a=np.ascontiguousarray(values,dtype=np.float32)
    # Remove only flat interiors; endpoints on a hold are significant.
    changed=a[1:]!=a[:-1]
    use=np.r_[True,changed]|np.r_[changed,True]
    pts=np.column_stack((frame_numbers[use],a[use])).astype('f')
    c=bag.fcurves.new(path,index=index)
    c.keyframe_points.add(len(pts))
    c.keyframe_points.foreach_set('co',pts.ravel())
    for k in c.keyframe_points:k.interpolation='LINEAR'
    c.extrapolation='CONSTANT'
    c.update()
    key_total+=len(pts)

def transforms(bag,mats,prefix=''):
    values=np.empty((N,10),dtype='f')
    last=None
    for j,m in enumerate(mats.tolist()):
        xyz,q,scale=Matrix(m).decompose()
        # Quaternion hemispheres agree even across half-turns; zero-sized
        # effects carry the last rotation through their inactive spans.
        if last is not None:
            if max(scale)<1.e-8:q=last.copy()
            if q.dot(last)<0:q.negate()
        last=q
        values[j]=(*xyz,*q,*scale)
    for name,idx,num in [('location',0,3),('rotation_quaternion',3,4),('scale',7,3)]:
        for i in range(num):
            channel(bag,prefix+name,values[:,idx+i],i)

def local_action(o,mats):
    if not np.any(mats!=mats[0]):
        if o.animation_data:
            if o.animation_data.action:o.animation_data.action.use_fake_user=True
            o.animation_data_clear()
        o.matrix_basis=Matrix(mats[0].tolist())
    else:
        o.rotation_mode='QUATERNION'
        transforms(storage(o),mats)

def root_motion():
    # The motion root is driven exclusively by location and yaw. Reading
    # its six curves keeps the scene and all unrelated actions untouched.
    root=O['Codex']
    actions=root.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
    curves={(c.data_path,c.array_index):c for c in actions}
    def sample(path,i):
        c=curves[path,i]
        return np.array([c.evaluate(f) for f in range(1,N+1)])
    assert max(np.max(abs(sample('rotation_euler',j))) for j in (0,1))<1.e-6
    yaw=sample('rotation_euler',2)
    a=np.broadcast_to(np.eye(4),(N,4,4)).copy()
    a[:,0,0]=a[:,1,1]=np.cos(yaw)
    a[:,1,0]=np.sin(yaw)
    a[:,0,1]=-np.sin(yaw)
    for i in range(3):a[:,i,3]=sample('location',i)
    return a

def bake():
    if S.get('ec_baked',False):raise RuntimeError('当前工程已包含展映修正，需从原始工程重建。')
    if target.resolve()==source:raise ValueError('请使用独立缓存目录，避免覆盖源工程。')
    S.frame_set(1)
    B.context.view_layer.update()
    rig=O['表演骨架']
    bones=rig.pose.bones
    ref={'Head':'云头 • 双峰','Body':'胸口常亮','Arm.L':'手套','Arm.R':'手套.001',
         'Boot.L':'靴','Boot.R':'靴.001'}
    root=root_motion()
    root_inv=inv(root)
    parent_inv={'Codex':root_inv}
    bag=storage(rig)
    for joint,mesh in ref.items():
        child=O[mesh]; empty=O[joint]; bone=bones[joint]
        assert child.parent==empty and empty.parent==rig and empty.parent_bone==joint
        assert bone.parent is None and empty.matrix_basis.is_identity
        assert child.matrix_parent_inverse.is_identity
        assert empty.matrix_parent_inverse.is_identity
        # Blender's BONE parent origin is the tail. Remove rest pose and
        # the tail displacement separately to reconstruct matrix_basis.
        parent=world[mesh]@inv(np.asarray(child.matrix_basis))
        rest=inv(np.asarray(bone.bone.matrix_local))
        tail=np.eye(4)
        tail[1,3]=-bone.bone.length
        basis=rest@root_inv@parent@tail
        parent_inv[joint]=inv(parent)
        bone.rotation_mode='QUATERNION'
        transforms(bag,basis,bone.path_from_id()+'.')
    log('six original pose bones animated')
    # The title and year share a single reveal. Preserve the common pivot.
    if '标题' in world and '年款' in world:
        title=O['标题']; pivot=title.parent
        if pivot and pivot==O['年款'].parent:
            group=world['标题']@inv(np.asarray(title.matrix_basis))
            local_action(pivot,group)
    else:pivot=None
    for k,mats in world.items():
        o=O[k]
        if pivot and o.parent==pivot:continue
        if o.parent:
            assert o.matrix_parent_inverse.is_identity
            p=o.parent.name
            if p in parent_inv:
                mats=parent_inv[p]@mats
                if not o.animation_data and np.max(np.abs(mats-np.asarray(o.matrix_basis)))<.0001:continue
            else:
                assert not o.parent.animation_data
                mats=inv(np.asarray(o.parent.matrix_world))@mats
        local_action(o,mats)
    cam=S.camera
    assert cam.parent is None
    local_action(cam,camera[:,:16].reshape(N,4,4))
    data=storage(cam.data)
    channel(data,'lens',camera[:,16])
    channel(data,'dof.focus_distance',camera[:,17])
    channel(data,'dof.aperture_fstop',camera[:,18]/1000.)
    S['ec_baked']=True
    S['ec_pose_count']=len(names)
    S['ec_musical_contacts']=25
    S['ec_pose_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
    S['ec_bake_notes']='已烘焙六根表演骨骼、接触修正、光条与摄影机。屏幕压缩保留为几何节点。'
    # The embedded scripts are an editable snapshot, not startup handlers.
    for src in basedir.iterdir():
        if src.is_file() and src.suffix in ('.py','.glsl','.frag','.vert'):
            t=D.texts.get(src.name) or D.texts.new(src.name)
            t.from_string(src.read_text('utf-8-sig'))
    S.frame_set(1)
    B.context.view_layer.update()
    log('channels complete',key_total,'keyframes')

def verify():
    assert S.get('ec_baked',False)
    assert S['ec_pose_sha256']==hashlib.sha256(archive.read_bytes()).hexdigest()
    assert 'Screen plane' in O['云头 • 双峰'].modifiers
    assert 'Screen plane' in O['11 • 唯一光条'].modifiers
    assert all(O[j].parent_type=='BONE' for j in ('Head','Body','Arm.L','Arm.R','Boot.L','Boot.R'))
    assert len(D.sounds)>0 and all(s.packed_file for s in D.sounds)
    assert S.sequence_editor and len(S.sequence_editor.strips)>0
    samples=set(range(1,N+1,97))|{1,603,606,611,615,640,677,684,685,686,807,830,841,930,995,1024,
        1165,1209,1494,1529,1546,1647,1813,1900,1981,1995,2028,2067,2160,2224,2355,2390,
        2499,2630,2760,2797,2869,2900,2935,2989,3013,3061,3120,3121,3202,3265,3325,3350,3373,
        3376,3388,3413,3496,3510,3541,3558,3600}
    samples.update(m.frame for m in S.timeline_markers if m.name.startswith(('镜头','Note_')))
    # The music controls all 25 contacts, including the short same-key hops.
    sys.path.insert(0,str(basedir))
    from 乐谱 import NOTES
    samples.update(f+i for f,_,_ in NOTES for i in (-1,0,4,7))
    if '--all' in args:samples=range(1,N+1)
    peak=np.zeros(len(names))
    cam_peak=0.
    for f in sorted(samples):
        S.frame_set(f)
        observed=np.asarray([np.asarray(O[k].matrix_world) for k in names])
        err=np.max(np.abs(observed-poses[f-1]),axis=(1,2))
        peak=np.maximum(peak,err)
        cam=S.camera
        v=np.r_[np.asarray(cam.matrix_world).ravel(),cam.data.lens,cam.data.dof.focus_distance,cam.data.dof.aperture_fstop*1000.]
        cam_peak=max(cam_peak,float(abs(v-camera[f-1]).max()))
        if f%600==0:log('checked through',f)
    log('max error',[(names[j],float(peak[j])) for j in peak.argsort()[-6:]],'camera',cam_peak)
    assert max(np.max(peak),cam_peak)<.001,(np.max(peak),cam_peak)
    log('verified',len(samples),'frames',len(names),'objects',len(D.materials),'materials',len(D.sounds),'packed tracks')
    S.frame_set(1)

if '--verify' in args:
    verify()
else:
    bake()
    verify()
    B.context.preferences.filepaths.save_version=0
    B.ops.file.pack_all()
    B.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
    log('saved',target)

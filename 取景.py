"""Blender 5.2 background, sample the evaluated animation without touching the saved file."""
import sys,os,time,json,bpy as b
import numpy as np
from pathlib import Path
S=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]); out.mkdir(exist_ok=True,parents=True)
(out/'scene.json').write_text(json.dumps({'baked':bool(S.get('ec_baked',False))}),'utf8')
t0=time.monotonic()
for ob in S.objects:
    if ob.type=='MESH': ob.modifiers.clear()
S.frame_set(1210)
dg=b.context.evaluated_depsgraph_get()
def getbuf(elems,prop,dtype,n):
    a=np.empty((len(elems),n),dtype=dtype)
    elems.foreach_get(prop,a.ravel())
    return a
meta=[];key_groups=[];mats=[];moving=[];static=[];count=0;V=[];I=[];cache={}
def animated(ob):
    while ob:
        if ob.animation_data or ob.type=='ARMATURE':return True
        ob=ob.parent
    return False
def geometry(ob):
    a=ob.evaluated_get(dg)
    me=a.to_mesh()
    if len(me.loop_triangles)==0:
        a.to_mesh_clear();return None
    me.calc_loop_triangles()
    pos=getbuf(me.vertices,'co','f',3)
    normal=getbuf(me.vertices,'normal','f',3)
    idx=getbuf(me.loop_triangles,'vertices','i',3)
    if ob.type!='MESH' or not me.polygons[0].use_smooth:
        ids=getbuf(me.loop_triangles,'loops','i',3)
        ns=getbuf(me.corner_normals,'vector','f',3)
        if len(ns)==len(me.loops):
            pos=pos[getbuf(me.loops,'vertex_index','i',1).ravel()]
            normal=ns;idx=ids
    a.to_mesh_clear()
    return np.column_stack((pos,normal)),idx
for ob in S.objects:
    if ob.hide_render or ob.type not in ['MESH','CURVE','FONT'] or ob.name.startswith(('指纹','袅袅','窗格','镜片','散景','雨.')):continue
    if ob.data not in cache:cache[ob.data]=geometry(ob)
    if cache[ob.data] is None:continue
    pt,idx=cache[ob.data];m=ob.active_material
    if not m:continue
    sh=m.node_tree.nodes.get('Principled BSDF')
    color=list(m.diffuse_color)[:3]
    mat=color+[sh.inputs[x].default_value for x in ['Roughness','Metallic','Emission Strength','Subsurface Weight','Coat Weight']]
    j=len(meta)
    meta.append([ob.name,m.name,ob.users_collection[0].name,mat,ob.parent.name if ob.parent else ''])
    ancestor=ob
    while ancestor and not ancestor.name.startswith('键 '):ancestor=ancestor.parent
    key_groups.append('1234567890'.index(ancestor.name[-1]) if ancestor else -1)
    if animated(ob):moving.append((j,ob))
    static.append(list(map(tuple,ob.matrix_world)))
    V.append(np.column_stack((pt,np.full(len(pt),j,'f'))))
    I.append(idx+count)
    count+=len(pt)
print('Mesh',len(meta),len(moving),count,flush=True)
np.save(out/'keyboard.npy',np.array(key_groups,'i'))
np.save(out/'v.npy',np.concatenate(V));np.save(out/'i.npy',np.concatenate(I))
(out/'objects.json').write_text(json.dumps(meta,ensure_ascii=False),'utf8')
np.save(out/'static.npy',np.array(static,'f'))
np.save(out/'moving.npy',np.array([i for i,o in moving],'i'))
mov=[o for i,o in moving]
frames=np.lib.format.open_memmap(out/'m.npy',mode='w+',dtype='float32',shape=(3600,len(mov),4,4))
cam=np.zeros((3600,19),'f')
# Sample the fully evaluated hierarchy, including the six armature parents.
sample=sys.argv[sys.argv.index('--')+2:]
subset=[int(x) for x in sample[0].split(',')] if sample else range(1,3601)
for f in subset:
    S.frame_set(f)
    frames[f-1]=[[*map(tuple,ob.matrix_world)] for ob in mov]
    c=S.camera
    cam[f-1,:16]=np.asarray(c.matrix_world).ravel()
    cam[f-1,16:]=[c.data.lens,c.data.dof.focus_distance,c.data.dof.aperture_fstop*1000]
    if f%300==0:print(f,round(time.monotonic()-t0,2),flush=True)
np.save(out/'cam.npy',cam);frames.flush()
print('COMPLETE',flush=True)

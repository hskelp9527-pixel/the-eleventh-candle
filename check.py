"""Inspect the reopened file, including real object transforms and not just cue-sheet data."""
import bpy as B, sys, json, math
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import timing as T
S=B.context.scene;O=B.data.objects
assert S.render.engine=='CYCLES' and S.render.fps==60 and S.frame_end==3600
data,cues=T.build();T.validate(data,cues)
assert sum(o.name.startswith('11 • 唯一光条') for o in S.objects)==1
assert O['标题'].data.body=='Happy 11th Birthday, OpenAI!' and O['年款'].data.body=='2015–2026'
assert O['胸口常亮'].parent!=O['11 • 唯一光条'].parent
def lights():
    return [i for i in range(1,12) if O['火焰 %02d'%i].scale.z>.5]
report=dict(build=B.app.version_string,objects=len(S.objects),audio=[(s.name,bool(s.packed_file)) for s in B.data.sounds],fonts=[(s.name,bool(s.packed_file)) for s in B.data.fonts],times=[],keyboard=[],bar=[],screen=[])
for down,note,j in T.NOTES:
    key,world=T.KEYS[j][:2]
    key_ob=O['键 '+key]
    v=[]
    for t in (down-1,down,down+4,down+10):
        S.frame_set(t)
        z=key_ob.location.z
        v.append(round(z,4))
        assert abs(O['EC_'+key+'_'+world]['press']*3+z)<.001
    assert abs(v[0])<.001 and abs(v[1])<.001 and v[2]<-2 and v[3]>0,(down,v)
    report['keyboard'].append((T.LETTERS[j],world,down,v,note,800*(down-1)))
for f,n in [(1,0),(2607,10),(2641,10),(3060,10),(3061,11),(3427,11),(3491,1),(3496,0),(3600,0)]:
    S.frame_set(f);act=lights();report['times'].append((f,act));assert len(act)==n,(f,n,act)
    assert (O['蓝光源'].data.energy>0)==(11 in act)
for f in [1,151,2869,2935,2989,3013,3061,3496,3502,3541,3583,3600]:
    S.frame_set(f)
    u=O['11 • 唯一光条'];chest=O['胸口常亮'];hd=O['Head']
    assert not chest.hide_render and abs(chest.scale.z-1)<.001
    pp=hd.matrix_world.inverted()@u.matrix_world.translation
    report['bar'].append([f,list(u.matrix_world.translation),list(pp)])
    if f<=2869 or f>=3541:assert (pp-__import__('mathutils').Vector((5.88,-14.36,-6.41))).length<.013,(f,pp)
def world_y(name):
    a=O[name];return [float((a.matrix_world@v.co).y) for v in a.data.vertices]
for f in list(range(50,86))+list(range(632,656)):
    S.frame_set(f);ar=O['手套'];right=O['防滑底.001']
    report['screen'].append(dict(f=f,glove_near_mm=round(min(world_y(ar.name)),3),last_sole_far_mm=round(max(world_y(right.name)),3)))
(here/'绑定检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('RIG OK',report['times'],report['audio'],report['fonts'])

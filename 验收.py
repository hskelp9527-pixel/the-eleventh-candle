"""检查星愿版实际导出的姿势。先运行 放映.py --bake-poses，再运行 python 验收.py 绝对缓存目录。
快速抽查可附加 --quick。默认逐帧，以原始网格的水平截面检查软手套和软甲。
肩膀、靴口与身体、头底与躯干必须有合理嵌合。面罩、手脚、蛋糕和键面检查避让。
"""
import json,sys
from pathlib import Path
import numpy as np
from timing import KEYS
from 乐谱 import NOTES, FIRST, CENTRES, LETTERS, height
from 飞行 import convoy

base=Path(sys.argv[1])
mesh=np.load(base/'v.npy',mmap_mode='r')
meta=json.loads((base/'objects.json').read_text('utf8'))
names=[v[0] for v in meta]
raw=np.load(base/'展映矩阵.npz',allow_pickle=False)
poses=raw['poses']
M=dict(zip(raw['names'],poses.transpose(1,0,2,3)))
assert np.isfinite(poses).all() and np.isfinite(raw['camera']).all()
slots=mesh[:,6].astype(np.int32)
quick='--quick' in sys.argv
def points(name):
    return np.unique(mesh[slots==names.index(name),:3],axis=0)
def probe(a,cloud):
    return cloud@a[:,:3,:3].transpose(0,2,1)+a[:,None,:3,3]
def report(tag,a,lo=None,hi=None,start=1):
    print('%-24s min %7.4f @ %d   max %7.4f @ %d'%(tag,a.min(),a.argmin()+start,a.max(),a.argmax()+start),flush=True)
    if (lo is not None and a.min()<lo) or (hi is not None and a.max()>hi):
        bad=np.flatnonzero((a<(-np.inf if lo is None else lo)) | (a>(np.inf if hi is None else hi)))+start
        print('    inspect',len(bad),'frames',bad[:8],bad[-5:],flush=True)
        failures.append(tag)
def contact_volume(k,power):
    # The lofted surfaces of the hand and jacket have superelliptic sections.
    # Use their actual ring radii, including the mitten's tapered shoulder.
    v=points(k)
    z=np.unique(v[:,2])
    radii=np.array([np.max(abs(v[v[:,2]==a,:2]),axis=0) for a in z])
    aspect=radii[:,1]/radii[:,0]
    def signed(world,a):
        x=(world-a[:,None,:3,3])@np.linalg.inv(a[:,:3,:3]).transpose(0,2,1)
        q=x[:,:,2]
        ratio=np.interp(q,z,aspect)
        test=(abs(x[:,:,0])**power+abs(x[:,:,1]/ratio)**power)**(1./power)
        return np.maximum(np.maximum(q-z[-1],z[0]-q),test-np.interp(q,z,radii[:,0])).min(1)
    return signed

def placed(k):return points(k)[::(5 if quick and k not in visor else 1)]
def distance_to_caps(p,top):
    depth=np.maximum(abs(p[:,:,1])-8.82,p[:,:,2]-top)
    return np.maximum(depth,abs(p[:,:,0]-85.5)-8.82).min(1)
def gap_to_cylinder(p,xy,z0,z1,r):
    dz=np.maximum(z0-p[:,:,2],p[:,:,2]-z1)
    return np.maximum(dz,np.linalg.norm(p[:,:,:2]-xy,axis=2)-r).min(1)

failures=[]
hands=['手套','手套.001']
boots=['靴','靴.001']
visor=['压缝','陶瓷窄沿','海军蓝内层']
hood='云头 • 双峰'
torso='小软甲'
bar='11 • 唯一光条'
glove=contact_volume(hands[0],2./.957)
jacket=contact_volume(torso,2.52)
geo={n:placed(n) for n in [*hands,*boots,*visor,hood,torso,bar]}
# No point in the upper half of the hood can reach the sleeves.
geo[hood]=geo[hood][geo[hood][:,2]<2.]
def compare():
    stats=[]
    for start in range(0,3600,40):
        ix=slice(start,start+40)
        parts={n:probe(M[n][ix],vs) for n,vs in geo.items()}
        face=np.concatenate([parts[k] for k in visor],1)
        upper=np.concatenate([face,parts[hood]],1)
        data=[jacket(face,M[torso][ix]),jacket(parts[hood],M[torso][ix])]
        for j,k in enumerate(hands):
            data.extend([glove(upper,M[k][ix]),jacket(parts[k],M[torso][ix]),
                         glove(parts[boots[j]],M[k][ix]),jacket(parts[boots[j]],M[torso][ix])])
        stats.append(np.stack(data,1))
    return np.vstack(stats)
d=compare()
report('face / jacket',d[:,0],-.015)
report('head join',d[:,1],-4.5,.03)
for i,k in enumerate(hands):
    v=d[:,2+4*i:]
    report(k+' / hood and mask',v[:,0],-.015)
    report(k+' shoulder join',v[:,1],-4.,.03)
    report(k+' / boot',v[:,2],-.015)
    report(k+' boot join',v[:,3],-5.0,.03)
    lengths=np.linalg.norm(M[k][:,:3,2],axis=1)*np.ptp(points(k)[:,2])
    report(k+' length',lengths,10.,13.)
    report(k+' / key 0',distance_to_caps(probe(M[k][1676:2160],geo[k]),14.),-.015,start=1677)
for k in [*boots,torso,hood,*visor,*hands]:
    p=probe(M[k][2354:3325],geo[k])
    report(k+' / cake',gap_to_cylinder(p,[130.,-23.],2.56,19.33,19.42),-.015,start=2355)
# Validate the actual evaluated glass surfaces, not just their nominal height.
ids=np.load(base/'moving.npy')
static=np.load(base/'static.npy',mmap_mode='r')
anim=np.load(base/'m.npy',mmap_mode='r')
def sampled(k):
    i=names.index(k)
    if i in ids:return anim[:,np.searchsorted(ids,i)]
    return np.broadcast_to(static[i],(3600,4,4))
caps=[k for k in names if k.startswith('键顶')]
assert len(caps)==10
t0,t1=789,1676
notes=np.array([t-1 for t,_,_ in NOTES])
assert len(notes)==25 and len(set(notes))==25
floors=[]
for j,k in enumerate(caps):
    cap=sampled(k)
    high=cap[t0-1:t1,2,3]+points(k)[:,2].max()
    desired=np.array([height(j,f) for f in range(t0,t1+1)])
    floors.append(high)
    if np.max(abs(cap[t0-1:t1,:2,3]-CENTRES[j]))>.001:failures.append(k+' XY')
    if np.max(abs(high-desired))>.001:failures.append(k+' spring')
floors=np.asarray(floors)
for side in ['Boot.L','Boot.R']:
    ids0=[k for k,_,_,_,p in meta if p==side]
    supported=bool(ids0)
    assert supported
    # Include the sole and all five strips. The low point need not be on
    # the same strip on takeoff as it is on landing.
    def low(k):return (points(k)@M[k][t0-1:t1,2,:3].T).min(0)+M[k][t0-1:t1,2,3]
    z=np.min([low(k) for k in ids0],axis=0)
    xy=M[ids0[0]][t0-1:t1,:2,3]
    down=[]
    for f,pitch,j in NOTES:
        i=f-t0
        down.append(z[i]-floors[j,i])
        if z[i-1]-floors[j,i-1]<.2:failures.append(side+' early touch '+str(f))
        if np.max(abs(xy[i]-CENTRES[j]))>4.78:failures.append(side+' XY '+str(f))
        # Both feet follow the complete compression into frame six. The
        # shorter repeated notes leave at that point for a new vertical hop.
        if np.max(abs(z[i:i+7]-floors[j,i:i+7]))>.02:failures.append(side+' spring '+str(f))
    print(side,'25 landings (mm)',np.around(down,4),flush=True)
    if np.max(np.abs(down))>.02:failures.append(side+' down')
    # During the airborne beats every tread must clear the other caps.
    avoid=np.full(len(z),np.inf)
    for j,center in enumerate(CENTRES):
        near=(abs(xy[:,0]-center[0])<13.)&(abs(xy[:,1]-center[1])<13.9)
        avoid[near]=np.minimum(avoid[near],z[near]-floors[j,near])
    report(side+' / all glass',np.minimum(avoid,30.),-.001,start=t0)
    p=np.concatenate([probe(M[k][1676:2160],placed(k)) for k in ids0],1)
    report(side+' / key 0',distance_to_caps(p,14.),-.015,start=1677)
    report(side+' / deck',p[:,:,2].min(1)-5.,-.015,start=1677)
for k in [hood,torso,*hands,*boots]:
    # The circular invitation is only present during the final leap.
    button=sampled('声纹键')
    ix=np.flatnonzero(np.linalg.norm(button[:,:3,0],axis=1)>.0001)
    if ix.size:
        obj=probe(M[k][ix],geo[k])
        local=(obj-button[ix,None,:3,3])@np.linalg.inv(button[ix,:3,:3]).transpose(0,2,1)
        gap=gap_to_cylinder(local,[0.,0.],-.6,.6,5.08)
        report(k+' / button',gap,-.01,start=ix[0]+1)
paw=probe(M[hands[1]][3372:3380],points(hands[1]))
front=sampled('语音波形.002')[3372:3380,1,3]+points('语音波形.002')[:,1].min()
report('voice contact',front-paw[:,:,1].max(1),-.001,.10,start=3373)
a=M[bar]
assert np.max(abs(a[3012:3496,:3,3]-[130,-23,20.49]))<.005
assert np.max(abs(a[3012:3496,:2,0]))<.0002
active=np.r_[0:2869,3540:3600]
home=M[hood][active,:3,:3]@np.array([5.88,-14.36,-6.41])+M[hood][active,:3,3]
report('face bar registration',np.linalg.norm(a[active,:3,3]-home,axis=1),0.,.001)
bar_mesh=probe(a[3012:3496],points(bar))
print('bar range on cake',bar_mesh[:,:,2].min(),bar_mesh[:,:,2].max())
assert abs(float(bar_mesh[:,:,2].min())-17.29)<.005
gaps=[]
for f in range(2161,2608):
    q=[convoy(f,i) for i in range(10) if KEYS[i][4]+1<=f<KEYS[i][5]-2]
    for j,(p,r,_) in enumerate(q):
        for p2,r2,_ in q[j+1:]:gaps.append((np.linalg.norm(np.subtract(p,p2))-r-r2,f))
print('wing clearance',min(gaps))
assert min(gaps)[0]>0.
assert not failures,failures
print('OK',len(M),'objects,',len(poses),'frames')

"""灯火的信使。在同一张折纸上裁出透光孔、金边、釉彩和星纹。

局部原点在胸口，头朝 +Z，镜头在 -Y。母蝶和十只信使共用翼片网格，
四枚翼片的铰链分别打帧，镜面、阴影和微距镜头均读取同一份动画。
"""
from math import cos, sin, tau, pi, radians, sqrt
from mathutils.geometry import delaunay_2d_cdt


def _sweep(p, *curves):
    """Outline made of cubic Beziers, expressed in the local XZ plane."""
    poly = [p]
    for x1,z1,x2,z2,x3,z3 in curves:
        x,z = poly[-1]
        n = round(6 + 9 * max(abs(x3-x), abs(z3-z)))
        for k in range(1,n+1):
            t=k/n
            u=1.-t
            poly.append((u**3*x + 3*u*t*(u*x1+t*x2) + t**3*x3,
                         u**3*z + 3*u*t*(u*z1+t*z2) + t**3*z3))
    return poly


def _oval(x,z,a,b,angle=0,points=16):
    c,s=cos(angle),sin(angle)
    return [(x+c*a*cos(q)-s*b*sin(q),z+s*a*cos(q)+c*b*sin(q))
            for q in (i*tau/points for i in range(points))]


def _star(x,z,a,b,theta=.0):
    result=[]
    for i in range(8):
        t=theta+pi*i/4
        r=1 if not i%2 else .31
        result.append((x+a*cos(t)*r,z+b*sin(t)*r))
    return result


def _scale(poly, x,z, k):
    return [(x+(a-x)*k,z+(b-z)*k) for a,b in poly]


def _pattern(top):
    # Later stencils supersede earlier inks. -1 cuts all the way through.
    # 0 warm gold, 1 honey, 2 vermilion, 3 ink blue, 4 bright edge.
    if top:
        wing=_sweep((.018,.026),
            (.19,.405,.44,.585,.82,.711),
            (.912,.744,.956,.803,.988,.781),
            (1.03,.743,.92,.542,.944,.411),
            (.958,.317,.993,.252,.91,.181),
            (.785,.069,.428,-.028,.028,-.019))
        shapes=[(0,wing),(3,_scale(wing,.50,.35,.933))]
        # Three luminous cells, separated by tapered gold ribs.
        sun=_sweep((.058,.019),(.213,.384,.511,.587,.874,.662),
                   (.743,.559,.731,.429,.682,.282),(.61,.087,.344,.042,.058,.019))
        shapes.extend([(0,sun),(1,_scale(sun,.432,.317,.935))])
        shapes.append((2,_sweep((.09,.046),(.247,.269,.526,.524,.766,.55),
                               (.661,.357,.377,.127,.09,.046))))
        shapes.append((2,_sweep((.15,.049),(.466,.165,.548,.224,.694,.401),
                               (.643,.181,.568,.106,.15,.049))))
        shapes.append((0,_sweep((.092,.036),(.296,.215,.43,.408,.823,.61),
                               (.466,.391,.375,.231,.092,.036))))
        shapes.append((0,_sweep((.145,.048),(.381,.121,.629,.334,.74,.522),
                               (.679,.35,.44,.117,.145,.048))))
        # Star-shaped skylight and a thin crescent cutout along the wingtip.
        for m,w in [(3,1.0),(4,.82),(-1,.61)]:
            shapes.append((m,_star(.493,.332,.121*w,.166*w,.105)))
        shapes.extend([(4,_oval(.827,.407,.039,.089,-.30)),
                       (-1,_oval(.827,.407,.022,.069,-.30)),
                       (0,_oval(.877,.568,.026,.049,-.42)),
                       (4,_oval(.806,.246,.038,.034)),
                       (0,_oval(.717,.178,.026,.026)),
                       (4,_oval(.638,.141,.015,.015)),
                       (4,_star(.333,.291,.027,.049)),
                       (4,_star(.625,.501,.024,.034)),
                       (0,_oval(.845,.327,.012,.012))])
    else:
        wing=_sweep((.018,-.038),(.29,-.047,.646,.072,.727,-.097),
                    (.786,-.239,.637,-.276,.596,-.396),
                    (.564,-.495,.53,-.474,.498,-.689),
                    (.477,-.776,.397,-.574,.351,-.52),
                    (.245,-.411,.109,-.506,.018,-.038))
        shapes=[(0,wing),(3,_scale(wing,.346,-.264,.916))]
        petal=_sweep((.054,-.056),(.246,-.091,.641,.039,.642,-.127),
                     (.646,-.234,.51,-.273,.477,-.414),
                     (.47,-.495,.381,-.395,.274,-.369),
                     (.146,-.339,.131,-.183,.054,-.056))
        shapes.extend([(0,petal),(1,_scale(petal,.327,-.212,.89))])
        shapes.append((2,_sweep((.105,-.08),(.359,-.135,.457,-.094,.594,-.129),
                               (.532,-.219,.369,-.204,.105,-.08))))
        shapes.append((2,_sweep((.127,-.113),(.289,-.259,.396,-.235,.44,-.382),
                               (.291,-.344,.228,-.33,.127,-.113))))
        shapes.append((0,_sweep((.105,-.084),(.324,-.19,.461,-.167,.591,-.135),
                               (.491,-.193,.335,-.215,.105,-.084))))
        for m,w in [(3,1.),(0,.69),(-1,.42)]:
            shapes.append((m,_oval(.434,-.216,.092*w,.113*w,-.66)))
        shapes.extend([(4,_star(.479,-.504,.028,.076,.034)),
                       (4,_oval(.558,-.338,.019,.033,-.45)),
                       (0,_oval(.615,-.262,.02,.026,-.62)),
                       (4,_oval(.676,-.175,.018,.02)),
                       (0,_oval(.315,-.408,.028,.016,-.22)),
                       (4,_star(.242,-.204,.036,.055))])
    return shapes


def _paper(top):
    shapes=_pattern(top)
    points,faces=[],[]
    for _,poly in shapes:
        if poly[0]==poly[-1]:
            poly=poly[:-1]
        area=sum(x*b-z*a for (x,z),(a,b) in zip(poly,poly[1:]+poly[:1]))
        faces.append(list(range(len(points),len(points)+len(poly)))[::1 if area>0 else -1])
        points.extend(poly)
    # Constrain the two fold lines; adjacent colours share exactly the same
    # sheet, so they cannot z-fight even in a grazing reflection.
    folds=[]
    for k in ([.32,.73] if top else [-.4,-.87]):
        folds.append((len(points),len(points)+1))
        points.extend([(0.,0.),(1.15,k*1.15)])
    pts,_,tri,_,_,regions=delaunay_2d_cdt(points,folds,faces,1,.000008)
    batches={k:([],[]) for k in range(5)}
    maps=[{} for _ in range(5)]
    for ids,regions_in_triangle in zip(tri,regions):
        if 0 not in regions_in_triangle: continue
        code=shapes[max(regions_in_triangle)][0]
        if code<0: continue
        vs,fs=batches[code]
        lut=maps[code]
        for j in ids:
            if j in lut:continue
            lut[j]=len(vs)
            x,z=pts[j]
            if top:
                y=-.061*x + .25*abs(z-.73*x)-.147*abs(z-.32*x) + .024*x*x
            else:
                y=.07*x-.184*abs(z+.4*x)+.178*abs(z+.87*x)+.006
            vs.append((x,y,z))
        fs.append(tuple(lut[j] for j in ids))
    return batches


def _body(hero):
    batches={i:([],[]) for i in (0,3,4,5 if hero else 1)}
    def bead(m,x,y,z,a,b,c,n=12,rings=6):
        vs,fs=batches[m]
        p=len(vs)
        vs.append((x,y,z-c))
        for k in range(1,rings):
            u=pi*(k/rings-.5)
            for i in range(n):
                t=tau*i/n
                vs.append((x+a*cos(t)*cos(u),y+b*sin(t)*cos(u),z+c*sin(u)))
        h=len(vs)
        vs.append((x,y,z+c))
        for i in range(n):
            j=(i+1)%n
            fs.extend([(p,p+1+j,p+1+i),(h,h-n+i,h-n+j)])
            for k in range(rings-2):
                w=p+1+k*n
                fs.append((w+i,w+j,w+n+j,w+n+i))
    bead(3,0,.005,-.051,.073,.061,.29)
    bead(0,0,-.005,.014,.097,.068,.147)
    bead(3,0,-.068,.018,.086,.04,.132)
    bead(5 if hero else 1,0,-.092,.017,.076,.056,.117,8,4)
    bead(4,-.017,-.142,.053,.017,.009,.021,8,4)
    bead(0,0,-.01,.182,.066,.06,.074)
    for j in range(3):
        bead(0,0,.002,-.155-j*.056,.07-j*.009,.058-j*.006,.013)
    bead(4,0,0,-.344,.029,.028,.042,8,4)
    vs,fs=batches[0]
    for s in [-1,1]:
        # Tapered wires with pearl tips.
        for k in range(19):
            t=k/18
            x=s*(.025+.164*t*t)
            z=.213+.365*t-.168*t*t
            y=-.018-.056*t
            nx=.365-.336*t
            nz=-s*.328*t
            r=(.0095-.0032*t)/sqrt(nx*nx+nz*nz)
            p=len(vs)
            for i in range(6):
                a=tau*i/6
                vs.append((x+nx*r*cos(a),y+.008*sin(a),z+nz*r*cos(a)))
                if k:
                    j=(i+1)%6
                    fs.append((p-6+i,p-6+j,p+j,p+i))
        bead(4,x,y,z,.023,.022,.027,8,4)
    return batches


def make(ns,parent,idx):
    """Build one messenger; the caller animates placement on its parent."""
    mesh,obj,rot,mat=map(ns.get,('mesh','obj','rot','mat'))
    cache=ns.setdefault('_wing_cache',{})
    if 'ink' not in cache:
        inks=[('描金','ffda77',.25,.52,2.2),('琥珀','ffab26',.41,.12,1.9),
              ('火漆','f87320',.35,.15,1.35),('夜青','172450',.26,.27,.17),
              ('星芒','fff2b6',.25,.28,4.),('蓝晶','35e7ff',.21,.13,2.6)]
        cache['ink']=[mat('蝶 · '+name,c,r,m,glow=g) for name,c,r,m,g in inks]
    materials=cache['ink']
    def assemble(name,batches,side,host):
        if name in cache:
            for title,data in cache[name]:
                obj(title,data,parent=host)
            return
        cache[name]=[]
        for k,(vs,fs) in batches.items():
            title=name+' · '+materials[k].name[4:]
            thing=mesh(title,[(side*x,y,z) for x,y,z in vs],[f[::side] for f in fs],
                       materials[k],par=host,smooth=False)
            cache[name].append((title,thing.data))

    lead=idx==0
    thorax='星蝶' if lead else '灯蝶'
    assemble(thorax,_body(lead) if thorax not in cache else None,1,parent)
    first,last=(1,3600) if lead else (2150,2610)
    for top in (True,False):
        batch=_paper(top) if not cache.get('蝶右'+('前' if top else '后')) else None
        for s in (-1,1):
            title='蝶'+('右' if s>0 else '左')+('前' if top else '后')
            hinge=obj(title+'铰',parent=parent)
            assemble(title,batch,s,hinge)
            for frame in range(first,last+1):
                t=(frame-first)/60
                phase=tau*t*(2.65+.21*sin(2.3*idx))+.56*sin(5.3*t+idx)+idx*2.37
                phase+=.043*s-(0. if top else .32)
                beat=sin(phase)
                # A quick closing stroke and a longer open-wing glide.
                a=(.35+.83*beat+.16*(2*beat*beat-1))*(.88+.12*sin(3*t+idx))
                a*=1 if top else .87
                rot(hinge,frame,(0.,0.,s*a))

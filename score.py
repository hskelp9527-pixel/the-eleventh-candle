"""第十一根蜡烛 · 星愿版 | 雨夜独奏
60 fps / 48 kHz / stereo PCM24. All instruments, impulse responses, rain and
mechanical details are generated here. 乐谱.NOTES owns the 25 note-on events.
"""
from pathlib import Path
import subprocess, json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from timing import KEYS, FPS, RATE as SR
from 乐谱 import NOTES, CENTRES

ROOT = Path(__file__).resolve().parent
STEP = SR // FPS
N = 60 * SR
rng = np.random.default_rng(11122026)
u = rng.uniform
pi = np.pi
sin, exp = np.sin, np.exp
stage, chamber, close, rain = [np.zeros((N, 2), dtype=np.float32) for _ in range(4)]
def hz(k):
    return 440. * 2.**((k - 69) / 12.)
def time(d, sr=SR):
    return np.arange(round(d*sr), dtype=float)/sr
def curve(t, *knots):
    a,b = zip(*knots)
    return np.interp(t, a, b)
def breath(t, attack, release):
    x = np.minimum(1., t/attack)*np.minimum(1., (t[-1]-t)/release)
    return x*x*(3.-2.*x)
def noise(t, lo, hi, sr=SR):
    n = sosfilt(butter(2,[lo,hi],btype='bandpass',fs=sr,output='sos'),rng.standard_normal(len(t)))
    return n/(n.std()+1e-8)
def add(bus, frame, x, gain=1., pos=.5):
    start = round((frame-1)*STEP)
    assert start >= 0, frame
    n = min(N-start, len(x))
    if n <= 0: return
    if not np.isscalar(pos): pos=pos[:n]
    theta = (.06+.88*pos)*(pi*.5)
    y = gain*x[:n]
    bus[start:start+n,0] += np.cos(theta)*y
    bus[start:start+n,1] += np.sin(theta)*y
def air(frame, d, lo, hi, gain, pos=.5, a=.005, b=.04, k=0., bus=close):
    t=time(d)
    if isinstance(pos,tuple): pos=np.linspace(*pos,len(t))
    add(bus,frame,noise(t,lo,hi)*exp(-t*k)*breath(t,a,b),gain,pos)
def modes(frame, freqs, gain, pos=.5, d=.24, k=15., a=.001, bus=close):
    t=time(d)
    x=sum(np.sin(2*pi*h*t+u(-.5,.5))*exp(-t*k*(1+.27*i))*w
          for i,(h,w) in enumerate(freqs))
    add(bus,frame,x*breath(t,a,min(.11,d*.35)),gain,pos)
def spring(frame, h, end, gain, pos=.5, decay=18., d=.21, bus=close):
    t=time(d)
    q=2*pi*(end*t+(h-end)*(.050-.050*exp(-20*t)))
    x=(sin(q)+.24*sin(q*2.006)*exp(-16*t)+.11*sin(q*3.01)*exp(-27*t))
    add(bus,frame,x*exp(-t*decay)*breath(t,.0015,.04),gain,pos)
def flick(frame, pos, gain):
    air(frame,.043,1300,9800,gain,pos,.00036,.015,91)
    air(frame+.18,.081,360,1450,gain*.57,pos,.0009,.027,42)

# Piano unisons beat independently, with stretched upper partials, felt and damper.
def piano(f, note, g=.12, d=2.8, p=None):
    sr=24000
    t=time(d,sr)
    if p is None: p=np.clip(.49+(note-62)*.007+u(-.05,.05),.28,.72)
    base=hz(note)*u(.9997,1.0003)
    stiffness=.000095+.00015*2.**((note-68)/9)
    v=np.clip((g-.03)/.1,0,1)
    weights=[1,.48,.26,.115,.13,.061,.036,.042,.026,.018,.012,.006]
    x=np.zeros_like(t)
    for i,w in enumerate(weights,1):
        harmonic=base*i*np.sqrt(1+stiffness*(i*i-1))
        if harmonic>9000: break
        phase=2*pi*harmonic*t
        # The two sides of a triplet are detuned by a fraction of a cent.
        delta=phase*.00075
        rate=(.69+.25*i+.36*(base/400)**.8)
        amp=(.62*exp(-t*rate*1.77)+.38*exp(-t*rate*.54))
        amp*=w*(.84+.14*v)**(i-1)
        x+=amp*(.56*sin(phase)+.27*sin(phase+delta)+.17*sin(phase-1.34*delta+.16))
    x+=.049*noise(t,90,720,sr)*exp(-39*t)+(.016+.024*v)*noise(t,550,4800,sr)*exp(-96*t)
    x*=breath(t,.0036,min(.28,d*.28))
    add(stage, f, resample_poly(x,2,1),g,p)
    air(f+.08,.037,520,2900,g*.032,p,.001,.023,74,stage)
    if d<1.5: air(f+FPS*(d-.13),.082,190,980,g*.026,p,.002,.06,38,stage)

def bell(f,n,g=.055,p=.56,d=2.0):
    # A steel tine and a wood resonator, with a tiny contact tick.
    h=hz(n)
    modes(f,[(h,.95),(h*2.001,.19),(h*2.763,.12),(h*5.407,.051),(h*8.93,.012)],
          g,p,d,1.9+.72*h/1200,.004,stage)
    modes(f,[(h*.998,.31),(h*1.994,.11)],g,1-p,d,2.5,.004,stage)
    modes(f,[(404,.122),(992,.054),(2348,.05)],g,p,.09,52,.001,stage)
    air(f,.028,1850,6900,.065*g,p,.0006,.012,85,stage)

def pizz(f,n,g=.10,p=.38,d=.56):
    t=time(d)
    h=hz(n)
    q=2*pi*h*(t+.00044*(1-exp(-65*t)))
    x=np.zeros_like(t)
    pluck=u(.14,.24)
    for i in range(1,12):
        w=np.sin(i*pi*pluck)/(i**1.26)
        x+=w*sin(q*i*(1+.000011*i*i)+i*.41)*exp(-(4.6+i*1.18)*t)
    x+=.052*noise(t,250,1880)*exp(-48*t)
    add(stage,f,x*breath(t,.0025,.093),g,p)
    modes(f,[(205,1),(422,.53),(539,.4)],.112*g,p,.145,32,.0018,stage)

# Soft chamber strings. Independent performers play through separate body
# resonances. Pitch drift, staggered bow changes and bow friction stay local.
def strings(f,n,d,g=.04,p=.5,attack=.32,release=.43,sw=0.):
    sr=16000
    t=time(d,sr)
    for side in [-1,1]:
        h=hz(n)*(1.+side*u(.0008,.0029))
        rate=u(4.65,5.92)
        vib=np.minimum(1.,t/.45)*u(.0015,.0039)*sin(2*pi*rate*t+.36*sin(7*t)+u(0,6))
        drift=.0014*sin(5.1*t+u(0,6))+.001*sin(2.6*t+u(0,6))-.007*exp(-22*t)
        phase=2*pi*h*np.cumsum(1.+vib+drift)/sr + u(0,6)
        phase+=.0018*noise(t,140,2100,sr)
        x=np.zeros_like(t)
        for i in range(1, min(33,int(5800/h)+1)):
            hz_i=i*h
            # A small spruce body. Lower players carry the warm middle.
            w=(.62+.53*exp(-((hz_i-450.)/195.)**2)+.53*exp(-((hz_i-1050)/360)**2)
               +.32*exp(-((hz_i-2500)/480)**2))
            w*=u(.78,1.16)*exp(-hz_i/3300.)/i**1.32
            x+=w*sin(i*phase+u(0,2*pi))
        x+=noise(t,1460,5200,sr)*.016+noise(t,300,1550,sr)*.019
        x*=breath(t,attack,release)*(1.+sw*(t/d-.5))*(.94+.06*sin(t*5.8+u(0,6)))
        add(chamber,f+u(0,.9),resample_poly(x,3,1),g*.80,np.clip(p+side*.18,.02,.98))

def harmony(f,notes,d,g,attack=.34,release=.48,sw=0.):
    for i,note in enumerate(notes):
        strings(f,note,d,g*[1.34,.85,.76,.68,.5][i],(.48,.24,.72,.43,.59)[i],attack,release,sw)

def swell(f,d,g,lo=85,hi=1100,pos=(.25,.75)):
    air(f,d,lo,hi,g,pos,.65*d,.35*d,bus=chamber)
    air(f,d,850,3600,.32*g,pos,.74*d,.26*d,bus=chamber)

def impact(f,g,h=57,d=1.22):
    t=time(d)
    phase=2*pi*(h*t+1.3*(1.-exp(-30*t)))
    x=sin(phase)*exp(-4.3*t)+.27*sin(phase*2.012)*exp(-7*t)
    x+=noise(t,44,157)*.29*exp(-6.4*t)
    add(close,f,x*breath(t,.004,.22),g,.5)

def keycap(f,p,g=1):
    # Click jacket, plate, bottom-out and the lighter spring return.
    flick(f-1.27,p,.021*g)
    h=u(.92,1.08)
    modes(f,[(136*h,1),(297*h,.68),(674*h,.49),(1310*h,.19),(2660*h,.09)],.105*g,p,.19,26)
    air(f,.13,330,1850,.049*g,p,.0007,.08,36)
    flick(f,p,.055*g)
    modes(f+.22,[(330*h,1),(436*h,.64),(912*h,.39)],.033*g,p,.113,37)
    modes(f+9.2,[(582*h,.75),(1168*h,.42),(2432*h,.18)],.052*g,p,.091,49)
    flick(f+9.3,p,.029*g)
def rubber(f,p,g=1):
    modes(f,[(158,1),(368,.56),(736,.13)],g*.04,p,.148,35,.0022)
    air(f,.08,160,1110,.018*g,p,.003,.033,30)
    air(f+.2,.043,1290,4700,.009*g,p,.002,.022,38)
def cloth(f,p,g,d=.35):
    air(f,d,220,1300,.018*g,p,.35*d,.53*d)
    air(f,d,900,5100,.009*g,p,.42*d,.58*d)
    for _ in range(7):
        air(f+u(.15,.73)*d*FPS,.052,u(1100,1700),u(3200,5300),u(.001,.005)*g,p,.007,.031,22)

# Rain behind a closed window, with three distinct depths and a muted fan.
def room():
    t=time(60.)
    for p in [0,1]:
        layer=noise(t,110,440)*.0054 + noise(t,380,3900)*.0069 + noise(t,3950,11400)*.0022
        layer*=.83+.075*sin(.55*t+1.2*p)+.048*sin(1.14*t+p)+.09*sin(.14*t)
        add(rain,1,layer,1,p)
    add(rain,1,.0032*sin(2*pi*89*t+.65*sin(t))+.0014*sin(2*pi*178*t),1,.51)
    for _ in range(1470):
        f=u(1,3600)
        p=u(.02,.98)
        h=u(920,4950)
        g=.0013+.0065*rng.random()**5
        modes(f,[(h,.75),(h*1.746,.31)],g,p,.042,u(72,160),.00034,rain)
        if g>.005:
            air(f,.031,1260,8300,g*.55,p,.00026,.017,111,rain)
    for f,p,h in [(23,.78,740),(113,.11,980),(201,.72,610),(283,.92,980),(376,.32,1250),
                  (765,.19,1105),(2676,.13,978),(2733,.89,798),(2792,.24,1032),(3041,.74,902),(3513,.09,1140)]:
        spring(f,h,h*1.45,.017,p,49,.136,rain)
        air(f,.092,480,4700,.01,p,.0007,.06,34,rain)
    # Dip into a sealed, much larger-sounding landscape under the zero key.
    rain[:] *= curve(t,(0,1.13),(4,1.),(7,.81),(11.4,.6),(14,.42),(25,.35),(26,.05),
                     (35.9,.08),(36.4,.33),(43,.28),(44,.9),(46.8,.67),(49.2,.25),
                     (50.58,.12),(51.5,.39),(54,.68),(56.5,.24),(58.35,.2),(59,.66),(60,.79))[:,None]
    air(1,4.4,37,126,.015,(.68,.33),.67,2.91,bus=rain)
    air(2649,3.6,43,111,.008,.42,.61,2.,bus=rain)
room()
print('Room tone',flush=True)

# I. A question on glass. E to D remains unanswered until the light returns.
piano(12,45,.078,3.68); piano(30,64,.069,2.82); piano(69,74,.063,2.7)
strings(17,52,3.76,.024,.63,.89,.86)
cloth(45,.35,.81,.56)
rubber(76,.35,.79)
for f,g in [(145,1.),(181,.79)]:
    modes(f,[(345,1),(626,.57),(1105,.55),(1986,.22)],.092*g,.4,.25,20)
    modes(f,[(1205,1),(1947,.41),(3020,.23)],.06*g,.4,.58,9,.0014,stage)
    flick(f,.41,.053*g)
    rubber(f+1.4,.39,.39*g)
swell(195,.45,.009,216,1400)
harmony(208,[41,48,57,64],3.8,.031,.67,.79)
for f,n,g in [(217,41,.095),(232,60,.078),(249,67,.085),(273,76,.106),
              (309,74,.08),(354,69,.061),(388,67,.045)]:
    piano(f,n,g,2.86)
bell(274,88,.031,.71);bell(310,86,.024,.66)
cloth(374,.63,.71,.53);rubber(412,.63,1.)
# A soft mechanical waltz breaks loose.
for f,n in [(422,43),(446,59),(458,62),(480,55),(523,45),(547,60),(559,64),(578,57)]:
    pizz(f,n,.117 if n<50 else .077,.3 if n<55 else .62)
for f,p in [(432,.39),(454,.48),(475,.49),(510,.55),(534,.38),(560,.63),(588,.44)]:
    cloth(f,p,1.,.29)
    rubber(f+6,p,.68)
for f in [449,538]:
    t=time(.69)
    phase=2*pi*np.cumsum(154+104*t+.95*sin(t*78)+5*sin(t*44))/SR
    add(close,f,(sin(phase)+.21*sin(3*phase))*noise(t,10,101)*breath(t,.25,.22),.014,.47)
spring(602,272,592,.10,.45,20)
air(597,.31,260,2600,.031,.42,.07,.16,2)
pizz(604,64,.096,.52)
cloth(617,.55,.89,.37)
rubber(646,.56,.84);spring(646,500,288,.074,.55,24)
swell(644,.69,.026,86,1240,(.46,.54))
keycap(685,.34,1.05);keycap(685.4,.59,.76);impact(685,.13,68)
pizz(685,36,.143,.49);pizz(687,55,.091,.38)
rubber(700,.55,.7)
cloth(704,.61,.75,.46)
pizz(736,67,.082,.49);pizz(752,71,.069,.59);bell(779,79,.046,.64)
rubber(774,.42,.69); cloth(792,.44,.73,.26)

# II. 25 contacts, four phrases in C. There is one note-on per landing.
# The felt string, steel tine, key mechanism and light all start together.
# Keep the unbroken, bowed accompaniment behind the instrument. No other
# percussive track, train, birds, drops or extra melody share this section.
expected=(67,67,69,67,72,71, 67,67,69,67,74,72,
          67,67,79,76,72,71,69, 77,77,76,72,74,72)
assert tuple(note for _,note,_ in NOTES)==expected
assert all(a[0]<b[0] for a,b in zip(NOTES,NOTES[1:]))
# The previous mix consumed this part of the PCG64 stream in reels II/III.
# Isolate them so edits here cannot change rain, wing noise or the hall IR.
continuation=rng
continuation.bit_generator.advance(15_948_213)
rng=np.random.default_rng(25112026)
u=rng.uniform
dynamics=(.9,.84,1.,.88,1.01,.95, .89,.83,1.,.92,1.07,.98,
          .92,.89,1.12,1.,.93,.9,.94, .92,.88,1.05,.92,.94,1.08)
for i,(f,n,j) in enumerate(NOTES):
    hold=(NOTES[i+1][0]-f)/FPS if i+1<len(NOTES) else 1.85
    strength=dynamics[i]
    # Key clicks are spatialized more widely than the centred tune.
    x,y=CENTRES[j]
    pos=.5+.215*x/85.5
    p=.5+.098*x/85.5
    modes(f,[(155,1.),(345,.72),(694,.31),(1235,.19),(2724,.083)],
          .061*strength,pos,.14,31,.0007)
    air(f,.082,385,2080,.023*strength,pos,.00068,.05,41)
    flick(f,pos,.043*strength)
    # Gently damp each hammer before the next attack; sustain phrase ends.
    d=hold+min(.16,hold*.19)
    piano(f,n,.167*strength,d,p)
    bell(f,n+12,.046*strength,1-p,d+.06)
    # Tiny bright overtones from each spark, part of the same strike.
    h=hz(n)
    modes(f,[(h*4.008,1),(h*5.98,.49),(h*8.013,.23)],.013*strength,
          pos,.27,11,.002,stage)
# C, G7, C/E, F and the cadence. Every chord begins on a contact, and the
# two-part pickups share one soft bed. No bass hammer between footsteps.
chords=[(0,[36,55,64]),(4,[43,53,62]),(6,[43,53,59]),
        (10,[36,55,64]),(12,[40,55,60]),(16,[41,53,60]),
        (19,[41,57,60]),(21,[43,55,60]),(23,[43,53,59]),(24,[36,55,64])]
for k,(i,notes) in enumerate(chords):
    f=NOTES[i][0]
    end=NOTES[chords[k+1][0]][0] if k+1<len(chords) else 1720
    duration=(end-f)/FPS
    harmony(f,notes,duration+.24,.024 if i<12 else .028,min(.32,duration*.4),.35,.15)
print('Birthday melody',NOTES,flush=True)

# III. Go under the zero key after the tonic has rung out. A tiny passing
# train opens into the low-register glass sound and the two rows of flowers.
for f in range(1722,1813,8):
    p=.08+.84*(f-1722)/91
    for shift,vol in [(0,1),(2.33,.52)]:
        modes(f+shift,[(216,1),(412,.76),(834,.56),(1671,.26)],.025*vol,p,.09,48)
        flick(f+shift,p,.012*vol)
air(1721,1.63,109,1030,.012,(.12,.85),.17,.29)
air(1721,1.63,1410,4100,.005,(.11,.85),.21,.26)
for f,n,g in [(1742,67,.043),(1795,76,.077),(1855,74,.064),(1910,69,.068),
              (2033,72,.061),(2080,76,.068),(2121,79,.074),(2151,74,.073),(2197,72,.092)]:
    piano(f,n,g,2.23,.54)
    bell(f+.66,n+12,g*.247,.65,1.53)
for f,notes,d,g in [(1722,[40,55,60],2.18,.041),
                    (1816,[45,52,60,64],1.96,.044),(1907,[41,48,57,64],1.78,.042),
                    (2008,[41,53,60],1.07,.033),(2044,[40,55,60],1.94,.039),
                    (2138,[43,50,59],1.28,.036)]:
    harmony(f,notes,d,g,.43,.45,.32)
    piano(f+12,notes[0],.065,d+.26,.41)
air(1721,6.04,74,660,.009,(.56,.43),.62,1.06,bus=chamber)
swell(1721,1.9,.013,54,370)
impact(1813,.075,52,1.94)
cloth(1928,.66,.62,.84)
swell(1941,.71,.013,47,750,(.81,.37))
impact(1981,.151,48,1.46)
modes(1981,[(106,1),(183,.53),(335,.35),(800,.21)],.076,.52,.9,5.1,.005,chamber)
air(1981,.47,240,3040,.023,.56,.004,.29,8)
for j in range(4):
    modes(1981+7.6*j,[(156,1),(425,.41),(853,.29)],.039*.56**j,.44+.24*(-1)**j,.68,6.4,.004,chamber)
for j in range(11):
    bell(2037+j*5.75,[76,79,84,88,91][j%5],.014,.3 if j%2 else .68,.79)
swell(2084,1.4,.019,111,2350,(.17,.75))

rng=continuation
u=rng.uniform

# IV. Ten arcs, ten wicks. The high note of each arc lands as a ticking
# count. The next beat arrives with no music at the empty eleventh socket.
for j,(_,world,f,n,take,lit,out) in enumerate(KEYS):
    p=.13+.73*j/9
    dest=.36 if j%2==0 else .64
    tone=[72,76,79,83,84,88,86,84,81,79][j]
    bell(take,tone,.038,p,1.45)
    air(take,.54,770,4500,.008,(p,.66),.11,.4,bus=stage)
    spring(take,510+42*j,907+38*j,.021,p,21,.17)
    piano(take+9,tone-12,.053,.84,p)
    airy=(lit-take)/FPS
    air(take,airy,1850,6800,.0019,(p,dest),airy*.39,airy*.49,bus=chamber)
    air(lit-17,.35,160,2150,.013,(.7,dest),.237,.088)
    flick(lit,dest,.026)
    spring(lit,184+2*j,285+2*j,.048,dest,27,.16)
    air(lit,.204,610,5230,.018,dest,.008,.12,12)
    bell(lit,[79,84,88,91,89,86,84,81,79,83][j],.041,dest,1.08)
    air(out,.153,2040,9900,.017,dest,.004,.12,8)
    air(out,.122,360,1660,.019,dest,.006,.078,6)
    spring(out,490-j*13,320-j*11,.021,dest,39,.091)
for f,notes,d in [(2184,[36,55,60,64],1.77),(2262,[40,55,60,64],1.3),
                  (2320,[45,52,60,64],1.25),(2372,[36,55,60,64],1.3),
                  (2427,[41,53,57,64],1.34),(2481,[38,53,57,60],1.34),
                  (2535,[43,50,59,62],1.29)]:
    harmony(f,notes,d,.039,.27,.32,.35)
    pizz(f+2,notes[0],.14,.42)
    pizz(f+28,notes[1],.094,.61)
for j,n in enumerate([67,72,76,79,81,76,72,67,69,74,77,81,79,74,71,67,62]):
    piano(2364+j*13.5,n,.075 if j%2==0 else .048,.89,.4+.2*sin(j*.62))
for j in range(5):
    f=2236+16*j
    rubber(f,.65,1.6)
    spring(f,138+j*11,214+j*16,.071,.64,21,.19)
    air(f,.11,149,1540,.024,.61,.003,.08,16)
modes(2236,[(1198,1),(2089,.62),(3125,.31)],.037,.64,.79,7)
air(2298,.57,420,3760,.013,.62,.11,.19)
for j in range(6):
    f=2318+6*j
    spring(f,244+27*j,470+36*j,.049,.55+.16*sin(j*1.05),31,.115)
    flick(f,.61,.015)
for j in range(42):
    flick(2347+u(0,30),u(.46,.8),u(.002,.005))
rubber(2412,.58,1.2)
for j in range(10):
    f=2455+16*j
    rubber(f,.47+.12*(-1)**j,.71)
    modes(f,[(435,1),(803,.41),(1740,.21)],.022,.49,.099,39)
# Unresolved wood tap. The rain returns into the vacated space.
rubber(2615,.5,.85)
modes(2615,[(354,1),(609,.45),(1358,.16)],.051,.49,.24,20)
cloth(2621,.48,.81,.33)
piano(2653,59,.048,2.37)
cloth(2688,.44,.78,.28)
harmony(2701,[45,52,60],2.09,.018,.48,.8)
piano(2712,52,.052,2.73);piano(2753,64,.061,2.2)
swell(2757,.71,.009,340,1900)
# Reflection. Two notes from the card, answered this time by the cursor.
modes(2797,[(1175,1),(1980,.48),(3274,.21),(5140,.094)],.043,.58,1.18,4.4,.007,stage)
bell(2797,86,.043,.47,2.19)
piano(2810,71,.059,2.42);piano(2838,74,.065,2.41)
cloth(2850,.57,.53,.38)
harmony(2844,[43,50,59,64],2.09,.024,.61,.56,.54)
air(2869,1.14,660,3900,.009,.52,.61,.23)
for j in range(11):
    f=2869+66*(j/11.)**.74
    flick(f,u(.43,.57),.004+.00058*j)
swell(2871,1.1,.014,190,1770)
spring(2935,643,1293,.084,.53,22,.2)
bell(2935,88,.051,.57,2.22)
piano(2935,67,.071,1.74);piano(2953,72,.056,1.54)
piano(2987,74,.053,.67)
cloth(2974,.52,.39,.46)
impact(3013,.066,67,.68);rubber(3013,.52,.92)
modes(3013,[(671,1),(1175,.58),(2594,.27)],.039,.51,.43,10)
# V. One suspended beat, then the eleventh candle resolves the dominant.
swell(3034,.46,.013,170,2450,(.44,.56))
impact(3061,.143,65,2.)
air(3061,.37,148,1700,.039,.48,.014,.24,4)
air(3061,.69,2700,9900,.011,.52,.027,.52,3)
for j,n in enumerate([72,76,79,84,88,91,96]):
    bell(3061+j*2.44,n,.044-j*.003,.19+j*.1,2.63)
for j,n in enumerate([36,48,55,60,64,76]):
    piano(3061+j*.63,n,.103 if j in [0,5] else .052,3.24,.33+.061*j)
harmony(3053,[36,55,60,64,72],2.32,.051,.36,.68,.22)
harmony(3162,[41,53,57,64],1.94,.037,.44,.64)
harmony(3242,[43,50,60,62],2.08,.027,.54,.63)
for f,n,g in [(3098,67,.073),(3121,72,.091),(3148,76,.078),(3178,74,.074),(3203,69,.061),
              (3240,67,.064),(3269,60,.044),(3304,62,.046)]:
    piano(f,n,g,2.27)
# The small, unsuccessful breath. Mechanical jump to the mic, then our breath.
cloth(3184,.43,.64,.33)
air(3203,.41,434,2210,.017,.49,.092,.23)
air(3208,.33,1720,4340,.008,.43,.08,.24)
rubber(3227,.43,.62);spring(3228,640,407,.049,.43,24,.163)
swell(3265,1.02,.012,217,1860,(.68,.33))
keycap(3325,.4,.54);cloth(3338,.63,.89,.42)
flick(3373,.59,.036);spring(3373,407,782,.066,.61,28,.12)
bell(3373,79,.047,.58,.64);bell(3381,84,.032,.69,.69)
air(3385,.62,280,1250,.012,.52,.41,.19)
air(3386,.58,1460,4320,.006,.53,.44,.14)
for p in [.11,.89]:
    t=time(1.59)
    x=.019*noise(t,135,530)+.016*noise(t,543,1700)+.005*noise(t,2100,4800)
    env=curve(t,(0,0),(.067,.57),(.19,.79),(.43,1),(.69,.91),(.85,.95),(1.09,.71),(1.28,.38),(1.59,0))
    add(close,3427,x*env*(1+.08*sin(t*17+p)),1,p)
air(3427,1.11,67,250,.018,.46,.16,.6)
spring(3496,424,211,.07,.49,19,.18)
air(3496,.29,1250,7100,.021,.46,.005,.21,8)
swell(3497,.74,.013,430,2450,(.61,.42))
bell(3541,84,.074,.42,1.08)
piano(3541,60,.09,1.24);piano(3541,72,.069,1.32)
bell(3551,91,.027,.64,.8)
cloth(3552,.67,.39,.26)
# Paper messenger. Use the same asymmetric wing fundamental as 金蝶.py.
# The leading edge displaces the air at mid-stroke. Retreating strokes are
# softer; a close pass adds two short creases in the folded paper.
for j in range(11):
    ranges = [(1,838),(3496,3597)] if not j else [(KEYS[j-1][4]+5, KEYS[j-1][5]-15)]
    for a,b in ranges:
        frames=np.arange(a,b+1)
        t=(frames-(1 if not j else 2150))/60.
        phase=2*pi*t*(2.65+.21*sin(2.3*j))+.56*sin(5.3*t+j)+j*2.37
        beat=sin(phase)
        for i in np.flatnonzero((beat[1:]>0)&(beat[:-1]<=0))+1:
            f=int(frames[i])
            if not j:
                g=curve(f,(1,1.34),(58,.64),(138,.34),(191,.79),(224,.63),
                        (308,.62),(331,1.23),(384,.86),(424,.41),(684,.26),
                        (782,.57),(812,1.03),(839,.42),(3496,.63),(3535,.76),(3600,.39))
                p=curve(f,(1,.51),(75,.31),(165,.24),(218,.16),(321,.5),(421,.77),
                          (756,.7),(812,.27),(3496,.55),(3527,.48),(3600,.63))
            else:
                g=.18+.16*sin(pi*(f-a)/(b-a))
                p=curve(f,(a,.12+.066*(j-1)),(b,.36 if j%2 else .64))
            if 805<=f<1721: g=0.
            air(f,.084,570,2090,.012*g,p,.014,.059)
            air(f+.45,.063,2230,8050,.007*g,p,.008,.048)
            flick(f+.67,p,.008*g)
            flick(f+1.41,p,.004*g)
            air(f+8.2,.081,1060,5360,.004*g,p,.031,.043)
bell(4,88,.023,.52,1.62)
bell(40,86,.022,.39,1.51)
bell(326,88,.028,.53,1.12)
bell(3500,88,.027,.57,1.54)
bell(3523,86,.025,.46,1.19)
print('Wicks and last breath',flush=True)

# Three short early reflections, then a stereo diffuse chamber. The front
# bus has almost no tail; the tiny worlds live deeper in the room.
def reverb(source,duration,level,high,early):
    t=time(duration)
    field=np.zeros_like(source)
    for i in range(2):
        ir=(noise(t,170,high)*exp(-7.4*t/duration)+.63*noise(t,116,1680)*exp(-5.7*t/duration))
        ir*=breath(t,.056,.25)*(t>.018)
        ir=ir/np.linalg.norm(ir)
        for offset,weight in [(.012,.35),(.021,.28),(.038,.22)]:
            ir[round((offset+u(-.003,.003))*SR)] += early*weight
        send=.64*source[:,i]+.36*source[:,1-i]
        field[:,i]=fftconvolve(send,ir.astype(np.float32))[:N]*level
    return field
mix=stage+chamber+close+rain
mix+=reverb(stage+.63*chamber,2.22,.295,6800,1.)
mix+=reverb(chamber,3.11,.294,4800,.6)
mix+=reverb(close,.69,.157,8100,1.8)
mix=sosfilt(butter(2,28,btype='highpass',fs=SR,output='sos'),mix,axis=0)
mix*=breath(time(60),.113,.23)[:,None]
def measure(x):
    result=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-',
                           '-af','loudnorm=I=-15:TP=-2:LRA=12:print_format=json','-f','null','-'],
                          input=x.astype('<f4').tobytes(),capture_output=True,check=True)
    s=result.stderr.decode('utf8','replace')
    return json.loads(s[s.rfind('{'):s.rfind('}')+1])

def limit(x):
    # A stereo-linked 6 ms look-ahead. Filtering the gain instead of the
    # samples leaves the mechanical transients and musical overtone ratios intact.
    peaks=maximum_filter1d(np.max(np.abs(x),axis=1),size=1451)
    gain=np.minimum(1.,.704/np.maximum(1e-6,peaks))
    return x*uniform_filter1d(uniform_filter1d(gain,385),283)[:,None]
# Keep the original master trim and linked limiter on the unchanged reels.
mix=limit(mix*10**(8.60/20))
mix=limit(mix*10**(.09/20))
for _ in range(2):
    report=measure(mix)
    print(report,flush=True)
    delta=-15.3-float(report['input_i'])
    if abs(delta)<.65 and float(report['input_tp'])<=-1.8: break
    mix=limit(mix*10**(delta/20))
assert mix.shape==(2880000,2) and np.isfinite(mix).all() and abs(mix).max() < .9
sf.write(str(ROOT/'混音.wav'),mix,SR,subtype='PCM_24')
check,sr=sf.read(str(ROOT/'混音.wav'))
report=measure(check)
assert sr==SR and check.shape==mix.shape and float(report['input_tp'])<=-1.6
print('PCM24',check.shape,sr,report,flush=True)
print('RMS dB per second:',np.round(10*np.log10(np.mean(check.reshape(60,-1)**2,axis=1)),1))


# Verify the rendered PCM, not just the MIDI data. The impact's local HF
# maximum must fall in its contact frame, and a short-window spectrum
# must recover the expected fundamental for every note, including repeats.
def check_song(x):
    hf=sosfilt(butter(3,2200,btype='highpass',fs=SR,output='sos'),x,axis=0)
    hf=np.sum(hf.reshape(3600,-1)**2,axis=1)
    played=[]; offsets=[]; cents=[]
    for f,n,j in NOTES:
        start=(f-1)*STEP
        a=x[start+3*STEP:start+14*STEP].mean(axis=1)
        fft=np.abs(np.fft.rfft(a*np.hanning(len(a)),65536))
        bins=np.fft.rfftfreq(65536,1/SR)
        fundamental=bins[np.argmax(fft*((bins>340)&(bins<850)))]
        pitch=69+12*np.log2(fundamental/440.)
        played.append(round(float(pitch)))
        cents.append(abs(pitch-n)*100)
        offsets.append(int(hf[f-3:f+2].argmax())-2)
    print('PCM sequence:',played,'frame offsets:',offsets,flush=True)
    assert tuple(played)==expected and offsets==[0]*25
    print('Birthday take passed: 25/25 pitches, 25/25 onsets on contact, max tuning error %.1f cents.'%max(cents))
check_song(check)

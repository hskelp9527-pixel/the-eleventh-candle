"""The Eleventh Candle | Blender animation timing template, 60.00 s.

Blender: open this file in the Scripting workspace, then Run Script.
Creates a new, empty Cycles timing scene. The current scene is preserved.
Use Link > Collection to bring EC_SIGNAL_RIG into a production shot.
The shot must use the same 1..3600 time base. No existing animation is edited.

For a tactile keyboard: bind local Z to a Single Property variable named k,
target EC_1_Forest, RNA path ["press"], driver: base_z - 0.003*k
(replace base_z with the rest position in metres).
For the candle: bind the flame material's emission strength to
base_strength * lit, with lit reading ["flame"] on the corresponding key.
For a Bézier delivery arc: t = ["flight"], position = (1-t)^2*A + 2*(1-t)*t*B + t^2*C.
Use the same t for the droplet, contact light and reflection source.
Use one object for the face cursor and the central candle. The EC_CORE cursor
weights sum to one. Animate the hand anchor near the visor before handing over.
Never link the chest mark to the cursor. EC_CORE["chest_mark"] stays at 1.

Optional outside Blender: python The-Eleventh-Candle-Timing.py --export NEW_FOLDER
writes cues.csv, channels.json and a 48 kHz stereo timing sketch to a NEW
directory. The sketch is a synchronization reference, not a final soundtrack.
With no arguments, ordinary Python validates the timing only.
"""

import array
import csv
import json
import math
from pathlib import Path
import sys
import wave

FPS, START, END, RATE = 60, 1, 3600, 48000
SPF = RATE // FPS
# Key, world, tactile bottom frame, MIDI pitch, lift, candle lit, flame out.
KEYS = [
    ["1","Forest",841,67,2161,2364,3437],
    ["2","Whale",961,67,2184,2391,3443],
    ["3","City",1081,69,2207,2418,3449],
    ["4","Mountain",1216,67,2230,2445,3455],
    ["5","Dunes",1261,72,2253,2472,3461],
    ["6","Reef",1306,71,2276,2499,3467],
    ["7","Windmill",1351,67,2299,2526,3473],
    ["8","Aurora",1396,67,2322,2553,3479],
    ["9","Station",1441,69,2345,2580,3485],
    ["0","Meadow",1486,67,2368,2607,3491],
]
from 乐谱 import FIRST, NOTES, MIDIS, MOTION, LETTERS, CENTRES
for i,row in enumerate(KEYS):
    row[2]=FIRST[i]
    row[3]=MIDIS[i]
MARKS = [
    (1,"01_Card"), (61,"First_hand"), (421,"02_Stuck"), (646,"Last_foot"),
    (685,"Letter_keys"), (815,"03_Birthday_waltz"), (1720,"04_Inside_zero"),
    (1801,"Giant_shadow"), (1981,"Touch_glass"), (2095,"Meadow_11"),
    (2161,"05_Gifts"), (2455,"First_count"), (2624,"Missing_one"),
    (2701,"06_The_spoon"), (2869,"Lift_cursor"), (2935,"Free_cursor"),
    (2989,"Insert"), (3061,"Blue_flame_11"), (3121,"07_Greeting"),
    (3223,"Try_blowing"), (3325,"Look_at_us"), (3373,"Voice_button"),
    (3421,"08_Invitation"), (3427,"Breath"), (3496,"Blue_out"),
    (3541,"Cursor_home"), (3553,"Wave"), (3600,"Hold")
]
CORE = "EC_CORE"
def ident(row):
    return "EC_" + row[0] + "_" + row[1]

def build():
    cues = [(f, label, "", "") for f, label in MARKS]
    rig = {}
    for index,row in enumerate(KEYS):
        key, world, bottom, pitch, lift, light, out = row
        obj = ident(row)
        rig[obj] = {
            "press": [(f,-z/3.) for f,z in MOTION[index]],
            "world": [(1,0), (bottom,0), (bottom+10,1)],
            "token": [(1,0), (bottom,0), (bottom+9,1), (light-1,1), (light,0)],
            "flight": [(1,0), (lift,0), (light,1)],
            "flame": [(1,0), (light-1,0), (light,1), (out-4,1), (out,0)],
            "smoke": [(1,0), (out-1,0), (out+4,1), (3600,.12)],
        }
        cues.extend([(bottom, "Key_"+key+"_"+world, obj, pitch), (lift, "Gift_"+key, obj, ""),
                     (light,"Gold_on_"+key,obj,""), (out,"Gold_out_"+key,obj,"")])
    for i,(t,p,j) in enumerate(NOTES):cues.append((t, "Note_%02d_%s"%(i+1,LETTERS[j]),ident(KEYS[j]),p))
    # Knots (frame, visor weight, hand weight, cake weight).
    # The hand anchor carries the returning glow home, not an extra copy.
    anchors = [(1,1,0,0), (2869,1,0,0), (2935,0,1,0), (2989,0,1,0),
               (3013,0,0,1), (3496,0,0,1), (3502,0,1,0), (3541,1,0,0), (3600,1,0,0)]
    rig[CORE] = {name:[(a[0],a[i+1]) for a in anchors]
                 for i,name in enumerate(("cursor_face","cursor_hand","cursor_cake"))}
    rig[CORE].update({
        "cursor_angle_deg": [(1,0),(2935,0),(2989,90),(3496,90),(3541,0)],
        "chest_mark": [(1,1),(3600,1)],
        "blue_flame": [(1,0),(3060,0),(3061,1),(3492,1),(3496,0)],
        "amber_greeting": [(1,0),(3120,0),(3145,1)],
        "voice_button": [(1,0),(3369,0),(3373,1),(3380,0)],
        "breath": [(1,0),(3426,0),(3434,.55),(3453,1),(3481,.75),(3505,0)],
        "blue_smoke": [(1,0),(3495,0),(3501,1),(3599,.12),(3600,.1)],
    })
    return rig, sorted(cues)

def at(knots,frame):
    if frame <= knots[0][0]:
        return knots[0][1]
    for (a,x),(b,y) in zip(knots,knots[1:]):
        if frame <= b:
            k = (frame-a)/(b-a)
            return x+(y-x)*k
    return knots[-1][1]

def validate(rig,cues):
    assert END*SPF == 2880000 and len(rig)==11
    assert [r[0] for r in KEYS] == list("1234567890")
    assert all(1 <= f <= END for f,*_ in cues)
    for tracks in rig.values():
        for k in tracks.values():
            assert all(a[0]<b[0] for a,b in zip(k,k[1:]))
            assert k[0][0] == 1 and k[-1][0] <= END
    for f in range(1,END+1):
        s=sum(at(rig[CORE][c],f) for c in ("cursor_face","cursor_hand","cursor_cake"))
        assert abs(s-1)<1e-7
    for f,n in ((1,0),(2641,10),(3060,10),(3061,11),(3421,11),(3491,1),(3496,0),(3600,0)):
        count=sum(at(rig[ident(r)]["flame"],f)>.5 for r in KEYS)
        count+=int(at(rig[CORE]["blue_flame"],f)>.5)
        assert count==n,(f,n,count)
    print("Timeline validated: 3600 frames, 10 keys, 11 flames, 60.00 s.")

def export(rig,cues,directory):
    folder=Path(directory)
    folder.mkdir(parents=True,exist_ok=False)
    (folder/"channels.json").write_text(json.dumps(rig,indent=2),encoding="utf-8")
    rows=[("frame","time_s","sample_from_zero","event","control","midi")]
    rows.extend((f,"%.6f"%((f-1)/FPS),(f-1)*SPF,label,obj,pitch) for f,label,obj,pitch in cues)
    with (folder/"cues.csv").open("w",newline="",encoding="utf-8-sig") as output:
        csv.writer(output).writerows(rows)
    audio=array.array("f",[0.0])*(2*END*SPF)
    def hit(frame,midi,gain,pan=.5,dur=.84):
        start=(frame-1)*SPF
        omega=math.tau*440*2**((midi-69)/12)/RATE
        for i in range(min(round(dur*RATE),END*SPF-start)):
            t=i/RATE
            a=gain*min(1.0,t/.002,(dur-t)/.045)*math.exp(-4*t/dur)
            v=a*(math.sin(omega*i)+.23*math.sin(2.006*omega*i)+.07*math.sin(4.01*omega*i))
            j=2*(start+i)
            audio[j]+=v*(1-pan)**.5
            audio[j+1]+=v*pan**.5
    for frame,pitch,j in NOTES:
        pan=.5+CENTRES[j][0]/260
        hit(frame,pitch,.31,pan)
        hit(frame,42,.16,pan,.08)
    for i,(_,_,_,pitch,_,light,_) in enumerate(KEYS):
        hit(light,pitch+12,.09,.2+.6*i/9,.49)
    for f,p in [(3061,84),(3373,72),(3541,84)]:
        hit(f,p,.19)
    with wave.open(str(folder/"timing-guide.wav"),"wb") as w:
        w.setparams((2,2,RATE,0,"NONE","not compressed"))
        for k in range(0,len(audio),96000):
            block=array.array("h",(int(max(-1,min(1,v))*30000) for v in audio[k:k+96000]))
            if sys.byteorder!="little": block.byteswap()
            w.writeframesraw(block.tobytes())


def linear_curves(action):
    """New actions use channel bags. Legacy Blender uses action.fcurves."""
    curves=[]
    for layer in getattr(action,"layers",()):
        for strip in layer.strips:
            for bag in getattr(strip,"channelbags",()):
                curves.extend(bag.fcurves)
    if not curves:
        curves=list(getattr(action,"fcurves",()))
    if not curves:
        raise RuntimeError("Cannot access animation channels for "+action.name)
    for curve in curves:
        for key in curve.keyframe_points:
            key.interpolation="LINEAR"
        curve.extrapolation="CONSTANT"
        curve.update()
    return len(curves)

def blender_setup(bpy,rig,cues):
    scene=bpy.data.scenes.new("EC_60s_Timing")
    scene.use_fake_user=True
    r=scene.render
    r.engine="CYCLES"
    r.fps=FPS
    r.fps_base=1.0
    r.resolution_x, r.resolution_y, r.resolution_percentage=3840,2160,100
    r.image_settings.file_format="OPEN_EXR"
    r.image_settings.color_depth="16"
    r.image_settings.exr_codec="ZIP"
    scene.frame_start,scene.frame_end=START,END
    scene.unit_settings.system="METRIC"
    try:
        scene.view_settings.view_transform="AgX"
    except (TypeError,ValueError):
        print("AgX unavailable in the current color configuration.")
    col=bpy.data.collections.new("EC_SIGNAL_RIG")
    scene.collection.children.link(col)
    sheet=bpy.data.texts.new("EC_Cue_Sheet.txt")
    sheet.use_fake_user=True
    sheet.write("60 fps | 48 kHz | zero-based audio samples | "+scene.name+"\n")
    sheet.write("Collection: "+col.name+" | Scalar controls on empties\n\n")
    names={}
    controls={}
    for index,(name,tracks) in enumerate(rig.items()):
        ob=bpy.data.objects.new(name,None)
        col.objects.link(ob)
        ob.empty_display_type="PLAIN_AXES"
        ob.empty_display_size=.006
        ob.location=((index-4.5)*.019,0,0) if name!=CORE else (0,.027,0)
        names[name]=ob.name
        controls[name]=ob
        sheet.write(name+" -> "+ob.name+" | "+", ".join(tracks.keys())+"\n")
        for prop,knots in tracks.items():
            path='["'+prop+'"]'
            for frame,value in knots:
                ob[prop]=float(value)
                if not ob.keyframe_insert(data_path=path,frame=frame,group="Candle signals"):
                    raise RuntimeError("Failed to key "+ob.name+" "+prop)
            ob[prop]=float(knots[0][1])
        action=ob.animation_data.action
        action.name=ob.name+"_Signals"
        if linear_curves(action)!=len(tracks):
            raise RuntimeError("Channel count mismatch on "+ob.name)
    sheet.write("\nFrame    Seconds   Audio sample   Event   Object   MIDI\n")
    for f,label,obj,pitch in cues:
        scene.timeline_markers.new(label,frame=f)
        sheet.write("%4d    %7.3f   %9d      %s   %s   %s\n"%
                    (f,(f-START)/FPS,(f-START)*SPF,label,names.get(obj,""),pitch))
    # Test actual animation on the new scene, including interpolated values.
    try:
        for frame in (1,841,961,1486,2670,2902,3001,3060,3061,3427,3491,3496,3519,3600):
            scene.frame_set(frame)
            for name,tracks in rig.items():
                for prop,knots in tracks.items():
                    if abs(controls[name][prop]-at(knots,frame))>1e-4:
                        raise RuntimeError("Animation mismatch: %s %s frame %d"%(name,prop,frame))
    finally:
        scene.frame_set(START)
    print("Created",scene.name,col.name,sheet.name)
    print("Choose the new timing scene in the Scene selector. Save manually to keep it.")

def main():
    rig,cues=build()
    validate(rig,cues)
    try:
        import bpy
    except ModuleNotFoundError:
        bpy=None
    if bpy is not None:
        blender_setup(bpy,rig,cues)
        args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    else:
        args=sys.argv[1:]
    if args:
        if len(args)!=2 or args[0]!="--export":
            raise ValueError("Expected --export NEW_FOLDER")
        export(rig,cues,args[1])
        print("Wrote synchronization material to",args[1])

if __name__=="__main__":
    main()

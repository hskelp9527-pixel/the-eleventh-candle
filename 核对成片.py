"""复核编码视频规格以及 25 枚音符对应区段中，AAC 相对 48 kHz 母带的时差与音高。"""
from pathlib import Path
from 乐谱 import NOTES, LETTERS
import sys, json,subprocess
import soundfile as sf
import numpy as np
from scipy.signal import correlate
file=Path(sys.argv[1] if len(sys.argv)>1 else "第十一根蜡烛_星愿版.mp4").resolve()
base=Path(__file__).resolve().parent
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-print_format','json',str(file)]))
video,audio=meta["streams"][:2]
print(video["codec_name"],video['width'],video['height'],video['r_frame_rate'],video["nb_frames"],video["duration"],audio['codec_name'],audio['sample_rate'],audio['channels'],audio["duration"])
assert int(video['nb_frames'])==3600 and video['r_frame_rate']=='60/1' and video['width']==2560 and video['height']==1440
assert abs(float(audio['duration'])-60.)<.025 and audio['sample_rate']=='48000' and audio['channels']==2
wav,sr=sf.read(base/'混音.wav',dtype='float32')
assert sr==48000
wav=wav.mean(1)
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-vn','-ar','48000','-ac','1','-f','f32le','-'])
observed=np.frombuffer(raw,dtype='<f4')
lags=[];mismatch=0;strength=[]
for f,midi,key in NOTES:
    start=(f-1)*800
    source=wav[start:start+10600]
    clip=observed[start-1400:start+12000]
    cor=correlate(clip,source,mode='valid',method='fft')
    delay=cor.argmax()-1400
    lag=clip[delay+1400:delay+1400+len(source)]
    corr=np.dot(lag,source)/(np.linalg.norm(source)*np.linalg.norm(lag))
    strength.append(corr)
    lags.append(abs(delay))
    # Ignore the attack of the doubling octave bell. The shortest note lasts 15,200 samples.
    x=observed[start+5000:start+15000]
    model=np.array(sorted({m for _,m,_ in NOTES}))
    freq=440*2**((model-69)/12)
    notes=abs(np.exp(-2j*np.pi/48000*np.outer(freq,np.arange(len(x))))@(x*np.hanning(len(x))))
    best=model[np.argmax(notes)]
    if best!=midi:mismatch+=1
    print('%4d %s | MIDI %d / %d | lag %+d samples | correlation %.5f'%(f,LETTERS[key],midi,best,delay,corr))
print('Maximum delay',max(lags),'samples, minimum correlation',min(strength),'pitch errors',mismatch)
assert max(lags)<100 and min(strength)>.93 and not mismatch


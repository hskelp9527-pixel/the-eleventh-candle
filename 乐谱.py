"""生日快乐，3/4 拍。第一脚至最后一个 C 跨 22 拍，重复音靠原键反弹。"""
from math import sin,pi
START=815
BEAT=38
# 左手低音区、右手高音区有重复的音。每个键始终只发同一个音。
LETTERS="2ETF748YJ0"
MIDIS=(67,69,72,71,74,67,79,76,77,72)
ROWS=('1234567890','QWERTYUIOP','ASDFGHJKL;')
def centre(ch):
    r=next(i for i,line in enumerate(ROWS) if ch in line)
    return (-85.5+19*ROWS[r].index(ch)+4.7*max(0,r-1),-19.*r)
CENTRES=tuple(centre(ch) for ch in LETTERS)
BEATS=(0,.5,1,2,3,4, 6,6.5,7,8,9,10, 12,12.5,13,14,15,16,17, 18,18.5,19,20,21,22)
ROUTE=(0,0,1,0,2,3, 0,0,1,0,4,2, 5,5,6,7,2,3,1, 8,8,7,2,4,9)
NOTES=[(START+int(beat*BEAT), MIDIS[j], j) for beat,j in zip(BEATS,ROUTE)]
FIRST=[next(t for t,p,i in NOTES if i==j) for j in range(10)]
def motion(j):
    # Keycap stays still until first sole contact. The escapement then drops,
    # springs back and exposes the diorama for a beat.
    curve={1:0.}
    for i,(t,p,k) in enumerate(NOTES):
        if j!=k:continue
        gap=NOTES[i+1][0]-t if i+1<len(NOTES) else 30
        if gap<=20:
            tail=[(8,1.2),(11,3.65),(14,2.18),(17,0)]
        else:
            hold=min(31,gap-15)
            tail=[(8,2.23),(10,5.15),(13,7.35),(hold,6.56),(hold+7,1.95),(hold+11,0.)]
        for dt,dz in [(0,0),(2,-1.34),(4,-2.35),(6,-.52)]+tail:
            curve[t+dt]=dz
    return sorted(curve.items())
def height(j,f):
    keys=MOTION[j]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a<=f<=b:return 14+x+(y-x)*(f-a)/(b-a)
    return 14.
MOTION=[motion(j) for j in range(10)]

import numpy as np, wave, sys, subprocess
SR=48000; BPM=130; STEP=60/BPM/4
src_wav, out_wav, out_filter = sys.argv[1:4]
w=wave.open(src_wav); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
# slices: (src_start, steps, zoom)
SL=[(0.35,8,1.00),(1.00,1,1.18),(1.00,1,1.36),(1.00,2,1.18),(1.00,3,1.00),(0.15,1,1.25),
    (0.35,2,1.20),(0.35,2,1.40),(0.35,8,1.10),(1.00,1,1.30),(1.00,1,1.50),(1.00,2,1.00)]
total_steps=sum(s[1] for s in SL); N=int(round(total_steps*STEP*SR))
voc=np.zeros((N,2),np.float32); t=0
for i,(s0,n,z) in enumerate(SL):
    if i==len(SL)-1: break  # last slice = break (silence + freeze)
    L=int(n*STEP*SR); seg=a[int(s0*SR):int(s0*SR)+L].copy()
    f=int(0.006*SR); env=np.ones(len(seg)); env[:f]=np.linspace(0,1,f); env[-f:]=np.linspace(1,0,f)
    seg*=env[:,None]; st=int(round(t*STEP*SR)); voc[st:st+len(seg)]+=seg; t+=n
# drums
def kick():
    d=int(.35*SR); tt=np.arange(d)/SR; fr=45+110*np.exp(-tt*28)
    return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*7)
def snare():
    d=int(.18*SR); tt=np.arange(d)/SR; n=np.random.randn(d); n=np.diff(n,prepend=0)
    return (0.6*n+0.5*np.sin(2*np.pi*190*tt))*np.exp(-tt*22)
def tom(f=140):
    d=int(.2*SR); tt=np.arange(d)/SR; return np.sin(2*np.pi*f*tt*(1+0.5*np.exp(-tt*30)))*np.exp(-tt*16)
def hat():
    d=int(.04*SR); n=np.diff(np.diff(np.random.randn(d),prepend=0),prepend=0); return n*np.exp(-np.arange(d)/SR*90)*0.25
np.random.seed(1)
K,S,T,H=kick(),snare(),tom(),hat()
drum=np.zeros(N+SR,np.float32)
def put(x,step,g=1):
    st=int(round(step*STEP*SR)); drum[st:st+len(x)]+=x*g
play_steps=total_steps-SL[-1][1]
for b in range(0,play_steps,16):
    for s in [0,3,6,10]: put(K,b+s,0.9)
    for s in [4,12]: put(S,b+s,0.55)
    for s in [7,9,14,15]: put(T,b+s,0.35)
    for s in range(0,16,2): put(H,b+s)
drum=drum[:N]; mix=voc*1.0+drum[:,None]*0.55
mix/=max(1e-6,np.abs(mix).max()/0.89)
# bed: beat continues under the start of the main video (4 bars, fade out on the last 2)
if len(sys.argv)>4:
    BARS=4; NB=int(round(BARS*16*STEP*SR)); bed=np.zeros(NB+SR,np.float32)
    def putb(x,step,g=1):
        st=int(round(step*STEP*SR)); bed[st:st+len(x)]+=x*g
    for b in range(0,BARS*16,16):
        for s_ in [0,3,6,10]: putb(K,b+s_,0.9)
        for s_ in [4,12]: putb(S,b+s_,0.55)
        for s_ in [7,9,14,15]: putb(T,b+s_,0.35)
        for s_ in range(0,16,2): putb(H,b+s_)
    bed=bed[:NB]; bed/=np.abs(bed).max(); bed*=0.30  # ~-10 dBFS peak, under the voice
    fl=NB//2; bed[-fl:]*=np.linspace(1,0,fl)**1.5
    ob=wave.open(sys.argv[4],'wb'); ob.setnchannels(2); ob.setsampwidth(2); ob.setframerate(SR)
    ob.writeframes((np.repeat(bed[:,None],2,1)*32767).astype(np.int16).tobytes()); ob.close()
o=wave.open(out_wav,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((mix*32767).astype(np.int16).tobytes()); o.close()
# video filter
W,Hh=1080,1920; parts=[]; t=0
for i,(s0,n,z) in enumerate(SL):
    d=n*STEP
    if i==len(SL)-1:
        v=f"[0:v]trim=start={s0+0.2}:duration=0.034,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={d}"
    else:
        v=f"[0:v]trim=start={s0}:duration={d},setpts=PTS-STARTPTS"
    sw,sh=int(W*z)//2*2,int(Hh*z)//2*2
    v+=f",scale={sw}:{sh},crop={W}:{Hh}:{(sw-W)//2}:{int((sh-Hh)*0.35)},fps=30,trim=duration={d},setsar=1"
    if t%16==0 or i==len(SL)-1: v+=",eq=brightness=0.0:eval=frame,fade=in:st=0:d=0.12:color=white"
    if i==len(SL)-1: v+=",hue=s=0"
    parts.append(v+f"[v{i}]"); t+=n
f=";\n".join(parts)+";\n"+"".join(f"[v{i}]" for i in range(len(SL)))+f"concat=n={len(SL)}:v=1:a=0[iv]"
open(out_filter,'w').write(f); print("intro seconds",N/SR)

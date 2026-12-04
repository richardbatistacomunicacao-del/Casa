"""(PSY=1 no ambiente aplica filtro psicodélico na abertura)
Gancho do sino (picotado) + batidão de balada (house 128 BPM) para fundo.
uso: python3 make_balada.py src_intro.wav intro.wav intro.filter bed.wav bed_seconds"""
import numpy as np, wave, sys, os
PSY=os.environ.get('PSY')=='1'
SR=48000; BPM=128; STEP=60/BPM/4
src_wav,out_wav,out_filter,bed_wav,bed_sec=sys.argv[1:6]; bed_sec=float(bed_sec)
w=wave.open(src_wav); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
SL=[(0.35,8,1.00),(1.00,1,1.18),(1.00,1,1.36),(1.00,2,1.18),(1.00,3,1.00),(0.15,1,1.25),
    (0.35,2,1.20),(0.35,2,1.40),(0.35,8,1.10),(1.00,1,1.30),(1.00,1,1.50),(1.00,2,1.00)]
rng=np.random.default_rng(1)
def kick():
    d=int(.3*SR); t=np.arange(d)/SR; f=50+140*np.exp(-t*35)
    return np.tanh(1.5*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9))
def clap():
    d=int(.2*SR); t=np.arange(d)/SR; n=np.diff(rng.standard_normal(d),prepend=0)
    e=np.exp(-t*25)+0.6*np.exp(-np.maximum(t-.01,0)*60)*(t>.01)
    return n*e*0.5
def hat(open_=True):
    d=int((.12 if open_ else .04)*SR); t=np.arange(d)/SR
    n=np.diff(np.diff(rng.standard_normal(d),prepend=0),prepend=0)
    return n*np.exp(-t*(30 if open_ else 90))*0.18
def saw(f,d):
    t=np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))
def lp(x,c=0.15):
    y=np.empty_like(x); s=0.0
    for i,v in enumerate(x): s+=c*(v-s); y[i]=s
    return y
K,C,OH,CH=kick(),clap(),hat(True),hat(False)
ROOTS=[55.0,43.65,65.41,49.0]   # Am - F - C - G
CHORDS=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
BASS={r:lp(saw(r,STEP*1.6)*np.exp(-np.arange(int(STEP*1.6*SR))/SR*6),0.08) for r in ROOTS}
STAB={i:lp(sum(saw(f,STEP*1.5) for f in ch)*np.exp(-np.arange(int(STEP*1.5*SR))/SR*7),0.12) for i,ch in enumerate(CHORDS)}
def beat(steps, full=True):
    N=int(round(steps*STEP*SR)); x=np.zeros(N+SR,np.float32); duck=np.ones(N+SR,np.float32)
    def put(s,step,g):
        st=int(round(step*STEP*SR)); x[st:st+len(s)]+=s*g
    for st in range(steps):
        bar=(st//16)%4; p=st%16
        if p%4==0:
            put(K,st,0.9); i=int(round(st*STEP*SR)); L=int(0.18*SR)
            duck[i:i+L]=np.minimum(duck[i:i+L],np.linspace(0.25,1,L))
        if p in (4,12): put(C,st,0.6)
        if p%4==2: put(OH,st,1.0)
        if p%2==1: put(CH,st,1.0)
        if full:
            if p%4==2: put(BASS[ROOTS[bar]],st,0.35)
            if p in (2,6,10,14) and bar%2==0 or p in (3,11) and bar%2==1: put(STAB[bar],st,0.10)
    return x[:N], duck[:N]
# --- intro
tot=sum(s[1] for s in SL); N=int(round(tot*STEP*SR)); voc=np.zeros((N,2),np.float32); t=0
for i,(s0,n,z) in enumerate(SL):
    if i==len(SL)-1: break
    L=int(n*STEP*SR); seg=a[int(s0*SR):int(s0*SR)+L].copy(); f=int(.006*SR)
    env=np.ones(len(seg)); env[:f]=np.linspace(0,1,f); env[-f:]=np.linspace(1,0,f)
    st=int(round(t*STEP*SR)); voc[st:st+len(seg)]+=seg*env[:,None]; t+=n
play=tot-SL[-1][1]
d,_=beat(tot); d[int(round(play*STEP*SR)):]=0
# riser on the last bar of intro
rs=int(round(16*STEP*SR)); re_=int(round(play*STEP*SR)); r=rng.standard_normal(re_-rs)
r=np.diff(r,prepend=0)*np.linspace(0,1,re_-rs)**2*0.25; d[rs:re_]+=r
mix=voc+d[:,None]*0.5; mix/=np.abs(mix).max()/0.89
def wr(p,x):
    o=wave.open(p,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); o.close()
wr(out_wav,mix)
# --- bed for the whole main video
steps=int(np.ceil(bed_sec/STEP)); b,_=beat(steps); b=b[:int(bed_sec*SR)]
b/=np.abs(b).max(); fo=int(2.5*SR); b[-fo:]*=np.linspace(1,0,fo)
wr(bed_wav,np.repeat(b[:,None],2,1)*0.9)
# --- video filter (from intro source video)
W,H=1080,1920; parts=[]; t=0
for i,(s0,n,z) in enumerate(SL):
    dd=n*STEP
    v=(f"[0:v]trim=start={s0+0.2}:duration=0.034,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={dd}"
       if i==len(SL)-1 else f"[0:v]trim=start={s0}:duration={dd},setpts=PTS-STARTPTS")
    sw,sh=int(W*z)//2*2,int(H*z)//2*2
    v+=f",scale={sw}:{sh},crop={W}:{H}:{(sw-W)//2}:{int((sh-H)*0.35)},fps=30,trim=duration={dd},setsar=1"
    if PSY:  # separação RGB que cresce com o zoom
        sh_=int(6+(z-1)*40); v+=f",rgbashift=rh=-{sh_}:bh={sh_}:gv={sh_//2}"
    if t%16==0: v+=",fade=in:st=0:d=0.12:color=white"
    if i==len(SL)-1: v+=",hue=s=0"
    parts.append(v+f"[v{i}]"); t+=n
open(out_filter,'w').write(";\n".join(parts)+";\n"+"".join(f"[v{i}]" for i in range(len(SL)))+f"concat=n={len(SL)}:v=1:a=0"
    +(f",hue=H=2*PI*t*{BPM/60/2}:s=1.9,lagfun=decay=0.82,eq=contrast=1.15,vignette=PI/5" if PSY else "")+"[iv]")
print("intro", N/SR)

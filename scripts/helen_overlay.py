"""Gera camada de legendas + animações (RGBA cru em stdout, 1080x1920 @30fps).
uso: python3 helen_overlay.py words.json fontes_dir duracao [--preview t1,t2,... saida_dir]"""
import sys, json, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
words=json.load(open(sys.argv[1])); FD=sys.argv[2]; DUR=float(sys.argv[3])
NAVY=(24,52,128,255); MAG=(229,25,126,255); WHITE=(255,255,255,255); YEL=(255,214,0,255); GOLD=(255,200,80)
FIX={"contraternização":"confraternização","para":"pra"}
def anton(s): return ImageFont.truetype(f"{FD}/Anton-Regular.ttf.ttf",s)
def mont(s,w="Black"):
    f=ImageFont.truetype(f"{FD}/Montserrat.ttf",s); f.set_variation_by_name(w); return f
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def emoji(ch,size):
    im=Image.new("RGBA",(160,160)); ImageDraw.Draw(im).text((10,10),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
def shadowed(im,blur=10,off=(0,8),alpha=150):
    pad=30; base=Image.new("RGBA",(im.width+2*pad,im.height+2*pad))
    sh=Image.new("RGBA",base.size); a=im.getchannel("A").point(lambda v:v*alpha//255)
    sh.paste((0,0,0,255),(pad+off[0],pad+off[1]),a); sh=sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh); base.alpha_composite(im,(pad,pad)); return base
def ease_back(x):
    x=max(0,min(1,x)); c=1.70158; return 1+(c+1)*(x-1)**3+c*(x-1)**2
# ---------- legendas: grupos de até 3 palavras, quebra na pontuação ----------
toks=[]
for w in words:
    t=w["w"]; core=t.strip(",.!?"); t=FIX.get(core,core); toks.append(dict(t=t.upper(),s=w["s"],e=w["e"],brk=w["w"][-1:] in ",.!?"))
CF=mont(78,"Black"); _d=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def gw(g): return sum(_d.textlength(t["t"],font=CF) for t in g)+_d.textlength(" ",font=CF)*(len(g)-1)
# junta "SHOPPING C" num token só
_m=[]
for t in toks:
    if _m and t["t"]=="C" and _m[-1]["t"]=="SHOPPING": _m[-1].update(t=_m[-1]["t"]+" C",e=t["e"],brk=t["brk"])
    else: _m.append(t)
toks=_m
groups=[]; cur=[]
for i,t in enumerate(toks):
    if cur and gw(cur+[t])>900: groups.append(cur); cur=[]
    cur.append(t)
    if len(cur)==3 or t["brk"] or (i+1<len(toks) and toks[i+1]["s"]-t["e"]>0.35):
        groups.append(cur); cur=[]
if cur: groups.append(cur)
for i,g in enumerate(groups):
    g0=g[0]["s"]; nxt=groups[i+1][0]["s"] if i+1<len(groups) else g[-1]["e"]+0.4
    for k,t in enumerate(g): t["ae"]=g[k+1]["s"] if k+1<len(g) else min(nxt,t["e"]+0.5)
    groups[i]=dict(w=g,s=g0,e=min(nxt,g[-1]["e"]+0.6))
cache={}
def cap_img(gi,active):
    key=(gi,active)
    if key in cache: return cache[key]
    g=groups[gi]["w"]; d=ImageDraw.Draw(Image.new("RGBA",(1,1)))
    sp=d.textlength(" ",font=CF); ws=[d.textlength(t["t"],font=CF) for t in g]
    tw=sum(ws)+sp*(len(g)-1); h=110; im=Image.new("RGBA",(int(tw)+40,h+40)); dr=ImageDraw.Draw(im); x=20
    for k,t in enumerate(g):
        col=MAG if k==active else WHITE
        if k==active:  # caixa amarela atrás da palavra ativa
            l,tp,r,b=dr.textbbox((x,20),t["t"],font=CF); dr.rounded_rectangle([l-12,tp-10,r+12,b+12],14,fill=YEL); col=NAVY
        dr.text((x,20),t["t"],font=CF,fill=col,stroke_width=0 if k==active else 7,stroke_fill=(0,0,0,255))
        x+=ws[k]+sp
    if im.width>1000: im=im.resize((1000,int(im.height*1000/im.width)),Image.LANCZOS)
    out=shadowed(im); cache[key]=out; return out
# ---------- figurinhas / títulos ----------
def pill(txt,font,bg,fg,padx=40,pady=20):
    d=ImageDraw.Draw(Image.new("RGBA",(1,1))); l,t,r,b=d.textbbox((0,0),txt,font=font)
    im=Image.new("RGBA",(r-l+2*padx,b-t+2*pady)); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([0,0,im.width-1,im.height-1],im.height//2,fill=bg); dr.text((padx-l,pady-t),txt,font=font,fill=fg); return im
def stack(items,gap=14):
    w=max(i.width for i in items); h=sum(i.height for i in items)+gap*(len(items)-1); im=Image.new("RGBA",(w,h)); y=0
    for i in items: im.alpha_composite(i,((w-i.width)//2,y)); y+=i.height+gap
    return im
def text_img(txt,font,fill,stroke=0,sc=(0,0,0,255)):
    d=ImageDraw.Draw(Image.new("RGBA",(1,1))); l,t,r,b=d.textbbox((0,0),txt,font=font,stroke_width=stroke)
    im=Image.new("RGBA",(r-l,b-t)); ImageDraw.Draw(im).text((-l,-t),txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc); return im
def row(items,gap=16):
    w=sum(i.width for i in items)+gap*(len(items)-1); h=max(i.height for i in items); im=Image.new("RGBA",(w,h)); x=0
    for i in items: im.alpha_composite(i,(x,(h-i.height)//2)); x+=i.width+gap
    return im
def card(lines_img,bg=NAVY,pad=36,r=36,border=YEL):
    im=Image.new("RGBA",(lines_img.width+2*pad,lines_img.height+2*pad)); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([0,0,im.width-1,im.height-1],r,fill=bg,outline=border,width=6); im.alpha_composite(lines_img,(pad,pad)); return im
STICK=[
 # (início, fim, imagem, y_centro, tipo)
 (0.25,3.0, shadowed(stack([pill("RECADINHO DE",mont(44),YEL,NAVY), row([text_img("FIM DE ANO",anton(120),WHITE,6), emoji("🎉",100)])],8)), 250,"pop"),
 (9.85,13.2, shadowed(stack([pill("ATENÇÃO!",mont(40),YEL,NAVY), text_img("RECESSO",anton(150),MAG,6,(255,255,255,255)), pill("FÉRIAS COLETIVAS",mont(48),NAVY,WHITE)],8)), 280,"pop"),
 (13.6,18.4, shadowed(card(stack([text_img("FECHADOS A PARTIR DE",mont(40),YEL), text_img("18/12",anton(170),WHITE),
                                   text_img("VOLTAMOS",mont(40),YEL), text_img("11/01",anton(170),MAG,5,(255,255,255,255))],4))), 1330,"pop"),
 (20.9,24.2, shadowed(stack([row([emoji("🎄",110), text_img("FELIZ",anton(130),WHITE,6)]), text_img("NATAL!",anton(170),MAG,6,(255,255,255,255))],0)), 280,"pop"),
 (24.2,DUR+1, shadowed(stack([text_img("BOAS FESTAS!",anton(150),YEL,6), pill("ATÉ 11/01 · @SHOPPINGCOFICIAL",mont(36),MAG,WHITE)],10)), 300,"pop"),
]
# ---------- partículas (brilhos dourados caindo) ----------
random.seed(7)
P=[dict(x=random.uniform(0,W),y=random.uniform(-H,H),v=random.uniform(40,120),r=random.uniform(2,6),ph=random.uniform(0,6.28),sw=random.uniform(10,40)) for _ in range(70)]
spark=Image.new("RGBA",(41,41)); ds=ImageDraw.Draw(spark)
for rr,a in [(20,40),(12,90),(6,200),(3,255)]: ds.ellipse([20-rr,20-rr,20+rr,20+rr],fill=GOLD+(a,))
spark=spark.filter(ImageFilter.GaussianBlur(1.2))
def particles(fr,t,intensity):
    for p in P:
        y=(p["y"]+p["v"]*t)%(H+100)-50; x=p["x"]+math.sin(t*1.3+p["ph"])*p["sw"]
        tw=0.5+0.5*math.sin(t*5+p["ph"]*3); a=intensity*tw
        if a<0.05: continue
        s=int(8+p["r"]*5); sp=spark.resize((s,s)); sp.putalpha(sp.getchannel("A").point(lambda v,a=a:int(v*a)))
        fr.alpha_composite(sp,(int(x-s/2),int(y-s/2)))
def frame(t):
    fr=Image.new("RGBA",(W,H))
    inten=0.35+0.45*max(0,min(1,(t-20.5)/1.0)) if t>20.5 else (0.35 if t<3.2 else 0.18)
    particles(fr,t,inten)
    for s,e,img,yc,kind in STICK:
        if s<=t<e:
            k=ease_back((t-s)/0.35); fade=min(1,(e-t)/0.2) if e<DUR else 1
            sc=max(0.01,k*(1 if fade>=1 else 0.85+0.15*fade))
            bob=math.sin((t-s)*3)*6
            im=img.resize((max(1,int(img.width*sc)),max(1,int(img.height*sc))),Image.BICUBIC)
            if fade<1: im.putalpha(im.getchannel("A").point(lambda v:int(v*fade)))
            fr.alpha_composite(im,(int(W/2-im.width/2),int(yc-im.height/2+bob)))
    for gi,g in enumerate(groups):
        if g["s"]<=t<g["e"] and not (STICK[2][0]<=t<STICK[2][1]):
            act=max([k for k,w in enumerate(g["w"]) if w["s"]<=t] or [0])
            im=cap_img(gi,act); ka=ease_back((t-g["s"])/0.18); sc=0.8+0.2*ka
            im=im.resize((int(im.width*sc),int(im.height*sc)),Image.BICUBIC)
            fr.alpha_composite(im,(int(W/2-im.width/2),int(1400-im.height/2)))
    return fr
if "--preview" in sys.argv:
    i=sys.argv.index("--preview"); ts=[float(x) for x in sys.argv[i+1].split(",")]; od=sys.argv[i+2]
    for t in ts: frame(t).save(f"{od}/ov_{t:05.2f}.png")
else:
    out=sys.stdout.buffer; n=int(round(DUR*FPS))
    for f in range(n): out.write(frame(f/FPS).tobytes())

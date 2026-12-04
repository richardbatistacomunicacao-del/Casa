"""Gera capas 1080x1920 dos vídeos. uso: python3 make_capas.py frame1.png frame2.png pasta_fontes pasta_saida"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
f1,f2,FD,OUT=sys.argv[1:5]
NAVY=(24,52,128); MAG=(229,25,126); WHITE=(255,255,255); YEL=(255,214,0)
def anton(s): return ImageFont.truetype(f"{FD}/Anton-Regular.ttf.ttf",s)
def mont(s,w="ExtraBold"):
    f=ImageFont.truetype(f"{FD}/Montserrat.ttf",s); f.set_variation_by_name(w); return f
def base(p,band=(1280,1410)):
    im=Image.open(p).convert("RGB")
    # apaga a legenda queimada no vídeo (faixa ~y1340): desfoque forte só nessa faixa
    y0,y1=band; reg=im.crop((0,y0-40,im.width,y1+40)).filter(ImageFilter.GaussianBlur(28))
    for _ in range(2): reg=reg.filter(ImageFilter.GaussianBlur(28))
    m=Image.new("L",reg.size,0); ImageDraw.Draw(m).rectangle([0,30,reg.width,reg.height-30],fill=255)
    im.paste(reg,(0,y0-40),m.filter(ImageFilter.GaussianBlur(12)))
    im=ImageEnhance.Contrast(im).enhance(1.08); im=ImageEnhance.Color(im).enhance(1.12)
    return im.convert("RGBA")
def grad(im,y0,y1,a0,a1):
    g=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(g)
    for y in range(y0,y1): d.line([(0,y),(im.width,y)],fill=(10,12,30,int(a0+(a1-a0)*(y-y0)/(y1-y0))))
    return Image.alpha_composite(im,g)
def text_c(im,y,txt,font,fill,shadow=True,stroke=0,sc=(0,0,0)):
    d=ImageDraw.Draw(im); w=d.textlength(txt,font=font); x=(im.width-w)/2
    if shadow:
        sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+6,y+8),txt,font=font,fill=(0,0,0,170))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((x,y),txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc)
    return im
def pill(im,y,txt,font,bg,fg,padx=42,pady=22,r=None):
    d=ImageDraw.Draw(im); l,t,rr,b=d.textbbox((0,0),txt,font=font); w,h=rr-l,b-t
    x=(im.width-w)/2; box=[x-padx,y,x+w+padx,y+h+2*pady]
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([box[0]+6,box[1]+10,box[2]+6,box[3]+10],r or (h+2*pady)//2,fill=(0,0,0,140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d=ImageDraw.Draw(im); d.rounded_rectangle(box,r or (h+2*pady)//2,fill=bg); d.text((x-l,y+pady-t),txt,font=font,fill=fg)
    return box[3]
# ---------- capa 1: Live de inverno
im=base(f1); im=grad(im,740,1920,0,235)
y=pill(im,880,"OLHA O SININHO!!",mont(58,"Black"),YEL,NAVY)
im=text_c(im,y+18,"VEM LIVE E PROMO POR AÍ!",mont(46,"Black"),WHITE); y+=80
im=text_c(im,y+20,"LIVE DE",anton(150),WHITE)
im=text_c(im,y+190,"INVERNO",anton(250),MAG,stroke=6,sc=WHITE)
y=pill(im,y+505,"09/12 · AO MEIO-DIA",mont(66,"Black"),NAVY,WHITE)
im=text_c(im,y+30,"AO VIVO NO TIKTOK + INSTAGRAM",mont(38,"Bold"),WHITE)
im.convert("RGB").save(f"{OUT}/capa-video-1-live-inverno.jpg",quality=93)
# ---------- capa 2: Colcha Illusion
im=base(f2); im=grad(im,0,330,150,0); im=grad(im,880,1920,0,225)
y=pill(im,960,"OLHA O SININHO!!",mont(58,"Black"),YEL,NAVY)
im=text_c(im,y+18,"VEM LIVE E PROMO POR AÍ!",mont(46,"Black"),WHITE); y+=80
im=text_c(im,y+10,"COLCHA",anton(170),WHITE)
im=text_c(im,y+210,"ILLUSION",anton(210),WHITE,stroke=6,sc=MAG)
# selo de preço
d=ImageDraw.Draw(im); cx,cy,R=830,690,165
sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([cx-R+8,cy-R+12,cx+R+8,cy+R+12],fill=(0,0,0,150))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im)
d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=MAG,outline=WHITE,width=8)
for txt,f,dy in [("QUEEN",mont(40,"Black"),-105),("R$",mont(46,"Black"),-55),("57,62",anton(120),-10)]:
    l,t,r,b=d.textbbox((0,0),txt,font=f); d.text((cx-(r-l)/2-l,cy+dy-t),txt,font=f,fill=WHITE)
d.text((cx-(d.textlength("",font=f))/2,cy),"",font=f)
im=text_c(im,y+480,"DESENHO 3D",mont(44,"Black"),YEL); y+=80
y2=pill(im,y+475,"PROMOÇÃO ATÉ 11/12",mont(56,"Black"),NAVY,WHITE)
im.convert("RGB").save(f"{OUT}/capa-video-2-colcha-illusion.jpg",quality=93)

# ================= versões quadradas 1080x1080 (feed) =================
def sq(p,y0):
    im=Image.open(p).convert("RGB").crop((0,y0,1080,y0+1080))
    im=ImageEnhance.Contrast(im).enhance(1.08); im=ImageEnhance.Color(im).enhance(1.12); return im.convert("RGBA")
# capa 1 quadrada: ela + sino à esquerda, texto em coluna à direita
im=sq(f1,40)
g=Image.new("RGBA",im.size,(0,0,0,0)); dg=ImageDraw.Draw(g)
for x in range(420,1080): dg.line([(x,0),(x,1080)],fill=(10,12,30,int(225*min(1,(x-420)/260))))
# topo sem sombra para manter o logo CAMESA visível
ga=g.getchannel("A"); fade=Image.linear_gradient("L").resize((1080,1080)).point(lambda v: 255 if v>45 else int(v*255/45))
ga=Image.composite(ga,Image.new("L",ga.size,0),Image.eval(fade,lambda v:v)); g.putalpha(ga)
im=Image.alpha_composite(im,g)
def tc(im,cx,y,txt,font,fill,stroke=0,sc=(0,0,0)):
    d=ImageDraw.Draw(im); l,t,r,b=d.textbbox((0,0),txt,font=font,stroke_width=stroke); x=cx-(r-l)/2-l
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+5,y+7-t),txt,font=font,fill=(0,0,0,170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text((x,y-t),txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc); return y+(b-t)
def pc(im,cx,y,txt,font,bg,fg,padx=30,pady=14):
    d=ImageDraw.Draw(im); l,t,r,b=d.textbbox((0,0),txt,font=font); w,h=r-l,b-t; box=[cx-w/2-padx,y,cx+w/2+padx,y+h+2*pady]
    d.rounded_rectangle(box,(h+2*pady)//2,fill=bg); d.text((cx-w/2-l,y+pady-t),txt,font=font,fill=fg); return box[3]
CX=800
y=pc(im,CX,215,"OLHA O SININHO!!",mont(36,"Black"),YEL,NAVY)
y=tc(im,CX,y+20,"VEM LIVE E PROMO",mont(30,"Black"),WHITE)
y=tc(im,CX,y+8,"POR AÍ!",mont(30,"Black"),WHITE)
y=tc(im,CX,y+30,"LIVE DE",anton(120),WHITE)
y=tc(im,CX,y+25,"INVERNO",anton(150),MAG,stroke=4,sc=WHITE)
y=pc(im,CX,y+40,"09/12 · MEIO-DIA",mont(44,"Black"),NAVY,WHITE)
y=tc(im,CX,y+30,"AO VIVO NO",mont(28,"Bold"),WHITE)
tc(im,CX,y+12,"TIKTOK + INSTAGRAM",mont(28,"Bold"),WHITE)
im.convert("RGB").save(f"{OUT}/capa-video-1-live-inverno-quadrada.jpg",quality=93)
# capa 2 quadrada
im=sq(f2,70); im=grad(im,0,200,120,0); im=grad(im,500,1080,0,215)
y=pill(im,520,"OLHA O SININHO!!",mont(42,"Black"),YEL,NAVY,padx=34,pady=16)
im=text_c(im,y+14,"VEM LIVE E PROMO POR AÍ!",mont(36,"Black"),WHITE); y+=65
im=text_c(im,y+5,"COLCHA ILLUSION",anton(128),WHITE)
d=ImageDraw.Draw(im); f=anton(128); w1=d.textlength("COLCHA ",font=f); wt=d.textlength("COLCHA ILLUSION",font=f)
d.text(((1080-wt)/2+w1,y+5),"ILLUSION",font=f,fill=WHITE,stroke_width=5,stroke_fill=MAG)
im=text_c(im,y+170,"DESENHO 3D",mont(34,"Black"),YEL); y+=50
pill(im,y+195,"PROMOÇÃO ATÉ 11/12",mont(48,"Black"),NAVY,WHITE,padx=36,pady=16)
cx,cy,R=880,330,145
sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([cx-R+8,cy-R+12,cx+R+8,cy+R+12],fill=(0,0,0,150))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im)
d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=MAG,outline=WHITE,width=7)
for txt,ff,dy in [("QUEEN",mont(34,"Black"),-88),("R$",mont(38,"Black"),-46),("57,62",anton(100),-8)]:
    l,t,r,b=d.textbbox((0,0),txt,font=ff); d.text((cx-(r-l)/2-l,cy+dy-t),txt,font=ff,fill=WHITE)
im.convert("RGB").save(f"{OUT}/capa-video-2-colcha-illusion-quadrada.jpg",quality=93)

# ================= versões 4:5 1080x1350 (feed) =================
# capa 1 4:5: ela + sino à esquerda, texto em coluna à direita
im=base(f1).crop((0,0,1080,1350))
g=Image.new("RGBA",im.size,(0,0,0,0)); dg=ImageDraw.Draw(g)
for x in range(400,1080): dg.line([(x,0),(x,1350)],fill=(10,12,30,int(225*min(1,(x-400)/260))))
for y_ in range(1000,1350): dg.line([(0,y_),(400,y_)],fill=(10,12,30,int(200*(y_-1000)/350)))
ga=g.getchannel("A"); top=Image.new("L",(1,1350)); [top.putpixel((0,i),0 if i<150 else min(255,int((i-150)*255/90))) for i in range(1350)]
ga=Image.composite(ga,Image.new("L",ga.size,0),top.resize(ga.size)); g.putalpha(ga)
im=Image.alpha_composite(im,g)
CX=790
y=pc(im,CX,300,"OLHA O SININHO!!",mont(40,"Black"),YEL,NAVY)
y=tc(im,CX,y+24,"VEM LIVE E PROMO",mont(34,"Black"),WHITE)
y=tc(im,CX,y+10,"POR AÍ!",mont(34,"Black"),WHITE)
y=tc(im,CX,y+50,"LIVE DE",anton(140),WHITE)
y=tc(im,CX,y+28,"INVERNO",anton(170),MAG,stroke=5,sc=WHITE)
y=pc(im,CX,y+50,"09/12 · MEIO-DIA",mont(48,"Black"),NAVY,WHITE)
y=tc(im,CX,y+34,"AO VIVO NO",mont(32,"Bold"),WHITE)
tc(im,CX,y+12,"TIKTOK + INSTAGRAM",mont(32,"Bold"),WHITE)
im.convert("RGB").save(f"{OUT}/capa-video-1-live-inverno-4x5.jpg",quality=93)
# capa 2 4:5
im=base(f2).crop((0,60,1080,1410)); im=grad(im,0,220,130,0); im=grad(im,640,1350,0,225)
y=pill(im,740,"OLHA O SININHO!!",mont(46,"Black"),YEL,NAVY,padx=36,pady=18)
im=text_c(im,y+16,"VEM LIVE E PROMO POR AÍ!",mont(40,"Black"),WHITE); y+=72
f=anton(132); im=text_c(im,y+10,"COLCHA ILLUSION",f,WHITE)
d=ImageDraw.Draw(im); w1=d.textlength("COLCHA ",font=f); wt=d.textlength("COLCHA ILLUSION",font=f)
d.text(((1080-wt)/2+w1,y+10),"ILLUSION",font=f,fill=WHITE,stroke_width=5,stroke_fill=MAG)
im=text_c(im,y+200,"DESENHO 3D",mont(38,"Black"),YEL)
pill(im,y+270,"PROMOÇÃO ATÉ 11/12",mont(52,"Black"),NAVY,WHITE,padx=38,pady=18)
cx,cy,R=860,430,160
sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([cx-R+8,cy-R+12,cx+R+8,cy+R+12],fill=(0,0,0,150))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d=ImageDraw.Draw(im)
d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=MAG,outline=WHITE,width=7)
for txt,ff,dy in [("QUEEN",mont(38,"Black"),-98),("R$",mont(42,"Black"),-50),("57,62",anton(110),-8)]:
    l,t,r,b=d.textbbox((0,0),txt,font=ff); d.text((cx-(r-l)/2-l,cy+dy-t),txt,font=ff,fill=WHITE)
im.convert("RGB").save(f"{OUT}/capa-video-2-colcha-illusion-4x5.jpg",quality=93)

"""Capas do vídeo da Helen (9:16 e 4:5). uso: python3 make_capa_helen.py frame.png fontes saida_dir"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
fr,FD,OUT=sys.argv[1:4]
NAVY=(24,52,128,255); MAG=(229,25,126,255); WHITE=(255,255,255,255); YEL=(255,214,0,255); GOLD=(255,200,80)
def anton(s): return ImageFont.truetype(f"{FD}/Anton-Regular.ttf.ttf",s)
def mont(s,w="Black"):
    f=ImageFont.truetype(f"{FD}/Montserrat.ttf",s); f.set_variation_by_name(w); return f
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def emoji(ch,size):
    im=Image.new("RGBA",(160,160)); ImageDraw.Draw(im).text((10,10),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
def shadowed(im,blur=12,off=(0,10),alpha=160):
    pad=34; base=Image.new("RGBA",(im.width+2*pad,im.height+2*pad)); sh=Image.new("RGBA",base.size)
    sh.paste((0,0,0,255),(pad+off[0],pad+off[1]),im.getchannel("A").point(lambda v:v*alpha//255))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(im,(pad,pad)); return base
def text_img(txt,font,fill,stroke=0,sc=(0,0,0,255)):
    d=ImageDraw.Draw(Image.new("RGBA",(1,1))); l,t,r,b=d.textbbox((0,0),txt,font=font,stroke_width=stroke)
    im=Image.new("RGBA",(r-l,b-t)); ImageDraw.Draw(im).text((-l,-t),txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc); return im
def pill(txt,font,bg,fg,padx=40,pady=20):
    d=ImageDraw.Draw(Image.new("RGBA",(1,1))); l,t,r,b=d.textbbox((0,0),txt,font=font)
    im=Image.new("RGBA",(r-l+2*padx,b-t+2*pady)); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([0,0,im.width-1,im.height-1],im.height//2,fill=bg); dr.text((padx-l,pady-t),txt,font=font,fill=fg); return im
def stack(items,gap=14):
    w=max(i.width for i in items); h=sum(i.height for i in items)+gap*(len(items)-1); im=Image.new("RGBA",(w,h)); y=0
    for i in items: im.alpha_composite(i,((w-i.width)//2,y)); y+=i.height+gap
    return im
def row(items,gap=16):
    w=sum(i.width for i in items)+gap*(len(items)-1); h=max(i.height for i in items); im=Image.new("RGBA",(w,h)); x=0
    for i in items: im.alpha_composite(i,(x,(h-i.height)//2)); x+=i.width+gap
    return im
def card(inner,pad=34):
    im=Image.new("RGBA",(inner.width+2*pad,inner.height+2*pad)); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([0,0,im.width-1,im.height-1],34,fill=NAVY,outline=YEL,width=6); im.alpha_composite(inner,(pad,pad)); return im
def grad(im,y0,y1,a0,a1):
    g=Image.new("RGBA",im.size); d=ImageDraw.Draw(g)
    for y in range(y0,y1): d.line([(0,y),(im.width,y)],fill=(10,12,30,int(a0+(a1-a0)*(y-y0)/max(1,y1-y0))))
    return Image.alpha_composite(im,g)
def sparkles(im,n,y0,y1,seed=3):
    random.seed(seed); sp=Image.new("RGBA",(41,41)); ds=ImageDraw.Draw(sp)
    for rr,a in [(20,40),(12,90),(6,200),(3,255)]: ds.ellipse([20-rr,20-rr,20+rr,20+rr],fill=GOLD+(a,))
    sp=sp.filter(ImageFilter.GaussianBlur(1.2))
    for _ in range(n):
        s=random.randint(10,38); x=random.randint(0,im.width); y=random.randint(y0,y1)
        im.alpha_composite(sp.resize((s,s)),(x-s//2,y-s//2))
    return im
def place(im,el,cx,cy): im.alpha_composite(el,(int(cx-el.width/2),int(cy-el.height/2)))
src=Image.open(fr).convert("RGB"); src=ImageEnhance.Contrast(src).enhance(1.05); src=ImageEnhance.Color(src).enhance(1.08); src=src.convert("RGBA")
def build(H):
    im=src.crop((0,0,1080,H)) if H<1920 else src.copy()
    sc=H/1920
    im=grad(im,0,int(260*sc),150,0); im=grad(im,int(H*0.50),H,0,235)
    im=sparkles(im,45,0,H)
    top=shadowed(row([pill("RECADINHO DE FIM DE ANO",mont(int(44 if H==1920 else 38)),YEL,NAVY),emoji("🎉",int(90 if H==1920 else 76))],10))
    place(im,top,540,int(160*sc) if H==1920 else 110)
    title=shadowed(stack([text_img("ENTRAMOS EM",mont(56 if H==1920 else 46),WHITE),
                          text_img("RECESSO!",anton(230 if H==1920 else 180),MAG,7,(255,255,255,255))],6))
    dates=shadowed(card(row([stack([text_img("FECHADOS",mont(38 if H==1920 else 32),YEL),text_img("18/12",anton(130 if H==1920 else 104),WHITE)],6),
                             text_img("→",mont(80 if H==1920 else 64),YEL),
                             stack([text_img("VOLTAMOS",mont(38 if H==1920 else 32),YEL),text_img("11/01",anton(130 if H==1920 else 104),MAG,4,(255,255,255,255))],6)],34)))
    natal=shadowed(row([emoji("🎄",80 if H==1920 else 64),text_img("FELIZ NATAL!",anton(96 if H==1920 else 76),YEL,4),emoji("✨",70 if H==1920 else 56)],14))
    if H==1920: place(im,title,540,1170); place(im,dates,540,1450); place(im,natal,540,1680)
    else:       place(im,title,540,870);  place(im,dates,540,1095); place(im,natal,540,1262)
    return im.convert("RGB")
build(1920).save(f"{OUT}/capa-helen-recesso.jpg",quality=93)
build(1350).save(f"{OUT}/capa-helen-recesso-4x5.jpg",quality=93)

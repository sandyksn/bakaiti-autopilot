import os, subprocess, wave, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,SR=1080,1920,30,48000
P=os.environ.get('FONT','/usr/share/fonts/truetype/freefont/FreeSansBold.ttf')
def F(s): return ImageFont.truetype(P,int(s),layout_engine=ImageFont.Layout.RAQM)
def grad(a,b):
    y=np.linspace(0,1,H)[:,None]
    return Image.fromarray(np.repeat((np.array(a)*(1-y)+np.array(b)*y)[:,None,:],W,1).astype(np.uint8))
def lines(d,t,f,mw):
    out=['']
    for w in t.split():
        c=(out[-1]+' '+w).strip()
        if out[-1] and d.textlength(c,font=f)>mw: out.append(w)
        else: out[-1]=c
    return out
def text(d,t,y,s,col=(255,255,255),mw=880,stroke=6,x=540):
    f=F(s)
    for l in lines(d,t,f,mw):
        d.text((x,y),l,font=f,anchor='mm',fill=col,stroke_width=stroke,stroke_fill=(0,0,0)); y+=s*1.3
def words(d,t,p,y,s=70):
    ws=t.split(); n=int(min(1,p)*len(ws)+.999); text(d,' '.join(ws[:n]),y,s)
YEL=(255,221,40)
rng=random.Random(3); STARS=[(rng.randrange(W),rng.randrange(H),rng.choice([1,2,3])) for _ in range(220)]
BG={'sun':grad((3,5,25),(25,10,50)),'venus':grad((60,20,5),(20,5,30)),'fish':grad((0,90,130),(0,20,60)),'chat':grad((250,240,225),(235,215,190))}

def sun(i,lt,d_,t,im,d,sc):
    for x,y,r in STARS: d.ellipse([x-r,y-r,x+r,y+r],fill=(200,200,230))
    d.ellipse([-190,650,290,1130],fill=(255,190,30)); d.ellipse([850,830,990,970],fill=(50,130,240))
    if i in(1,2):
        p=min(1,lt/d_) if i==1 else 1
        x=290+560*p; d.line([290,900,x,900],fill=YEL,width=8); d.ellipse([x-22,878,x+22,922],fill=(255,255,200))
        s=int(500*p); text(d,f'{s//60}:{s%60:02d}',720,130,YEL)
    text(d,sc[1],400,120 if len(sc[1])<10 else 86,YEL); words(d,sc[2],lt/(d_*.55),1220)
def venus(i,lt,d_,t,im,d,sc):
    for x,y,r in STARS[:90]: d.ellipse([x-r,y-r,x+r,y+r],fill=(220,190,170))
    text(d,sc[1],340,100,YEL)
    if i in(0,1,2):
        for k,o in enumerate(['A) Mars','B) Venus','C) Jupiter']):
            y=620+k*170; win=(i==2 and k==1)
            d.rounded_rectangle([150,y,930,y+135],35,fill=(30,160,80) if win else (70,40,60),outline=(255,255,255),width=4)
            text(d,o,y+68,66,stroke=3)
        if i==1: text(d,str(max(1,3-int(lt))),1180,150,YEL); return
    else:
        d.ellipse([290,560,790,1060],fill=(225,160,80))
        for k in range(5):
            y=620+k*90; o=60*math.sin(t*.7+k); d.arc([330+o,y,750+o,y+80],10,170,fill=(250,205,130),width=14)
    words(d,sc[2],lt/(d_*.55),1300 if i<3 else 1220)
def fishdraw(d,x,y,dirn,s):
    d.ellipse([x-110*s,y-65*s,x+110*s,y+65*s],fill=(255,140,30))
    tx=x-dirn*100*s; d.polygon([(tx,y),(tx-dirn*90*s,y-70*s),(tx-dirn*90*s,y+70*s)],fill=(255,110,20))
    ex=x+dirn*60*s; d.ellipse([ex-18*s,y-30*s,ex+18*s,y+6*s],fill='white'); d.ellipse([ex-8*s,y-20*s,ex+8*s,y-4*s],fill='black')
def fish(i,lt,d_,t,im,d,sc):
    for k in range(40):
        x,y,r=STARS[k]; yy=(y-70*t)%H; d.ellipse([x,yy,x+r*7,yy+r*7],outline=(150,220,240),width=2)
    dirn=1 if math.cos(t*.9)>0 else -1
    fishdraw(d,540+270*math.sin(t*.9),850+40*math.sin(t*2.3),dirn,1.8)
    text(d,sc[1],420,110,YEL)
    if i==1 and lt>.3:
        d.rounded_rectangle([250,960,830,1100],20,outline=(255,50,50),width=14); text(d,'MYTH!',1030,110,(255,70,70))
    words(d,sc[2],lt/(d_*.55),1250)
CHAT=[('L','Utho! 8 baj gaye!'),('R','Mummy bas 5 minute'),('L','5 minute pehle bhi yahi bola tha'),('R','Wo wale 5 minute alag the'),('L','Theek hai. Phone ka charger nikaal rahi hoon'),('R','UTH GAYA. Good morning. Jai Hind.')]
def chat(i,lt,d_,t,im,d,sc):
    d.rectangle([0,0,W,300],fill=(40,70,110)); text(d,'Subah ka yudh',210,70)
    f=F(52); blocks=[]
    for k,(side,msg) in enumerate(CHAT[:i+1]):
        ls=lines(d,msg,f,620); blocks.append((side,ls,len(ls)*66+50))
    y=380
    for k,(side,ls,h) in enumerate(blocks):
        bw=max(d.textlength(l,font=f) for l in ls)+70
        x=70 if side=='L' else 960-bw
        dy=max(0,1-lt/.2)*60 if k==i else 0
        d.rounded_rectangle([x,y+dy,x+bw,y+h+dy],35,fill=(255,255,255) if side=='L' else (200,240,190),outline=(120,110,100),width=3)
        d.text((x+35,y+10+dy),'Mummy' if side=='L' else 'Beta',font=F(28),fill=(150,80,40))
        for j,l in enumerate(ls): d.text((x+35,y+42+j*66+dy),l,font=f,fill=(20,20,20))
        y+=h+28
    if i==5 and lt>1: text(d,'Relatable? Tag karo',1620,66,YEL)


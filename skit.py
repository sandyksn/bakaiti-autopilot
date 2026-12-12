"""Two original cartoon characters who argue; mouths follow the voice."""
import math, random
from scenes import *

def _eyes(d,x,y,mood,t):
    blink=(t%3.1)<0.12
    for s in(-1,1):
        ex=x+s*62; r=54 if mood=='shock' else 42
        if blink and mood!='shock': d.line([ex-r,y,ex+r,y],fill='black',width=10); continue
        if mood=='cry':
            d.arc([ex-r,y-10,ex+r,y+50],180,360,fill='black',width=10)
            ty=y+40+(t*260+s*40)%150; d.ellipse([ex-13,ty,ex+13,ty+38],fill=(80,170,255),outline='black',width=3); continue
        d.ellipse([ex-r,y-r,ex+r,y+r],fill='white',outline='black',width=6)
        p=10 if mood=='shock' else 18
        d.ellipse([ex-p-s*6,y-p,ex+p-s*6,y+p],fill='black')
        if mood=='angry': d.line([ex-s*52,y-38,ex+s*52,y-92],fill='black',width=16)
        if mood=='smug':
            d.rectangle([ex-r,y-r-4,ex+r,y-8],fill=(235,235,235)); d.line([ex-r,y-8,ex+r,y-8],fill='black',width=8)

def _mouth(d,x,y,open_,mood):
    if open_>0.08:
        h=18+95*open_; w=62 if mood!='shock' else 48
        d.ellipse([x-w,y-h/3,x+w,y+h],fill=(90,10,20),outline='black',width=8)
        d.ellipse([x-w*.55,y+h*.5,x+w*.55,y+h*.93],fill=(235,90,110))
    elif mood in('cry','angry'): d.arc([x-60,y,x+60,y+70],200,340,fill='black',width=12)
    else: d.arc([x-60,y-50,x+60,y+30],20,160,fill='black',width=12)

def _body(d,kind,x,y,t):
    if kind=='alarm':
        for s in(-1,1):
            d.ellipse([x+s*150-80,y-290,x+s*150+80,y-140],fill=(240,190,40),outline='black',width=8)
            d.line([x+s*120,y+180,x+s*180,y+290],fill='black',width=28)
        d.ellipse([x-230,y-230,x+230,y+230],fill=(225,60,60),outline='black',width=10)
        d.ellipse([x-180,y-180,x+180,y+180],fill=(255,248,230))
    elif kind=='blanket':
        d.rounded_rectangle([x-220,y-230,x+220,y+270],110,fill=(90,120,220),outline='black',width=10)
        for k in range(-1,2): d.line([x+k*120,y+120,x+k*120,y+250],fill=(160,190,255),width=14)
        d.rounded_rectangle([x-175,y-150,x+175,y+110],90,fill=(255,224,190))
    elif kind=='phone':
        d.rounded_rectangle([x-190,y-290,x+190,y+300],60,fill=(35,35,45),outline='black',width=10)
        d.rounded_rectangle([x-165,y-240,x+165,y+250],30,fill=(215,240,255))
        d.rectangle([x-80,y+180,x+80,y+225],outline='black',width=6); d.rectangle([x-74,y+186,x-62,y+219],fill=(230,40,40))
    elif kind=='charger':
        for s in(-1,1): d.rectangle([x+s*70-22,y-300,x+s*70+22,y-190],fill=(190,190,200),outline='black',width=8)
        d.rounded_rectangle([x-200,y-210,x+200,y+220],60,fill=(250,250,250),outline='black',width=10)
        d.line([(x,y+220),(x+30,y+290),(x-60,y+340),(x+20,y+390)],fill=(250,250,250),width=30)
    elif kind=='brain':
        for dx,dy,r in[(-130,-90,120),(30,-140,135),(150,-40,115),(-160,60,110),(0,40,190),(140,100,110)]:
            d.ellipse([x+dx-r,y+dy-r,x+dx+r,y+dy+r],fill=(245,140,170),outline=(150,50,90),width=8)
        d.ellipse([x-195,y-150,x+195,y+185],fill=(245,140,170))
    else:  # student
        d.rounded_rectangle([x-170,y+160,x+170,y+400],80,fill=(70,170,110),outline='black',width=10)
        d.ellipse([x-210,y-220,x+210,y+200],fill=(222,170,125),outline='black',width=10)
        d.pieslice([x-215,y-245,x+215,y+90],180,360,fill=(30,20,20))

BACK={'night':grad((25,20,70),(90,50,120)),'room':grad((255,205,120),(235,120,90)),'study':grad((30,90,100),(12,35,55))}

def draw(v,i,lt,dur,t,mouth):
    s=v['scenes'][i]; cap,who,mood=s[1],s[4],s[5]
    im=BACK[v['bg']].copy(); d=ImageDraw.Draw(im)
    for k in range(9):
        r=random.Random(k); x=r.randrange(W); y=(r.randrange(H)+t*25)%H; d.ellipse([x-18,y-18,x+18,y+18],outline=(255,255,255),width=2)
    text(d,v['title'],230,78,YEL)
    d.rounded_rectangle([80,1240,1000,1330],30,fill=(0,0,0))
    text(d,v['names'][who],1285,54,YEL,stroke=2)
    text(d,cap,1420,68,mw=900)
    for side in(0,1):
        talking=side==who; x=290 if side==0 else 790; y=840
        if talking:
            y-=int(28*mouth)+int(60*max(0,1-lt/.25))
            if mood=='angry': x+=int(9*math.sin(t*55))
        else: y+=int(8*math.sin(t*2+side))
        _body(d,v['chars'][side],x,y,t)
        m=mood if talking else s[6]
        fy=y-40
        _eyes(d,x,fy,m,t+side); _mouth(d,x,fy+95,mouth if talking else 0,m)
    if mood=='shock' and lt<.5:
        for k in range(12):
            a=k*math.pi/6; cx=290 if who==0 else 790
            d.line([cx+320*math.cos(a),800+320*math.sin(a),cx+390*math.cos(a),800+390*math.sin(a)],fill=YEL,width=14)
    z=1+(0.07 if mood in('shock','angry') else 0.025)*min(1,lt/.3)
    im=im.resize((int(W*z),int(H*z)),Image.BILINEAR)
    cx=int((im.width-W)*(0.3 if who==0 else 0.7)); cy=(im.height-H)//2
    return im.crop((cx,cy,cx+W,cy+H))

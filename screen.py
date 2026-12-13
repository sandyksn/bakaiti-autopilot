"""Dark 'live screen' explainer: header badge, one app-style card, highlighted captions."""
from scenes import *

CORAL=(217,119,87); GREEN=(55,205,120); GREY=(150,150,160); CARD=(26,26,32)
_base=Image.new('RGB',(W,H),(11,11,15))
_d=ImageDraw.Draw(_base)
for x in range(0,W,54): _d.line([x,0,x,H],fill=(20,20,26))
for y in range(0,H,54): _d.line([0,y,W,y],fill=(20,20,26))

def t_(d,x,y,s,size,col=(245,245,245),anchor='lm'): d.text((x,y),s,font=F(size),fill=col,anchor=anchor)

def caption(d,cap,p):
    f=F(58); ws=cap.split(); shown=int(min(1,p)*len(ws)+.999); y=1420; n=0
    for line in lines(d,cap,f,860):
        x=540-d.textlength(line,font=f)/2
        for w in line.split():
            n+=1
            if n<=shown:
                hot=sum(c.isupper() for c in w)>1
                d.text((x,y),w,font=f,anchor='lm',fill=YEL if hot else (255,255,255),stroke_width=4,stroke_fill=(0,0,0))
            x+=d.textlength(w+' ',font=f)
        y+=82

def draw(v,i,lt,dur,t,total):
    kind,data,cap=v['scenes'][i][:3]
    im=_base.copy(); d=ImageDraw.Draw(im)
    d.rounded_rectangle([60,110,230,175],14,outline=(230,60,60),width=4)
    d.ellipse([82,132,104,154],fill=(230,60,60) if int(t*2)%2 else (120,30,30)); t_(d,120,143,'LIVE',34)
    t_(d,260,143,f'REC 00:{int(t):02d}',30,GREY)
    d.rounded_rectangle([790,110,1020,175],14,outline=CORAL,width=4); t_(d,905,143,v['badge'],32,CORAL,'mm')
    rise=int(60*max(0,1-lt/.25))
    if kind=='title':
        t_(d,540,520+rise,data[0],100,GREY,'mm'); t_(d,540,660+rise,data[1],170,anchor='mm')
        d.rounded_rectangle([200,800+rise,880,970+rise],40,fill=(215,40,40)); t_(d,540,885+rise,data[2],84,anchor='mm')
    elif kind=='cta':
        t_(d,540,500,'PART',90,GREY,'mm'); t_(d,540,720+rise,data[0],330,CORAL,'mm')
        t_(d,540,940,data[1],64,anchor='mm')
        s=1+.05*math.sin(t*7); d.rounded_rectangle([540-260*s,1100-65*s,540+260*s,1100+65*s],60,fill=CORAL); t_(d,540,1100,'FOLLOW',70,(20,20,20),'mm')
    else:
        d.rounded_rectangle([70,300+rise,1010,1260+rise],36,fill=CARD,outline=(55,55,66),width=3)
        for k,c in enumerate([(255,95,87),(255,189,46),(40,200,64)]): d.ellipse([105+k*42,335+rise,129+k*42,359+rise],fill=c)
        t_(d,260,347+rise,data['head'],36,GREY)
        rows=data['rows']
        for k,(label,value,ok) in enumerate(rows):
            a=lt-.25-k*min(.55,dur/(len(rows)+2))
            if a<0: continue
            y=420+k*200+rise+int(40*max(0,1-a/.2)); col=GREEN if ok else (235,90,80)
            d.rounded_rectangle([105,y,975,y+170],24,fill=(36,36,44),outline=col if a<.6 else (60,60,72),width=4)
            t_(d,140,y+55,label,48); t_(d,140,y+120,value,34,GREY)
            d.ellipse([875,y+50,945,y+120],fill=col)
            if ok: d.line([(892,y+86),(906,y+100),(930,y+70)],fill=(10,30,15),width=9)
            else:
                d.line([(895,y+70),(925,y+100)],fill=(40,5,5),width=9); d.line([(925,y+70),(895,y+100)],fill=(40,5,5),width=9)
    caption(d,cap,lt/(dur*.7))
    d.rectangle([0,1895,int(W*min(1,t/total)),1910],fill=CORAL)
    return im

"""Animated 'AI team' diagram: moving camera, glow beams, step panels, word-by-word captions."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scenes import W, H, F

font=lru_cache(maxsize=None)(lambda s: F(max(8,s)))
ORANGE=(232,112,72); COLS=[(70,160,255),(250,190,50),(160,120,255),(245,80,150),(50,210,140),(240,75,90)]
ANG=[math.radians(a) for a in(-90,-30,30,90,150,210)]
def pol(r,a): return (r*math.cos(a), r*math.sin(a))
NODES=[pol(390,a) for a in ANG]; PANELS=[pol(850,a) for a in ANG]
def ease(p): p=max(0,min(1,p)); return p*p*(3-2*p)
def back(p): p=max(0,min(1,p))-1; return 1+p*p*(2.7*p+1.7)

_g=Image.radial_gradient('L').point(lambda v:max(0,int((1-v/128)*255)) if v<128 else 0)
def glow(im,x,y,r,col,a):
    r=int(r)
    if r<4 or x+r<0 or y+r<0 or x-r>W or y-r>H: return
    m=_g.resize((2*r,2*r)).point(lambda v:int(v*a))
    im.paste(Image.new('RGB',(2*r,2*r),col),(int(x-r),int(y-r)),m)

def icon(d,k,x,y,s,col):
    w=max(2,int(s*.11))
    if k==0: d.ellipse([x-s*.45,y-s*.45,x+s*.2,y+s*.2],outline=col,width=w); d.line([x+s*.12,y+s*.12,x+s*.48,y+s*.48],fill=col,width=w)
    elif k==1:
        d.rounded_rectangle([x-s*.34,y-s*.45,x+s*.34,y+s*.45],s*.08,outline=col,width=w)
        for j in(-.2,0,.2): d.line([x-s*.18,y+s*j,x+s*.18,y+s*j],fill=col,width=w)
    elif k==2:
        d.rounded_rectangle([x-s*.17,y-s*.48,x+s*.17,y+s*.1],s*.17,outline=col,width=w)
        d.arc([x-s*.34,y-s*.28,x+s*.34,y+s*.3],0,180,fill=col,width=w); d.line([x,y+s*.3,x,y+s*.48],fill=col,width=w)
    elif k==3:
        d.rounded_rectangle([x-s*.48,y-s*.3,x+s*.18,y+s*.3],s*.08,outline=col,width=w)
        d.polygon([(x+s*.2,y),(x+s*.5,y-s*.26),(x+s*.5,y+s*.26)],outline=col,width=w)
    elif k==4:
        d.line([(x-s*.42,y),(x-s*.1,y+s*.32),(x+s*.45,y-s*.34)],fill=col,width=int(w*1.6),joint='curve')
    else:
        d.line([x,y-s*.45,x,y+s*.2],fill=col,width=w)
        d.line([(x-s*.28,y-s*.17),(x,y-s*.45),(x+s*.28,y-s*.17)],fill=col,width=w,joint='curve')
        d.line([(x-s*.45,y+s*.18),(x-s*.45,y+s*.45),(x+s*.45,y+s*.45),(x+s*.45,y+s*.18)],fill=col,width=w)

def shot(focus):
    if focus=='hub': return (0,0,1.75)
    if focus=='team': return (0,0,1.0)
    if focus=='all': return (0,0,.5)
    a=ANG[focus]; x,y=pol(660,a); return (x,y,1.07)

def draw(v,i,lt,dur,t,total):
    focus,pill=v['scenes'][i][:2]
    prev=shot(v['scenes'][i-1][0]) if i else (0,0,2.3)
    p=ease(lt/.6); cur=shot(focus)
    cx,cy,z=[a+(b-a)*p for a,b in zip(prev,cur)]
    z*=1+.04*lt/dur
    P=lambda x,y:(540+(x-cx)*z, 900+(y-cy)*z)
    im=Image.new('RGB',(W,H),(10,11,16))
    # coloured beams
    if i:
        lay=Image.new('RGB',(270,480)); d=ImageDraw.Draw(lay); hx,hy=P(0,0)
        for k,a in enumerate(ANG):
            f=.34 if focus==k else (.10 if isinstance(focus,int) else .2)
            pts=[(hx/4,hy/4)]+[((hx+2600*z*math.cos(a+s))/4,(hy+2600*z*math.sin(a+s))/4) for s in(-.3,.3)]
            d.polygon(pts,fill=tuple(int(c*f) for c in COLS[k]))
        im=ImageChops.add(im,lay.filter(ImageFilter.GaussianBlur(7)).resize((W,H),Image.BILINEAR))
    d=ImageDraw.Draw(im)
    gs=70*z
    for gx in range(int((540-cx*z)%gs),W,max(20,int(gs))):
        for gy in range(int((900-cy*z)%gs),H,max(20,int(gs))): d.ellipse([gx-2,gy-2,gx+2,gy+2],fill=(48,50,62))
    hx,hy=P(0,0)
    glow(im,hx,hy,420*z,ORANGE,.55)
    d=ImageDraw.Draw(im)
    for r,ww in((215,4),(285,2)):
        for k in range(48):
            a=k*7.5+t*(14 if r==215 else -9)
            d.arc([hx-r*z,hy-r*z,hx+r*z,hy+r*z],a,a+4,fill=(170,100,80),width=max(2,int(ww*z)))
    for k in range(3):
        ox,oy=P(*pol(285,t*(.8+.2*k)+k*2.1)); d.ellipse([ox-9*z,oy-9*z,ox+9*z,oy+9*z],fill=(255,160,130))
    shown=0 if i==0 else 6
    for k in range(shown):
        born=back((lt-.12*k)/.4) if i==1 else 1
        if born<=0: continue
        col=COLS[k]; nx,ny=P(*NODES[k]); dim=isinstance(focus,int) and focus!=k
        c=tuple(int(x*.4) for x in col) if dim else col
        ax,ay=P(*pol(150,ANG[k])); d.line([ax,ay,nx,ny],fill=c,width=max(2,int(6*z)))
        q=(t*.9+k*.17)%1; qx,qy=ax+(nx-ax)*q,ay+(ny-ay)*q; d.ellipse([qx-8*z,qy-8*z,qx+8*z,qy+8*z],fill=(255,255,255) if not dim else c)
        mx,my=P(*pol(240,ANG[k])); r=28*z
        d.ellipse([mx-r,my-r,mx+r,my+r],fill=(20,20,28),outline=c,width=max(2,int(4*z))); d.text((mx,my),str(k+1),font=font(int(30*z)),fill=c,anchor='mm')
        if focus==k: glow(im,nx,ny,(190+15*math.sin(t*6))*z,col,.6); d=ImageDraw.Draw(im)
        s=78*z*born
        d.rounded_rectangle([nx-s,ny-s,nx+s,ny+s],s*.32,fill=(22,23,33),outline=c,width=max(2,int(6*z)))
        icon(d,k,nx,ny,s*1.1,c)
        name=v['names'][k]; f=font(int(34*z)); tw=d.textlength(name,font=f)/2+14*z; ly=ny+s+34*z
        d.rounded_rectangle([nx-tw,ly-24*z,nx+tw,ly+24*z],12*z,fill=(8,8,12))
        d.text((nx,ly),name,font=f,fill=(110,110,120) if dim else (255,255,255),anchor='mm')
    # step panels
    for k in range(shown):
        if not (focus=='all' or focus==k): continue
        col=COLS[k]; a=(lt-.45) if focus==k else (lt-.1*k)
        if a<0: continue
        head,rows=v['panels'][k]; gx,gy=PANELS[k]
        x0,y0=P(gx-300,gy-200); x1,y1=P(gx+300,gy+200)
        nx,ny=P(*NODES[k]); px,py=P(gx,gy); d.line([nx+(px-nx)*.22,ny+(py-ny)*.22,px,py],fill=col,width=max(2,int(4*z)))
        lift=(1-back(a/.35))*90*z; y0+=lift; y1+=lift
        glow(im,(x0+x1)/2,(y0+y1)/2,430*z,col,.28); d=ImageDraw.Draw(im)
        d.rounded_rectangle([x0,y0,x1,y1],28*z,fill=(17,19,29),outline=col,width=max(2,int(5*z)))
        d.text((x0+34*z,y0+46*z),head,font=font(int(38*z)),fill=col,anchor='lm')
        d.line([x0,y0+88*z,x1,y0+88*z],fill=col,width=max(1,int(2*z)))
        for j,(label,tag) in enumerate(rows):
            b=a-.3-j*.38
            if b<0: continue
            ry=y0+(112+92*j)*z; off=(1-ease(b/.25))*70*z
            d.rounded_rectangle([x0+24*z+off,ry,x1-24*z+off,ry+76*z],16*z,fill=(36,39,54))
            d.text((x0+48*z+off,ry+38*z),label,font=font(int(33*z)),fill=(255,255,255),anchor='lm')
            d.text((x1-48*z+off,ry+38*z),tag,font=font(int(30*z)),fill=col,anchor='rm')
    # hub on top
    r=145*z*(1+.025*math.sin(t*4))
    d.ellipse([hx-r,hy-r,hx+r,hy+r],fill=ORANGE); d.ellipse([hx-r*.9,hy-r*.95,hx+r*.82,hy+r*.7],fill=(238,128,90))
    s=r*.36; iy=hy-r*.2
    d.rounded_rectangle([hx-s,iy-s,hx+s,iy+s],s*.35,fill=(255,255,255))
    for k in range(8):
        a=k*math.pi/4+t*.7; d.line([hx,iy,hx+s*.68*math.cos(a),iy+s*.68*math.sin(a)],fill=ORANGE,width=max(3,int(s*.16)))
    d.text((hx,hy+r*.5),v['hub'],font=font(int(r*.27)),fill=(255,255,255),anchor='mm')
    # fixed header
    shade=Image.new('L',(1,360)); shade.putdata([int(255*min(1,(360-y)/110)) for y in range(360)])
    im.paste(Image.new('RGB',(W,360),(8,9,13)),(0,0),shade.resize((W,360))); d=ImageDraw.Draw(im)
    for n,line in enumerate(v['title']): d.text((540,120+n*78),line,font=font(70),fill=(255,255,255),anchor='mm')
    col=COLS[focus] if isinstance(focus,int) else ORANGE
    tw=d.textlength(pill,font=font(36))/2+60
    d.rounded_rectangle([540-tw,262,540+tw,330],34,fill=(16,16,22),outline=col,width=4)
    d.ellipse([540-tw+22,288,540-tw+38,304],fill=col); d.text((552,296),pill,font=font(36),fill=(255,255,255),anchor='mm')
    # three words at a time, spoken word highlighted
    ws=v['scenes'][i][2].split(); lens=[len(w)+1 for w in ws]
    pos=max(0,min(.999,(lt-.15)/max(.5,dur-.6)))*sum(lens); n=0; acc=0
    for n,l in enumerate(lens):
        acc+=l
        if acc>pos: break
    grp=ws[n//3*3:n//3*3+3]; size=66; f=font(size)
    while d.textlength(' '.join(grp),font=f)>900: size-=4; f=font(size)
    tw=d.textlength(' '.join(grp),font=f); x=540-tw/2; y=1505
    d.rounded_rectangle([x-34,y-60,x+tw+34,y+60],26,fill=(255,255,255))
    for j,w in enumerate(grp):
        g=n//3*3+j; d.text((x,y),w,font=f,anchor='lm',fill=(214,84,46) if g==n else ((25,25,30) if g<n else (170,170,178)))
        x+=d.textlength(w+' ',font=f)
    if i==len(v['scenes'])-1 and lt>.5:
        s=back((lt-.5)/.4)*(1+.04*math.sin(t*8))
        d.rounded_rectangle([540-280*s,1385-52*s,540+280*s,1385+52*s],58,fill=ORANGE); d.text((540,1385),'+ Follow for more',font=font(int(52*max(.2,s))),fill=(255,255,255),anchor='mm')
    return im

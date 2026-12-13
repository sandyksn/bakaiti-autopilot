"""Render videos/<name>.json to out/<name>.mp4 with a Kokoro Hindi voiceover."""
import json, sys, subprocess, wave, numpy as np
from scipy.signal import resample_poly
from kokoro import KPipeline
from scenes import *
import skit, screen, flow

STYLES={'sun':(sun,'sun'),'venus':(venus,'venus'),'fish':(fish,'fish'),'chat':(chat,'chat')}
tts=KPipeline(lang_code='h',repo_id='hexgrad/Kokoro-82M')

def speak(text,voice,speed=1.0):
    if not text: return np.zeros(0)
    a=np.concatenate([np.asarray(r.audio) for r in tts(text,voice=voice,speed=speed)])
    return resample_poly(a,2,1)  # 24 kHz -> 48 kHz

def sfx(kind):
    t=np.arange(int(SR*.6))/SR
    if kind=='ring': return .12*np.sign(np.sin(2*np.pi*1400*t))*(np.sin(2*np.pi*18*t)>0)
    if kind=='boing': return .22*np.sin(2*np.pi*(180*t+60*np.sin(2*np.pi*7*t)/7+200*t*t))*np.exp(-t*5)
    if kind=='ding': return .2*(np.sin(2*np.pi*1320*t)+np.sin(2*np.pi*1980*t))*np.exp(-t*7)
    return .2*np.sin(2*np.pi*(330*t-170*t*t))*np.minimum(1,(.6-t)*8)  # fail

def render(path):
    v=json.load(open(path,encoding='utf-8')); name=v['name']; comic=v['style']=='skit'; app=v['style'] in ('screen','flow'); ui={'screen':screen,'flow':flow}.get(v['style']); fn,bg=(None,None) if comic or app else STYLES[v['style']]
    voices=[speak(s[3],s[4],0.95) if app else speak(s[2],s[3]) for s in v['scenes']]
    if comic:  # shift pitch so each character sounds different
        voices=[resample_poly(a,100,int(100*v['pitch'][s[4]])) for a,s in zip(voices,v['scenes'])]
    frames=[int(round((max(1.2,len(a)/SR+0.2) if app else max(1.6 if comic else 2.0,len(a)/SR+(0.55 if comic else 0.45)))*FPS)) for a in voices]
    total=sum(frames)/FPS
    if not 5<=total<=75: raise SystemExit(f'{name}: bad length {total:.1f}s')
    n=int(total*SR); mix=np.zeros(n); t=np.arange(n)/SR
    base,step,pat=v['tune']; k_=np.arange(int(SR*.3))/SR
    for k,at in enumerate(np.arange(0,total,step)):
        note=.04*np.sin(2*np.pi*base*pat[k%len(pat)]*k_)*np.exp(-k_*9)
        i=int(at*SR); e=min(n,i+len(note)); mix[i:e]+=note[:e-i]
    at=0
    for a,f,s_ in zip(voices,frames,v['scenes']):
        if len(a):
            if np.abs(a).max()<0.02: raise SystemExit(f'{name}: silent voiceover')
            i=int((at+0.15)*SR); e=min(n,i+len(a)); mix[i:e]+=0.85*a[:e-i]/np.abs(a).max()
        if comic and s_[7]:
            fx=sfx(s_[7]); i=int(max(0,at+(f/FPS)-len(fx)/SR if s_[7] in('fail','boing','ding') else at)*SR); e=min(n,i+len(fx)); mix[i:e]+=fx[:e-i]
        if v['style']=='flow':
            m=int(SR*.35); wh=np.convolve(np.random.default_rng(int(at*10)).standard_normal(m),np.ones(12)/12,'same')*np.sin(np.linspace(0,np.pi,m))**2*.22
            i=int(at*SR); e=min(n,i+m); mix[i:e]+=wh[:e-i]
        at+=f/FPS
    mix*=np.minimum(1,(total-t)/0.6); mix/=max(1,np.abs(mix).max()/0.95)
    wav=f'/tmp/{name}.wav'
    with wave.open(wav,'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.repeat((mix*32767).astype(np.int16),2).tobytes())
    out=f'out/{name}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,
        '-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-g','60','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k',
        '-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    start=0
    for i,(s,nf) in enumerate(zip(v['scenes'],frames)):
        dur=nf/FPS; sc=None if app else (dur,s[0],s[1]); a=voices[i]; peak=np.abs(a).max() if len(a) else 1
        for k in range(nf):
            if app:
                im=ui.draw(v,i,k/FPS,dur,start+k/FPS,total)
            elif comic:
                j=int((k/FPS-0.15)*SR); seg=a[max(0,j):max(0,j+SR//FPS)]
                mouth=min(1,float(np.sqrt(np.mean(seg**2)))/peak*3.5) if len(seg) else 0.0
                im=skit.draw(v,i,k/FPS,dur,start+k/FPS,mouth)
            else:
                im=BG[bg].copy(); d=ImageDraw.Draw(im); fn(i,k/FPS,dur,start+k/FPS,im,d,sc)
            p.stdin.write(im.tobytes())
        start+=dur
    p.stdin.close()
    if p.wait()!=0: raise SystemExit(f'{name}: ffmpeg failed')
    subprocess.run(['ffmpeg','-v','error','-i',out,'-f','null','-'],check=True)
    print(name,round(total,1),'s OK')

for f in sys.argv[1:]: render(f)

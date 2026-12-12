"""Render videos/<name>.json to out/<name>.mp4 with a Kokoro Hindi voiceover."""
import json, sys, subprocess, wave, numpy as np
from scipy.signal import resample_poly
from kokoro import KPipeline
from scenes import *

STYLES={'sun':(sun,'sun'),'venus':(venus,'venus'),'fish':(fish,'fish'),'chat':(chat,'chat')}
tts=KPipeline(lang_code='h',repo_id='hexgrad/Kokoro-82M')

def speak(text,voice):
    if not text: return np.zeros(0)
    a=np.concatenate([np.asarray(r.audio) for r in tts(text,voice=voice,speed=1.05)])
    return resample_poly(a,2,1)  # 24 kHz -> 48 kHz

def render(path):
    v=json.load(open(path,encoding='utf-8')); name=v['name']; fn,bg=STYLES[v['style']]
    voices=[speak(s[2],s[3]) for s in v['scenes']]
    frames=[int(round(max(2.0,len(a)/SR+0.45)*FPS)) for a in voices]
    total=sum(frames)/FPS
    if not 5<=total<=60: raise SystemExit(f'{name}: bad length {total:.1f}s')
    n=int(total*SR); mix=np.zeros(n); t=np.arange(n)/SR
    base,step,pat=v['tune']; k_=np.arange(int(SR*.3))/SR
    for k,at in enumerate(np.arange(0,total,step)):
        note=.04*np.sin(2*np.pi*base*pat[k%len(pat)]*k_)*np.exp(-k_*9)
        i=int(at*SR); e=min(n,i+len(note)); mix[i:e]+=note[:e-i]
    at=0
    for a,f in zip(voices,frames):
        if len(a):
            if np.abs(a).max()<0.02: raise SystemExit(f'{name}: silent voiceover')
            i=int((at+0.15)*SR); e=min(n,i+len(a)); mix[i:e]+=0.85*a[:e-i]/np.abs(a).max()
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
        dur=nf/FPS; sc=(dur,s[0],s[1])
        for k in range(nf):
            im=BG[bg].copy(); d=ImageDraw.Draw(im); fn(i,k/FPS,dur,start+k/FPS,im,d,sc); p.stdin.write(im.tobytes())
        start+=dur
    p.stdin.close()
    if p.wait()!=0: raise SystemExit(f'{name}: ffmpeg failed')
    subprocess.run(['ffmpeg','-v','error','-i',out,'-f','null','-'],check=True)
    print(name,round(total,1),'s OK')

for f in sys.argv[1:]: render(f)

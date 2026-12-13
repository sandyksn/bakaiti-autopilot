"""Render one identical Hindi sentence with each free voice we can run, into out/voices/."""
import asyncio, os, subprocess, traceback, wave, numpy as np
from scipy.signal import resample_poly
TEXT="नमस्ते। आज हम समझेंगे कि बिज़नेस में पैसा कैसे आता और जाता है। क्या आवाज़ साफ़ और सुनने में अच्छी लगती है?"
OUT='out/voices'; os.makedirs(OUT,exist_ok=True)
def save_mp3(wav_path,name):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',wav_path,'-ar','48000','-ac','2','-b:a','160k',f'{OUT}/{name}.mp3'],check=True)
def ok(name): print('OK',name,flush=True)
def fail(name): print('FAILED',name); traceback.print_exc()
# 1-4: Kokoro Hindi voices
try:
    from kokoro import KPipeline
    tts=KPipeline(lang_code='h',repo_id='hexgrad/Kokoro-82M')
    for v in ['hf_alpha','hf_beta','hm_omega','hm_psi']:
        try:
            a=np.concatenate([np.asarray(r.audio) for r in tts(TEXT,voice=v,speed=0.95)])
            w=f'/tmp/{v}.wav'; import soundfile as sf; sf.write(w,resample_poly(a,2,1),48000); save_mp3(w,f'kokoro_{v}'); ok(v)
        except Exception: fail(v)
except Exception: fail('kokoro')
# 5-6: Piper Hindi voices (open source, MIT)
try:
    from piper import PiperVoice
    import urllib.request
    base='https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN'
    for sp in ['priyamvada','pratham']:
        try:
            for ext in ['.onnx','.onnx.json']:
                urllib.request.urlretrieve(f'{base}/{sp}/medium/hi_IN-{sp}-medium{ext}',f'/tmp/{sp}{ext}')
            voice=PiperVoice.load(f'/tmp/{sp}.onnx',config_path=f'/tmp/{sp}.onnx.json')
            w=f'/tmp/piper_{sp}.wav'
            with wave.open(w,'wb') as f:
                if hasattr(voice,'synthesize_wav'): voice.synthesize_wav(TEXT,f)
                else: voice.synthesize(TEXT,f)
            save_mp3(w,f'piper_{sp}'); ok('piper_'+sp)
        except Exception: fail('piper_'+sp)
except Exception: fail('piper')
# 7-8: Microsoft Edge neural voices (free, unofficial endpoint)
try:
    import edge_tts
    async def go():
        for v in ['hi-IN-SwaraNeural','hi-IN-MadhurNeural']:
            try:
                await edge_tts.Communicate(TEXT,v,rate='-5%').save(f'/tmp/{v}.mp3')
                subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/tmp/{v}.mp3','-ar','48000','-ac','2','-b:a','160k',f'{OUT}/edge_{v}.mp3'],check=True); ok(v)
            except Exception: fail(v)
    asyncio.run(go())
except Exception: fail('edge')
# 9: Google TTS Hindi (free, unofficial library)
try:
    from gtts import gTTS
    gTTS(TEXT,lang='hi').save('/tmp/gtts_hi.mp3')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/gtts_hi.mp3','-ar','48000','-ac','2','-b:a','160k',f'{OUT}/gtts_hi.mp3'],check=True); ok('gtts')
except Exception: fail('gtts')
print('DONE', sorted(os.listdir(OUT)))

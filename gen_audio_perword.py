# -*- coding: utf-8 -*-
# NEUTRAL demo (NOT Quran). Applies reverb to SPECIFIC "words" only, dry elsewhere,
# with a different short spatial character per marked word (family-timbre idea).
import os, wave, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio")
os.makedirs(OUT, exist_ok=True)
SR = 44100
rng = np.random.default_rng(7)

WORD_TIMES = [0.15,0.55,0.95,1.35,1.9,2.3,2.7]
WORD_F0    = [180,150,210,170,190,160,200]
WORD_DUR   = 0.5
MARKED = {1:"comprehension", 4:"application"}   # which word indices get reverb

def syllable(f0, dur):
    n=int(dur*SR); t=np.arange(n)/SR
    burst=rng.standard_normal(int(0.02*SR))*np.exp(-np.linspace(0,6,int(0.02*SR)))
    env=np.exp(-3.0*t)*(1-np.exp(-80*t))
    vowel=(0.6*np.sin(2*np.pi*f0*t)+0.3*np.sin(2*np.pi*f0*2*t)+0.15*np.sin(2*np.pi*f0*3*t))*env
    seg=np.zeros(n); seg[:len(burst)]+=0.5*burst; seg+=vowel
    return seg

def build_source():
    total=int(3.3*SR); x=np.zeros(total)
    for t0,f0 in zip(WORD_TIMES,WORD_F0):
        seg=syllable(f0,WORD_DUR); i0=int(t0*SR); x[i0:i0+len(seg)]+=seg[:total-i0]
    return (x/(np.max(np.abs(x))+1e-9))*0.7

def fftconv(x,h):
    n=len(x)+len(h)-1; N=1<<int(np.ceil(np.log2(n)))
    y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(h,N),N)[:n]
    return y

def ir_comprehension():   # short room, ~140ms
    L=int(0.16*SR); h=np.zeros(L); h[0]=1.0
    for d,g in [(0.007,0.5),(0.013,0.4),(0.021,0.3),(0.033,0.22),(0.048,0.15)]:
        h[int(d*SR)]+=g
    h+=rng.standard_normal(L)*np.exp(-np.linspace(0,7,L))*0.12
    return h/np.max(np.abs(h))

def ir_application():      # slightly denser/brighter early pattern, still short ~130ms
    L=int(0.15*SR); h=np.zeros(L); h[0]=1.0
    for d,g in [(0.005,0.55),(0.011,0.45),(0.017,0.38),(0.026,0.3),(0.037,0.2),(0.05,0.12)]:
        h[int(d*SR)]+=g
    h+=rng.standard_normal(L)*np.exp(-np.linspace(0,8,L))*0.10
    return h/np.max(np.abs(h))

def mask_for_word(total, t0, dur, tail=0.16, ramp=0.03):
    """1.0 across the marked word, decaying over the tail into the following gap; 0 elsewhere."""
    m=np.zeros(total)
    a=int(t0*SR); b=int((t0+dur)*SR); c=int((t0+dur+tail)*SR)
    m[a:b]=1.0
    # ramp-in
    r=int(ramp*SR)
    m[a:a+r]=np.linspace(0,1,r)
    # tail decay after word ends
    if c>b: m[b:c]=np.linspace(1,0,c-b)
    return np.clip(m,0,1)

def write_wav(name,x):
    pcm=(np.clip(x,-1,1)*32767).astype('<i2')
    with wave.open(os.path.join(OUT,name),'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("wrote",name)

x=build_source(); total=len(x)
write_wav("04_verse_all_dry.wav", x*0.9)

wet_c=fftconv(x, ir_comprehension())[:total]; wet_c/= (np.max(np.abs(wet_c))+1e-9)
wet_a=fftconv(x, ir_application())[:total];  wet_a/= (np.max(np.abs(wet_a))+1e-9)
WET=0.5
out=x.copy()
for idx,fam in MARKED.items():
    t0=WORD_TIMES[idx]; m=mask_for_word(total,t0,WORD_DUR)
    wet = wet_c if fam=="comprehension" else wet_a
    out = out*(1-WET*m) + wet*(WET*m)
out/= (np.max(np.abs(out))+1e-9)
write_wav("05_verse_marked_words_reverb.wav", out*0.9)
print("marked words:", MARKED)

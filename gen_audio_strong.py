# -*- coding: utf-8 -*-
# NEUTRAL demo (NOT Quran). STRONG, clearly-noticeable reverb applied to ONE specific part only.
import os, wave, numpy as np
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"audio"); os.makedirs(OUT,exist_ok=True)
SR=44100; rng=np.random.default_rng(11)
WORD_TIMES=[0.15,0.55,0.95,1.35,1.9,2.3,2.7]; WORD_F0=[180,150,210,170,190,160,200]; DUR=0.5
TARGET=3   # the specific part that gets the strong reverb

def syllable(f0,dur):
    n=int(dur*SR); t=np.arange(n)/SR
    burst=rng.standard_normal(int(0.02*SR))*np.exp(-np.linspace(0,6,int(0.02*SR)))
    env=np.exp(-3*t)*(1-np.exp(-80*t))
    vowel=(0.6*np.sin(2*np.pi*f0*t)+0.3*np.sin(2*np.pi*f0*2*t)+0.15*np.sin(2*np.pi*f0*3*t))*env
    s=np.zeros(n); s[:len(burst)]+=0.5*burst; s+=vowel; return s

def source():
    tot=int(3.4*SR); x=np.zeros(tot)
    for t0,f0 in zip(WORD_TIMES,WORD_F0):
        s=syllable(f0,DUR); i=int(t0*SR); x[i:i+len(s)]+=s[:tot-i]
    return (x/(np.max(np.abs(x))+1e-9))*0.7

def fftconv(x,h):
    n=len(x)+len(h)-1; N=1<<int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(h,N),N)[:n]

def ir_strong():           # medium plate, clearly audible (~0.45s), still not a cavernous hall
    L=int(0.45*SR); t=np.linspace(0,1,L)
    h=rng.standard_normal(L)*np.exp(-6.0*t)
    for d,g in [(0.009,0.6),(0.017,0.5),(0.028,0.4),(0.041,0.3)]: h[int(d*SR)]+=g
    h[0]=1.0; return h/np.max(np.abs(h))

def mask(tot,t0,dur,tail=0.45,ramp=0.02):
    m=np.zeros(tot); a=int(t0*SR); b=int((t0+dur)*SR); c=int((t0+dur+tail)*SR)
    m[a:b]=1.0; r=int(ramp*SR); m[a:a+r]=np.linspace(0,1,r)
    if c>b: m[b:c]=np.linspace(1,0,c-b)
    return np.clip(m,0,1)

def wav(name,x):
    pcm=(np.clip(x,-1,1)*32767).astype('<i2')
    with wave.open(os.path.join(OUT,name),'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("wrote",name)

x=source(); tot=len(x)
wet=fftconv(x,ir_strong())[:tot]; wet/=(np.max(np.abs(wet))+1e-9)
WET=0.75   # strong / clearly noticeable
m=mask(tot,WORD_TIMES[TARGET],DUR)
out=x*(1-WET*m)+wet*(WET*m); out/=(np.max(np.abs(out))+1e-9)
wav("06_specific_part_strong_reverb.wav", out*0.92)
print("strong reverb on word index", TARGET, "wet", WET)

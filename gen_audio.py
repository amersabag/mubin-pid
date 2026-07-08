# -*- coding: utf-8 -*-
# NEUTRAL demonstration audio (NOT Quran recitation) to illustrate reverb character.
import os, wave, numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio")
os.makedirs(OUT, exist_ok=True)
SR = 44100

def syllable(f0, dur, t0):
    """A short voiced 'syllable' = a consonant burst + a vowel-like tone, so smearing is audible."""
    n = int(dur*SR)
    t = np.arange(n)/SR
    # consonant: brief filtered noise burst
    burst = np.random.randn(int(0.02*SR))*np.exp(-np.linspace(0,6,int(0.02*SR)))
    # vowel: two formant-ish sines with envelope
    env = np.exp(-3.0*t) * (1-np.exp(-80*t))
    vowel = (0.6*np.sin(2*np.pi*f0*t) + 0.3*np.sin(2*np.pi*f0*2*t) + 0.15*np.sin(2*np.pi*f0*3*t))*env
    seg = np.zeros(n)
    seg[:len(burst)] += 0.5*burst
    seg += vowel
    return t0, seg

def build_source():
    total = int(3.2*SR)
    x = np.zeros(total)
    # a train of syllables "ta-ka-ti-ta ..." at varied pitch
    times = [0.15,0.55,0.95,1.35,1.9,2.3,2.7]
    f0s   = [180,150,210,170,190,160,200]
    for t0,f0 in zip(times,f0s):
        s0,seg = syllable(f0,0.5,t0)
        i0 = int(t0*SR)
        x[i0:i0+len(seg)] += seg[:total-i0]
    x /= np.max(np.abs(x))+1e-9
    return x*0.7

def fft_convolve(x, h):
    n = len(x)+len(h)-1
    N = 1<<(int(np.ceil(np.log2(n))))
    X = np.fft.rfft(x, N); H = np.fft.rfft(h, N)
    y = np.fft.irfft(X*H, N)[:n]
    return y

def ir_room_short():
    """Early reflections, short decay (~140ms). Preserves articulation."""
    L = int(0.16*SR)
    h = np.zeros(L)
    h[0] = 1.0
    # a few discrete early reflections
    for d,g in [(0.007,0.5),(0.013,0.4),(0.021,0.3),(0.033,0.22),(0.048,0.15)]:
        h[int(d*SR)] += g
    tail = np.random.randn(L)*np.exp(-np.linspace(0,7,L))*0.12
    h += tail
    return h/np.max(np.abs(h))

def ir_hall_long():
    """Long tail (~1.8s). Muddies consonants — the kind to AVOID over recitation."""
    L = int(1.8*SR)
    t = np.linspace(0,1,L)
    h = np.random.randn(L)*np.exp(-4.5*t)
    h[0]=1.0
    return h/np.max(np.abs(h))

def wet_mix(x, h, wet=0.35):
    y = fft_convolve(x, h)
    y = y[:len(x)] if len(y)>=len(x) else np.pad(y,(0,len(x)-len(y)))
    y /= np.max(np.abs(y))+1e-9
    mix = (1-wet)*x + wet*y
    mix /= np.max(np.abs(mix))+1e-9
    return mix*0.9

def write_wav(name, x):
    data = np.clip(x,-1,1)
    pcm = (data*32767).astype('<i2')
    with wave.open(os.path.join(OUT,name),'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", name, round(len(x)/SR,2),"s")

x = build_source()
write_wav("01_dry.wav", x)
write_wav("02_reverb_short_room.wav", wet_mix(x, ir_room_short(), wet=0.32))
write_wav("03_reverb_long_hall.wav", wet_mix(x, ir_hall_long(), wet=0.42))
print("AUDIO DONE", os.listdir(OUT))

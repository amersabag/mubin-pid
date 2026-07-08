# -*- coding: utf-8 -*-
import soundfile as sf, numpy as np, os
SRC="alikhlas_source_v4.wav"
x,sr=sf.read(SRC,dtype="float32",always_2d=False)
if x.ndim>1: x=x.mean(1)
dur=len(x)/sr

def fftconv(x,h):
    n=len(x)+len(h)-1; N=1<<int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(h,N),N)[:n]
def ir(sr,decay):
    L=int(decay*sr); t=np.linspace(0,1,L); rng=np.random.default_rng(11)
    h=rng.standard_normal(L)*np.exp(-6.0*t)
    for d,g in [(0.009,.6),(0.017,.5),(0.028,.4),(0.041,.3)]:
        i=int(d*sr)
        if i<L: h[i]+=g
    h[0]=1.0; return h/np.max(np.abs(h))
def multi_mask(tot,sr,windows,tail,ramp=0.02):
    m=np.zeros(tot)
    for w0,w1 in windows:
        a,b=int(w0*sr),int(w1*sr); c=int((w1+tail)*sr)
        seg=np.zeros(tot)
        seg[a:b]=1.0
        r=min(int(ramp*sr),max(1,b-a)); seg[a:a+r]=np.linspace(0,1,r)
        if c>b: seg[b:min(c,tot)]=np.maximum(seg[b:min(c,tot)],np.linspace(1,0,min(c,tot)-b))
        m=np.maximum(m,seg)
    return np.clip(m,0,1)
def render(name,windows,wet=0.8,decay=0.5,tail=0.5):
    wetsig=fftconv(x,ir(sr,decay))[:len(x)]; wetsig/=(np.max(np.abs(wetsig))+1e-9)
    m=multi_mask(len(x),sr,windows,tail)
    mix=x.copy()                      # dry regions stay EXACTLY the source
    idx=m>0
    mix[idx]=x[idx]*(1-wet*m[idx])+wetsig[idx]*(wet*m[idx])
    peak=float(np.max(np.abs(mix)))   # only scale if we would clip; keeps dry region identical otherwise
    if peak>0.99: mix=mix*(0.99/peak)
    sf.write(name,mix.astype("float32"),sr)
    diff=mix - x
    seg=int(0.5*sr); prof=[round(float(np.sqrt(np.mean(diff[i:i+seg]**2))),3) for i in range(0,len(diff),seg)]
    print(f"{name}: windows={windows}")
    print("   |reverb-dry| per 0.5s:", prof, " (0.0 = untouched)")

# diagnose the OLD file
if os.path.exists("alikhlas_marked_reverb.wav"):
    old,_=sf.read("alikhlas_marked_reverb.wav",dtype="float32",always_2d=False)
    if old.ndim>1: old=old.mean(1)
    d=old[:len(x)]-x[:len(old)]*0.95/0.95
    seg=int(0.5*sr); prof=[round(float(np.sqrt(np.mean((old[i:i+seg]-x[i:i+seg])**2))),3) for i in range(0,min(len(old),len(x)),seg)]
    print("OLD alikhlas_marked_reverb.wav |diff-from-dry| per 0.5s:", prof, "(near-0 = dry there)")

# approx word windows for verse 4 (from energy profile; pending forced alignment)
W=[(0.40,1.25),(1.30,1.95),(2.05,2.75),(2.95,3.75),(3.85,4.75)]
print("dur",round(dur,2),"s")
render("ex1_begin_word.wav",       [W[0]],                 wet=0.8,decay=0.5,tail=0.45)
render("ex2_multi_words_gaps.wav", [W[0],W[1],W[3],W[4]],  wet=0.8,decay=0.4,tail=0.30)  # w1,w2 | gap w3 | w4,w5
render("ex3_last_word.wav",        [W[4]],                 wet=0.8,decay=0.5,tail=0.5)
# clean dry reference
sf.write("ex0_dry.wav",(x*0.95).astype("float32"),sr)
print("done")

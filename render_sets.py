# -*- coding: utf-8 -*-
import soundfile as sf, numpy as np, os
x,sr=sf.read("alikhlas_source_v4.wav",dtype="float32",always_2d=False)
if x.ndim>1: x=x.mean(1)
OUT="reverb_sets"; os.makedirs(OUT,exist_ok=True)

def fftconv(x,h):
    n=len(x)+len(h)-1; N=1<<int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(h,N),N)[:n]

def make_ir(sr,decay,damp):
    L=int(decay*sr); t=np.linspace(0,1,L); rng=np.random.default_rng(11)
    h=rng.standard_normal(L)*np.exp(-6.0*t/max(decay,1e-3)*decay)  # exp decay over the IR
    for d,g in [(0.009,.6),(0.017,.5),(0.028,.4),(0.041,.3),(0.06,.22)]:
        i=int(d*sr)
        if i<L: h[i]+=g
    h[0]=1.0
    if damp>0:  # one-pole lowpass -> darker, lusher tail
        a=1-0.9*damp; y=np.zeros(L); acc=0.0
        for n in range(L):
            acc=acc+a*(h[n]-acc); y[n]=acc
        h=y
    return h/(np.max(np.abs(h))+1e-9)

def mmask(tot,sr,wins,tail,ramp=0.02):
    m=np.zeros(tot)
    for w0,w1 in wins:
        a,b=int(w0*sr),int(w1*sr); c=int((w1+tail)*sr); seg=np.zeros(tot); seg[a:b]=1.0
        r=min(int(ramp*sr),max(1,b-a)); seg[a:a+r]=np.linspace(0,1,r)
        if c>b: seg[b:min(c,tot)]=np.maximum(seg[b:min(c,tot)],np.linspace(1,0,min(c,tot)-b))
        m=np.maximum(m,seg)
    return np.clip(m,0,1)

def render(path,wins,wet,decay,damp):
    tail=decay
    wsig=fftconv(x,make_ir(sr,decay,damp))[:len(x)]; wsig/=(np.max(np.abs(wsig))+1e-9)
    m=mmask(len(x),sr,wins,tail)
    mix=x.copy(); idx=m>0
    mix[idx]=x[idx]*(1-wet*m[idx])+wsig[idx]*(wet*m[idx])
    pk=float(np.max(np.abs(mix)))
    if pk>0.99: mix*=0.99/pk
    sf.write(path,mix.astype("float32"),sr)

W=[(0.40,1.25),(1.30,1.95),(2.05,2.75),(2.95,3.75),(3.85,4.75)]
EXAMPLES={
    "begin":      [W[0]],
    "multi_gaps": [W[0],W[1],W[3],W[4]],
    "last":       [W[4]],
    "alt2_4":     [W[1],W[3]],
}
REVERBS={
    "room":      dict(decay=0.16, wet=0.60, damp=0.00),  # short, bright, subtle
    "plate":     dict(decay=0.45, wet=0.80, damp=0.15),  # medium, strong
    "hall":      dict(decay=1.00, wet=0.70, damp=0.35),  # long, lush
    "cathedral": dict(decay=1.90, wet=0.65, damp=0.55),  # very long, dark tail
}

sf.write(os.path.join(OUT,"_dry_reference.wav"),x.astype("float32"),sr)
count=0
for rv,cfg in REVERBS.items():
    for ex,wins in EXAMPLES.items():
        render(os.path.join(OUT,f"{rv}__{ex}.wav"),wins,cfg["wet"],cfg["decay"],cfg["damp"])
        count+=1
print(f"wrote {count} files + dry reference into {OUT}/")
print(sorted(os.listdir(OUT)))

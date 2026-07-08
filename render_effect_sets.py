# -*- coding: utf-8 -*-
# Full 4-pattern example set for EACH recommended effect. NEUTRAL usage on a
# CC-BY Al-Ikhlas recitation. Dry regions stay bit-identical; effect is localized.
import soundfile as sf, numpy as np, os
x,sr=sf.read("alikhlas_source_v4.wav",dtype="float32",always_2d=False)
if x.ndim>1: x=x.mean(1)
x=x.astype(np.float64)
N=len(x)
ROOT="reverb_effects"; os.makedirs(ROOT,exist_ok=True)
rng=np.random.default_rng(11)

# ---------- helpers ----------
def fftconv(sig,h):
    n=len(sig)+len(h)-1; M=1<<int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(sig,M)*np.fft.rfft(h,M),M)[:len(sig)]

def onepole_lp(h,damp):
    if damp<=0: return h
    a=1-0.9*damp; y=np.empty_like(h); acc=0.0
    for n in range(len(h)):
        acc=acc+a*(h[n]-acc); y[n]=acc
    return y

def predelay(h,pd):
    z=int(pd*sr); return np.concatenate([np.zeros(z),h]) if z>0 else h

def tail_ir(decay,damp,pd,ers=()):
    L=int(decay*sr); t=np.linspace(0,1,L)
    h=rng.standard_normal(L)*np.exp(-6.0*t)
    for d,g in ers:
        i=int(d*sr);
        if i<L: h[i]+=g
    h[0]=1.0; h=onepole_lp(h,damp)
    return predelay(h/(np.max(np.abs(h))+1e-9),pd)

def er_ir(refls,pd):        # early reflections only, no tail
    L=int((max(d for d,_ in refls)+0.01)*sr); h=np.zeros(L)
    for d,g in refls: h[int(d*sr)]+=g
    h[0]=max(h[0],1.0)
    return predelay(h/(np.max(np.abs(h))+1e-9),pd)

def dome_ir(pd):            # periodic focused reflections -> resonant dome color
    L=int(0.32*sr); h=np.zeros(L)
    for k in range(1,26):
        i=int(k*0.011*sr)
        if i<L: h[i]+=0.7*np.exp(-k*0.11)
    h[0]=1.0
    return predelay(h/(np.max(np.abs(h))+1e-9),pd)

def gated_ir(pd):           # full-ish reverb chopped short
    h=tail_ir(0.7,0.3,0.0,ers=[(0.01,.5),(0.02,.4),(0.03,.3)])
    g=int(0.18*sr); fade=int(0.005*sr)
    win=np.ones(len(h));
    if g<len(h):
        win[g:g+fade]=np.linspace(1,0,min(fade,len(h)-g))
        win[g+fade:]=0.0
    return predelay(h*win,pd)

def mmask(wins,tail,ramp=0.02):
    m=np.zeros(N)
    for w0,w1 in wins:
        a,b=int(w0*sr),int(w1*sr); c=int((w1+tail)*sr); seg=np.zeros(N); seg[a:b]=1.0
        r=min(int(ramp*sr),max(1,b-a)); seg[a:a+r]=np.linspace(0,1,r)
        if c>b: seg[b:min(c,N)]=np.maximum(seg[b:min(c,N)],np.linspace(1,0,min(c,N)-b))
        m=np.maximum(m,seg)
    return np.clip(m,0,1)

def eq_full():              # gentle warmth + presence (no tail)
    X=np.fft.rfft(x); f=np.fft.rfftfreq(N,1/sr)
    gain=1+0.6*np.exp(-((f-200)/150)**2)+0.7*np.exp(-((f-3000)/1500)**2)
    return np.fft.irfft(X*gain,N)

def shifted(sec,gain):      # simple delayed copy
    d=int(sec*sr); e=np.zeros(N); e[d:]=x[:N-d]*gain; return e

def write(path,sig):
    sig=np.asarray(sig)
    pk=float(np.max(np.abs(sig)))
    if pk>0.99: sig=sig*(0.99/pk)
    sf.write(path,sig.astype(np.float32),sr)

def blend_mono(wet_full,wet,wins,tail):
    m=mmask(wins,tail); mix=x.copy(); idx=m>0
    mix[idx]=x[idx]*(1-wet*m[idx])+wet_full[idx]*(wet*m[idx]); return mix

def blend_stereo(delayed,wet,wins,tail):
    m=mmask(wins,tail); left=x.copy(); right=x*(1-wet*m)+delayed*(wet*m)
    return np.stack([left,right],axis=1)

W=[(0.40,1.25),(1.30,1.95),(2.05,2.75),(2.95,3.75),(3.85,4.75)]
PATTERNS={"begin":[W[0]],"multi_gaps":[W[0],W[1],W[3],W[4]],"last":[W[4]],"alt2_4":[W[1],W[3]]}

# effect -> (precomputed full signal, wet, mask_tail, kind)
def build_effects():
    E={}
    E["musalla"]     =(fftconv(x,tail_ir(0.25,0.35,0.015,[(0.006,.5),(0.011,.4),(0.019,.3)])),0.60,0.25,"mono")
    E["mosque"]      =(fftconv(x,tail_ir(0.80,0.35,0.025,[(0.01,.5),(0.02,.4),(0.032,.3),(0.045,.22)])),0.65,0.80,"mono")
    E["dome"]        =(fftconv(x,dome_ir(0.02)),0.62,0.32,"mono")
    E["courtyard"]   =(fftconv(x,er_ir([(0.012,.5),(0.024,.42),(0.038,.34),(0.055,.26),(0.075,.18),(0.1,.12)],0.02)),0.60,0.14,"mono")
    E["early_refl"]  =(fftconv(x,er_ir([(0.006,.55),(0.012,.45),(0.02,.34),(0.03,.24)],0.008)),0.60,0.08,"mono")
    E["gated"]       =(fftconv(x,gated_ir(0.02)),0.75,0.20,"mono")
    E["grand_mosque"]=(fftconv(x,tail_ir(1.8,0.55,0.04,[(0.02,.5),(0.04,.4),(0.06,.3)])),0.60,1.8,"mono")
    E["timbral"]     =(eq_full(),0.9,0.03,"mono")
    E["slap"]        =(x+shifted(0.09,0.45),0.6,0.05,"mono")      # dry+one echo, blended in window
    E["stereo_widen"]=(shifted(0.012,1.0),0.9,0.04,"stereo")
    return E

E=build_effects()
count=0
for name,(full,wet,tail,kind) in E.items():
    for pat,wins in PATTERNS.items():
        if kind=="stereo":
            out=blend_stereo(full,wet,wins,tail)
        else:
            out=blend_mono(full,wet,wins,tail)
        write(os.path.join(ROOT,f"{name}__{pat}.wav"),out); count+=1  # flat: <effect>__<pattern>.wav
write(os.path.join(ROOT,"_dry_reference.wav"),x)
print(f"generated {count} files across {len(E)} effects")
print("effects:",list(E.keys()))

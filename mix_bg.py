# -*- coding: utf-8 -*-
# Background sound behind the marked (last) word of the Al-Ikhlas verse: ducked & faded.
import soundfile as sf, numpy as np, glob, os
SR=48000; os.makedirs("bg_examples", exist_ok=True)
x,sr=sf.read("alikhlas_source_v4.wav")
if x.ndim>1: x=x.mean(1)
x=x.astype(float)
if sr!=SR:
    n2=int(len(x)*SR/sr); x=np.interp(np.linspace(0,len(x),n2,endpoint=False),np.arange(len(x)),x); sr=SR
N=len(x)

def load_bg(cat, idp):
    fs=glob.glob(f"bg_sounds/{cat}/{idp}*") or sorted(glob.glob(f"bg_sounds/{cat}/*.mp3"))
    y,s=sf.read(fs[0])
    if y.ndim>1: y=y.mean(1)
    y=y.astype(float)
    if s!=SR:
        n2=int(len(y)*SR/s); y=np.interp(np.linspace(0,len(y),n2,endpoint=False),np.arange(len(y)),y)
    return y

def fade(seg,f):
    n=int(f*SR)
    if len(seg)>2*n and n>0:
        seg[:n]*=np.linspace(0,1,n); seg[-n:]*=np.linspace(1,0,n)
    return seg

def place(bg,start_s,length_s,gain,cue):
    a=int(start_s*SR); L=int(length_s*SR)
    if cue:
        idx=int(np.argmax(np.abs(bg)>0.02)) if np.any(np.abs(bg)>0.02) else 0
        seg=bg[idx:idx+L].copy()
    else:
        off=int(0.5*SR) if len(bg)>int(0.5*SR)+L else 0
        seg=bg[off:off+L].copy()
    if len(seg)<L: seg=np.tile(seg,int(np.ceil(L/max(1,len(seg)))))[:L]
    seg=seg/(np.max(np.abs(seg))+1e-9)
    seg=fade(seg,0.15 if cue else 0.2)*gain
    out=np.zeros(N); b=min(N,a+len(seg)); out[a:b]=seg[:b-a]
    return out

CATS=[("tongue_click","135515",True),("prayer_beads","807390",True),("wood_click","686544",True),
      ("bell_chime","212541",True),("page_turn","136778",True),
      ("birds","346533",False),("water_flow","382322",False),("waterfall","383732",False),
      ("rain","457447",False),("wind_breeze","454360",False),("desert_wind","104320",False),
      ("thunder","581124",False),("sea_waves","531015",False),("bees","481647",False),("cave","343741",False)]
for cat,idp,cue in CATS:
    bg=load_bg(cat,idp)
    add=place(bg,3.75,(1.35 if cue else 1.6),(0.35 if cue else 0.16),cue)
    mix=x+add; pk=float(np.max(np.abs(mix)))
    if pk>0.99: mix*=0.99/pk
    sf.write(f"bg_examples/{cat}.wav",(mix*0.97).astype("float32"),SR)
    print("ok",cat)
print("DONE", len(CATS))

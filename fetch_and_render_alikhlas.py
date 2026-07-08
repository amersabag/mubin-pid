#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_and_render_alikhlas.py
============================================================
Fetches a REAL Qur'an recitation (Surah Al-Ikhlas) that is licensed for
modification, auto-generates word-level sync by silence detection, and renders:
    - alikhlas_dry.wav            (untouched reference)
    - alikhlas_marked_reverb.wav  (STRONG reverb on ONE chosen word only)
    - alikhlas_sync.json          (the word boundaries it detected)

SOURCE (attribution required by license):
    Dataset : MuazAhmad7/Surah_Ikhlas-Labeled_Dataset  (Hugging Face)
    License : CC-BY-4.0  -> modification + redistribution allowed WITH attribution
    URL     : https://huggingface.co/datasets/MuazAhmad7/Surah_Ikhlas-Labeled_Dataset

WHY THIS SCRIPT: the assistant's sandbox blocks Hugging Face file downloads
(proxy 403). Your machine doesn't, so run this locally.

USAGE:
    python3 fetch_and_render_alikhlas.py
Optional (pick which verse / which word gets the reverb / strength):
    python3 fetch_and_render_alikhlas.py --verse 1 --word 2 --wet 0.75

If you'd rather the assistant do the processing, just run with --fetch-only
and send back the file  alikhlas_source_vN.wav  it saves.
============================================================
"""
import os, sys, json, argparse, subprocess, wave

# ---- deps (self-healing for macOS system Python / --user installs) --------
import site, importlib

def _add_user_site():
    # make freshly pip --user installed packages importable in THIS process
    for p in ({site.getusersitepackages()} if hasattr(site, "getusersitepackages") else set()):
        if p and os.path.isdir(p) and p not in sys.path:
            sys.path.insert(0, p)
    importlib.invalidate_caches()

def ensure(mod, pkg=None):
    try:
        return importlib.import_module(mod)
    except ImportError:
        print(f"[setup] installing {pkg or mod} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "-q", pkg or mod])
        _add_user_site()
        return importlib.import_module(mod)

np = ensure("numpy")
ensure("huggingface_hub")
try:
    sf = ensure("soundfile"); have_sf = True   # handles any WAV encoding
except Exception:
    have_sf = False
from huggingface_hub import hf_hub_download

REPO = "MuazAhmad7/Surah_Ikhlas-Labeled_Dataset"
VERSES = {
    1: "قُلْ هُوَ اللَّهُ أَحَدٌ",
    2: "اللَّهُ الصَّمَدُ",
    3: "لَمْ يَلِدْ وَلَمْ يُولَدْ",
    4: "وَلَمْ يَكُن لَّهُ كُفُوًا أَحَدٌ",
}

def read_wav(path):
    if have_sf:
        data, sr = sf.read(path, dtype="float32", always_2d=False)
        if data.ndim > 1: data = data.mean(axis=1)
        return data.astype("float32"), sr
    with wave.open(path, "rb") as w:
        sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype("float32") / 32768.0
    if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
    return x, sr

def write_wav(path, x, sr):
    x = np.clip(x, -1, 1)
    if have_sf:
        sf.write(path, x.astype("float32"), sr); return
    pcm = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

def pick_correct_file(verse):
    import csv
    meta = hf_hub_download(REPO, "metadata.csv", repo_type="dataset")
    rows = list(csv.DictReader(open(meta, encoding="utf-8")))
    cand = [r for r in rows
            if r.get("label_name") == "correct" and str(r.get("verse_number")) == str(verse)]
    if not cand:
        raise SystemExit(f"No 'correct' recitation found for verse {verse}.")
    return cand[0]["file_name"]  # e.g. data/ID12V1T.wav

# ---- word sync by silence detection (generates the timing ourselves) -----
def detect_words(x, sr, min_word=0.10, gap=0.10, thresh_ratio=0.06):
    win = max(1, int(0.02 * sr)); hop = max(1, int(0.01 * sr))
    energy = np.array([np.sqrt(np.mean(x[i:i+win]**2))
                       for i in range(0, max(1, len(x)-win), hop)])
    thr = thresh_ratio * (energy.max() + 1e-9)
    voiced = energy > thr
    gap_frames = int(gap / 0.01)
    words = []; i = 0; T = len(voiced)
    while i < T:
        if voiced[i]:
            j = i; silent = 0
            while j < T:
                if voiced[j]:
                    silent = 0
                else:
                    silent += 1
                    if silent >= gap_frames: break
                j += 1
            s = i*hop/sr; e = min(len(x), (j-silent)*hop)/sr
            if e - s >= min_word: words.append([round(s,3), round(e,3)])
            i = j + 1
        else:
            i += 1
    return words

# ---- reverb (strong, localized to one word) ------------------------------
def fftconv(x, h):
    n = len(x)+len(h)-1; N = 1 << int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(x, N)*np.fft.rfft(h, N), N)[:n]

def ir_strong(sr, decay=0.45):
    L = int(decay*sr); t = np.linspace(0, 1, L)
    rng = np.random.default_rng(11)
    h = rng.standard_normal(L)*np.exp(-6.0*t)
    for d, g in [(0.009,0.6),(0.017,0.5),(0.028,0.4),(0.041,0.3)]:
        idx = int(d*sr)
        if idx < L: h[idx] += g
    h[0] = 1.0
    return h/np.max(np.abs(h))

def energy_profile(x, sr, bin_s=0.2):
    """Print a coarse RMS sparkline so you can see where words/pauses are."""
    blocks = "▁▂▃▄▅▆▇█"
    n = int(bin_s*sr); bins = [x[i:i+n] for i in range(0, len(x), n)]
    rms = np.array([np.sqrt(np.mean(b**2)) if len(b) else 0.0 for b in bins])
    rms = rms/(rms.max()+1e-9)
    spark = "".join(blocks[min(7, int(r*7.999))] for r in rms)
    print("      energy: " + spark)
    ticks = "".join(("|" if (k*bin_s) % 1.0 < bin_s else " ") for k in range(len(bins)))
    print("      time:   " + ticks + "   ('|' = each 1.0s, total %.2fs)" % (len(x)/sr))

def word_mask(total, sr, w0, w1, tail=0.45, ramp=0.02):
    m = np.zeros(total)
    a, b = int(w0*sr), int(w1*sr); c = int((w1+tail)*sr)
    m[a:b] = 1.0
    r = min(int(ramp*sr), max(1, b-a)); m[a:a+r] = np.linspace(0, 1, r)
    if c > b: m[b:min(c, total)] = np.linspace(1, 0, min(c, total)-b)
    return np.clip(m, 0, 1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verse", type=int, default=1, choices=[1,2,3,4])
    ap.add_argument("--word", type=int, default=1, help="1-based index of auto-detected segment (fallback only)")
    ap.add_argument("--start", type=float, default=None, help="reverb region start (seconds) - RECOMMENDED, read it off the energy profile")
    ap.add_argument("--end", type=float, default=None, help="reverb region end (seconds)")
    ap.add_argument("--wet", type=float, default=0.75, help="reverb mix 0..1 (strong=0.7+)")
    ap.add_argument("--decay", type=float, default=0.45, help="reverb length in seconds")
    ap.add_argument("--fetch-only", action="store_true")
    a = ap.parse_args()
    out = os.path.dirname(os.path.abspath(__file__))

    print(f"[1/4] locating a 'correct' recitation of verse {a.verse} ...")
    fn = pick_correct_file(a.verse)
    print("      ->", fn)
    local = hf_hub_download(REPO, fn, repo_type="dataset")
    x, sr = read_wav(local)
    src = os.path.join(out, f"alikhlas_source_v{a.verse}.wav")
    write_wav(src, x, sr)
    print(f"      saved source -> {src}  ({len(x)/sr:.2f}s @ {sr}Hz)")
    if a.fetch_only:
        print("\nFetch-only done. Send this file back to the assistant:\n ", src)
        return

    dur = len(x)/sr
    print("[2/4] analysing audio (fluent recitation has no gaps between words) ...")
    energy_profile(x, sr)
    words = detect_words(x, sr)
    json.dump({"verse": a.verse, "text": VERSES[a.verse], "sr": sr,
               "duration": round(dur,3), "auto_segments": words},
              open(os.path.join(out, "alikhlas_sync.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # choose the region to reverb
    if a.start is not None and a.end is not None:
        w0, w1 = max(0.0, a.start), min(dur, a.end)
        how = f"your chosen window --start {w0} --end {w1}"
    elif len(words) > 1:
        wi = max(1, min(a.word, len(words))) - 1
        w0, w1 = words[wi]
        how = f"auto-detected segment #{wi+1}"
    else:
        # fluent verse merged into one blob -> default to the FINAL word (~last 0.9s)
        w0, w1 = max(0.0, dur-0.9), dur
        how = "fallback = final ~0.9s (no gaps found; use --start/--end for precision)"
        print("      NOTE: couldn't split words by silence (normal for connected recitation).")
        print("      Read the energy profile above and pass e.g. --start 4.1 --end 5.0")
    print(f"[3/4] applying STRONG reverb (wet={a.wet}, decay={a.decay}s) to {how}  [{round(w0,2)}-{round(w1,2)}s]")

    write_wav(os.path.join(out, "alikhlas_dry.wav"), x*0.95, sr)
    wet = fftconv(x, ir_strong(sr, a.decay))[:len(x)]
    wet /= (np.max(np.abs(wet))+1e-9)
    m = word_mask(len(x), sr, w0, w1, tail=a.decay)
    mixed = x*(1-a.wet*m) + wet*(a.wet*m)
    mixed /= (np.max(np.abs(mixed))+1e-9)
    write_wav(os.path.join(out, "alikhlas_marked_reverb.wav"), mixed*0.95, sr)

    print("[4/4] done. Files written:")
    print("   alikhlas_dry.wav")
    print("   alikhlas_marked_reverb.wav   <- strong reverb on one word")
    print("   alikhlas_sync.json")
    print("\nATTRIBUTION (required by CC-BY-4.0):")
    print("   Recitation from 'MuazAhmad7/Surah_Ikhlas-Labeled_Dataset' (Hugging Face), CC-BY-4.0.")
    print("\nTip: target one word precisely using the energy profile above, e.g.:")
    print("   python3 fetch_and_render_alikhlas.py --verse 4 --start 4.1 --end 5.0 --wet 0.8 --decay 0.5")

if __name__ == "__main__":
    main()

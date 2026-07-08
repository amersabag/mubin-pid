#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
download_bg_sounds.py
============================================================
Downloads multiple free background-sound options for each suggested category,
from Freesound.org via its official API. Uses HQ preview MP3s (directly
downloadable with just an API token — no OAuth needed), which are perfect for
background beds.

GET A FREE API TOKEN (1 minute):
   1. Sign up at https://freesound.org
   2. Go to https://freesound.org/apiv2/apply/  -> create a key
   3. Copy the "API key" (a.k.a. token)

RUN:
   FREESOUND_TOKEN=your_key  python3 download_bg_sounds.py
   # or:
   python3 download_bg_sounds.py --token your_key --per-category 4

OPTIONS:
   --license cc0        (default) only Creative Commons 0 = no attribution needed
   --license by         also allow Attribution (writes ATTRIBUTION.txt to credit)
   --per-category 4     how many options to grab per sound
   --out bg_sounds      output folder

PIXABAY: sound effects have no public API. To include Pixabay files, open the
pages, click Download, then drop the mp3s into the matching bg_sounds/<cat>/ folder.
============================================================
"""
import os, sys, json, time, argparse, urllib.request, urllib.parse

CATEGORIES = {
    # attention / pedagogical cues
    "tongue_click": "tongue click mouth",
    "prayer_beads": "prayer beads",
    "wood_click":   "wood click tick",
    "bell_chime":   "bell chime single",
    "page_turn":    "page turn paper",
    # evocative ambiences
    "birds":        "birds chirping forest",
    "waterfall":    "waterfall",
    "water_flow":   "flowing water stream",
    "rain":         "rain ambience",
    "wind_breeze":  "wind breeze",
    "desert_wind":  "desert wind",
    "thunder":      "distant thunder rumble",
    "sea_waves":    "ocean waves sea",
    "bees":         "bees buzzing",
    "cave":         "cave water drip ambience",
}

LICENSE_FILTER = {
    "cc0": 'license:"Creative Commons 0"',
    "by":  '(license:"Creative Commons 0" OR license:"Attribution")',
}

API = "https://freesound.org/apiv2/search/text/"

def http_get(url, token=None):
    req = urllib.request.Request(url, headers={
        "User-Agent": "bg-sound-fetcher/1.0",
        **({"Authorization": f"Token {token}"} if token else {})
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def search(query, token, lic, n):
    params = {
        "query": query,
        "filter": LICENSE_FILTER[lic],
        "fields": "id,name,username,license,url,previews,duration",
        "sort": "downloads_desc",
        "page_size": str(max(n, 5)),
    }
    url = API + "?" + urllib.parse.urlencode(params)
    data = json.loads(http_get(url, token))
    return data.get("results", [])[:n]

def safe(s):
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in s)[:60]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=os.environ.get("FREESOUND_TOKEN"))
    ap.add_argument("--per-category", type=int, default=4)
    ap.add_argument("--license", choices=["cc0", "by"], default="cc0")
    ap.add_argument("--out", default="bg_sounds")
    a = ap.parse_args()
    if not a.token:
        sys.exit("ERROR: no API token. Get one at https://freesound.org/apiv2/apply/ "
                 "then: FREESOUND_TOKEN=key python3 download_bg_sounds.py")

    os.makedirs(a.out, exist_ok=True)
    attributions = []
    total = 0
    for cat, query in CATEGORIES.items():
        d = os.path.join(a.out, cat); os.makedirs(d, exist_ok=True)
        try:
            results = search(query, a.token, a.license, a.per_category)
        except Exception as e:
            print(f"[{cat}] search failed: {e}"); continue
        print(f"[{cat}] '{query}': {len(results)} result(s)")
        for r in results:
            prev = (r.get("previews") or {}).get("preview-hq-mp3")
            if not prev:
                continue
            fn = f"{r['id']}_{safe(r['name'])}.mp3"
            path = os.path.join(d, fn)
            try:
                data = http_get(prev)                 # preview URLs are public
                with open(path, "wb") as f: f.write(data)
                total += 1
                print(f"    ok  {fn}  ({r.get('duration',0):.1f}s, {r['license'].split('/')[-2] if '/' in r['license'] else r['license']})")
                if "publicdomain/zero" not in r["license"]:
                    attributions.append(f"{cat}/{fn} : \"{r['name']}\" by {r['username']} — {r['url']} — {r['license']}")
                time.sleep(0.3)                        # be gentle on the API
            except Exception as e:
                print(f"    skip {fn}: {e}")
    if attributions:
        with open(os.path.join(a.out, "ATTRIBUTION.txt"), "w", encoding="utf-8") as f:
            f.write("Credit these sounds (CC-BY) wherever used:\n\n" + "\n".join(attributions))
        print(f"\nWrote ATTRIBUTION.txt for {len(attributions)} CC-BY file(s).")
    print(f"\nDone: {total} files in ./{a.out}/  (CC0 files need no attribution)")
    print("Pick the ones you like, rename to e.g. birds.wav/click.wav, and send them over to render behind the marked word.")

if __name__ == "__main__":
    main()

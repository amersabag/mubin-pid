# -*- coding: utf-8 -*-
import os, re
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)

AR = "Amiri,'Scheherazade New','Noto Naskh Arabic','Geeza Pro','Segoe UI',Tahoma,sans-serif"
UI = "'Segoe UI','Noto Sans Arabic',Tahoma,sans-serif"
P = dict(txt="#2C2C2A", sec="#5F5E5A", mut="#888780", bd="#D3D1C7", surf="#FFFFFF", page="#FAF9F5",
         blue="#185FA5", blueBg="#E6F1FB", green="#3B6D11", greenBg="#EAF3DE",
         gray="#5F5E5A", grayBg="#F1EFE8", purple="#534AB7", purpleBg="#EEEDFE",
         amber="#854F0B", amberBg="#FAEEDA")
FAM = {"blue":(P["blue"],P["blueBg"]),"green":(P["green"],P["greenBg"]),"gray":(P["gray"],P["grayBg"]),
       "purple":(P["purple"],P["purpleBg"]),"amber":(P["amber"],P["amberBg"])}
_HAR = re.compile(r'[ً-ْٰـ]')
def blen(w): return max(1, len(_HAR.sub('', w)))

def head(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="{UI}"><rect x="0" y="0" width="{w}" height="{h}" rx="14" fill="{P["page"]}"/>')

def T(x, y, s, size=14, fill=None, anchor="middle", weight="400", fam=UI):
    fill = fill or P["txt"]
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'dominant-baseline="central" font-family="{fam}" font-weight="{weight}" direction="rtl">{s}</text>')

def box(x, y, w, h, fill=None, stroke=None, rx=12, op=None):
    o = f' fill-opacity="{op}"' if op is not None else ''
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill or P["surf"]}" '
            f'stroke="{stroke or P["bd"]}" stroke-width="1"{o}/>')

def band(x, y, w, h, color, op=0.4, rx=None):
    rx = h/2 if rx is None else rx
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}" fill-opacity="{op}"/>'

def dot(cx, cy, fam, r=13):
    st, bg = FAM[fam]
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{bg}" stroke="{st}" stroke-width="1.2"/>'

def ayah_fit(words, box_x, box_w, cy, size=24, h=46, gap=13, pad=22):
    """Right-to-left chips, auto-scaled so the whole ayah fits inside [box_x, box_x+box_w]."""
    def ws_at(sz): return [max(52, blen(w)*sz*0.72 + 22) for w in words]
    ws = ws_at(size); total = sum(ws) + gap*(len(words)-1); avail = box_w - 2*pad
    if total > avail:
        size *= avail/total; ws = ws_at(size); total = sum(ws) + gap*(len(words)-1)
    svg = ""; centers = []; x = box_x + box_w - pad
    for wd, wpx in zip(words, ws):
        cx = x - wpx/2
        svg += box(cx-wpx/2, cy-h/2, wpx, h, rx=10) + T(cx, cy, wd, size, fam=AR)
        centers.append(cx); x -= (wpx + gap)
    return svg, centers, ws

def check(name, svg, W, H, m=6):
    probs = []
    for mm in re.finditer(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"', svg):
        x, y, w, h = map(float, mm.groups())
        if x == 0 and y == 0: continue
        if x < m or y < m or x+w > W-m or y+h > H-m: probs.append(("rect", round(x), round(y), round(w), round(h)))
    for mm in re.finditer(r'<circle cx="([-\d.]+)" cy="([-\d.]+)" r="([-\d.]+)"', svg):
        cx, cy, r = map(float, mm.groups())
        if cx-r < m or cy-r < m or cx+r > W-m or cy+r > H-m: probs.append(("circle", round(cx), round(cy), round(r)))
    print(("  CLIP " if probs else "  ok  ") + name, probs if probs else "")
    return probs

def save(name, body, W, H):
    check(name, body, W, H)
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(body + "</svg>")

FAT5 = ["إِيَّاكَ", "نَعْبُدُ", "وَإِيَّاكَ", "نَسْتَعِينُ"]

# ---------- 01 modes ----------
W, H = 760, 300; s = head(W, H)
s += T(W/2, 28, "الأوضاع: القراءة الخاشعة ↔ الدراسة", 18, P["txt"], weight="500")
s += T(722, 60, "وضع القراءة الخاشعة (بلا علامات)", 13, P["sec"], anchor="end")
s += box(30, 72, 700, 68)
a, _, _ = ayah_fit(FAT5, 30, 700, 106, size=22, h=42); s += a
s += T(722, 158, "وضع الدراسة", 13, P["sec"], anchor="end")
s += box(30, 170, 700, 98)
a, cen, ws = ayah_fit(FAT5, 30, 700, 214, size=22, h=44);
s += f'<rect x="708" y="188" width="6" height="52" rx="3" fill="{P["greenBg"]}" stroke="{P["green"]}"/>'
s += band(cen[1]-ws[1]/2, 232, ws[1], 7, P["blue"], 0.5)
s += a
s += dot(cen[0], 186, "blue", 10) + dot(cen[3], 186, "purple", 10)
s += T(W/2, 285, "علامات محيطية فوق الكلمات + خطّ سُفلي + شريط المُحكَم الهامشي", 12, P["mut"])
save("01_modes.svg", s, W, H)

# ---------- 02 under-text line ----------
W, H = 760, 250; s = head(W, H)
s += T(W/2, 30, "الخطّ السُّفلي شبه الشفّاف تحت الكلمة", 18, P["txt"], weight="500")
s += box(40, 66, 680, 96)
a, cen, ws = ayah_fit(FAT5, 40, 680, 114, size=25, h=52)
for cx, w in zip(cen, ws): s += band(cx-w/2, 134, w, 8, P["blue"], 0.3)
s += a
s += T(W/2, 208, "يُرسَم خلف الحروف بشفافية (Alpha) فلا يحجب النص أو التشكيل", 12.5, P["mut"])
save("02_undertext_line.svg", s, W, H)

# ---------- 03 family glyphs ----------
W, H = 760, 250; s = head(W, H)
s += T(W/2, 30, "علامات العائلات فوق الكلمات + شريط المُحكَم", 18, P["txt"], weight="500")
s += box(40, 64, 680, 98)
s += f'<rect x="706" y="82" width="6" height="62" rx="3" fill="{P["greenBg"]}" stroke="{P["green"]}"/>'
a, cen, ws = ayah_fit(FAT5, 40, 680, 116, size=24, h=50); s += a
s += dot(cen[0], 82, "blue") + dot(cen[2], 82, "gray") + dot(cen[3], 82, "purple")
s += T(W/2, 208, "أزرق: فهم لغوي — بنفسجي: تطبيق — رمادي: متشابه — الأخضر: مِرساة المُحكَم", 12, P["mut"])
save("03_family_glyphs.svg", s, W, H)

# ---------- 04 legend ----------
W, H = 560, 350; s = head(W, H)
s += T(W/2, 34, "مفتاح عائلات العلامات", 18, P["txt"], weight="500")
rows = [("blue", "فهم لغوي", "تدفّق المعنى، المتكلّم، الالتفات، انزياح الدلالة"),
        ("green", "مُحكَم", "مِرساة: ابْنِ فهمك وعملك هنا"),
        ("gray", "متشابه", "تريّث: غيب مطلق أو إحالة إلى المُحكَم"),
        ("purple", "تطبيق", "دعاء، ذكر، محاسبة، عادة، تفاعل"),
        ("amber", "أدلة وحوار", "إعجاز، نبوءة، دفاع (اختياري)")]
y = 66
for fam, t, d in rows:
    cy = y + 23
    s += box(30, y, 500, 46, rx=10)
    s += dot(503, cy, fam)
    s += T(474, cy-9, t, 14.5, P["txt"], anchor="end", weight="500")
    s += T(474, cy+11, d, 11.5, P["sec"], anchor="end")
    y += 54
save("04_legend.svg", s, W, H)

# ---------- 05 touch reveal list ----------
W, H = 620, 350; s = head(W, H)
s += T(W/2, 30, "اللمس يكشف قائمة العلامات (قد يحمل الموضع أكثر من واحدة)", 15, P["txt"], weight="500")
s += box(40, 54, 540, 66)
s += T(W/2, 82, "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ", 28, P["txt"], fam=AR)
s += band(235, 100, 150, 8, P["blue"], 0.4)
def row(y, fam, t, d, pct=None):
    cy = y + 27
    o = box(40, y, 540, 54, rx=10) + dot(548, cy, fam)
    o += T(518, cy-10, t, 14, P["txt"], anchor="end", weight="500")
    o += T(518, cy+11, d, 11.5, P["sec"], anchor="end")
    if pct: o += T(70, cy, pct, 11, P["mut"], anchor="start")
    return o
s += row(140, "blue", "الرحمٰن مقابل الرحيم", "رحمتان مختلفتان في السعة — يُظنّان كلمة واحدة", "71٪ خطأ")
s += row(206, "purple", "اسم من أسماء الله", "أضِفه إلى وردك من الذكر والدعاء")
s += T(W/2, 306, "مرتّبة بحسب نسبة الخطأ — التوسيع: لمحة ← مصدر ← اختبرني ← محادثة", 11.5, P["mut"])
save("05_touch_reveal_list.svg", s, W, H)

# ---------- 06 word sync ----------
W, H = 760, 250; s = head(W, H)
s += T(W/2, 30, "المزامنة كلمة بكلمة: «المتلوّة الآن» مقابل «كلمة معلَّمة»", 16, P["txt"], weight="500")
s += box(40, 60, 680, 92)
a, cen, ws = ayah_fit(FAT5, 40, 680, 106, size=24, h=50)
s += box(cen[1]-ws[1]/2-5, 81, ws[1]+10, 50, fill=P["grayBg"], stroke=P["mut"], rx=10)
s += a
s += dot(cen[0], 81, "blue", 10)
s += band(cen[0]-ws[0]/2, 128, ws[0], 8, P["blue"], 0.55)
s += box(120, 188, 20, 14, fill=P["grayBg"], stroke=P["mut"], rx=4)
s += T(160, 195, "= موضع التلاوة (محايد متحرّك)", 12, P["sec"], anchor="start")
s += band(468, 190, 20, 9, P["blue"], 0.55)
s += T(508, 195, "= كلمة معلَّمة (خطّ ملوّن يشتدّ)", 12, P["sec"], anchor="start")
save("06_word_sync.svg", s, W, H)

# ---------- 07 three axes ----------
W, H = 760, 300; s = head(W, H)
s += T(W/2, 28, "محاور التحكّم الثلاثة (يضبطها المستخدم استقلالًا)", 18, P["txt"], weight="500")
axes = [("الكثافة البصرية", ["لا شيء", "خطّ موحّد", "لون العائلة", "رموز+عناوين"], 1),
        ("الصوت/المقاطعة", ["صامت", "نبض لمسي", "ملخّص عند الوقفات", "روبوت مرشد"], 1),
        ("عمق الكشف", ["لمحة", "مصدر", "اختبرني", "محادثة"], 0)]
y = 58
for title, rungs, on in axes:
    s += T(724, y+28, title, 13.5, P["txt"], anchor="end", weight="500")
    bx, bw, gap = 34, 148, 10
    for i, r in enumerate(rungs):
        st, bg = (P["blue"], P["blueBg"]) if i == on else (P["bd"], P["surf"])
        fx = bx + i*(bw+gap)
        s += box(fx, y+8, bw, 40, fill=bg, stroke=st, rx=8)
        s += T(fx+bw/2, y+28, r, 12.5, P["blue"] if i == on else P["sec"])
    y += 78
save("07_three_axes.svg", s, W, H)

# ---------- 08 margin spine ----------
W, H = 640, 320; s = head(W, H)
s += T(W/2, 30, "الشريط الهامشي: المُحكَم والمتشابه بأنواعه", 16, P["txt"], weight="500")
items = [("green", "مُحكَم", "مِرساة الفهم والعمل — أمّ الكتاب"),
         ("gray", "متشابه: غيب مطلق", "الحروف المقطّعة، الساعة، الروح — تريّث"),
         ("gray", "متشابه: قابل للبيان", "إحالة إلى المُحكَم المُبيِّن له"),
         ("gray", "متشابه: منطقة التأويل", "الصفات — عدسات موسومة اختيارية فقط")]
y = 56
for fam, t, d in items:
    st, bg = FAM[fam]; cy = y + 27
    s += box(40, y, 520, 54, rx=10)
    s += f'<rect x="568" y="{y}" width="7" height="54" rx="3.5" fill="{bg}" stroke="{st}"/>'
    s += T(540, cy-10, t, 14, P["txt"], anchor="end", weight="500")
    s += T(540, cy+11, d, 11.5, P["sec"], anchor="end")
    y += 62
save("08_margin_spine.svg", s, W, H)

print("done")

# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont, features
RAQM = ImageFont.Layout.RAQM if features.check('raqm') else ImageFont.Layout.BASIC
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "fonts"); OUT = os.path.join(HERE, "images")
os.makedirs(OUT, exist_ok=True)
AR  = os.path.join(FD, "Amiri_400Regular.ttf")
UI  = os.path.join(FD, "Cairo_400Regular.ttf");  UI = UI if os.path.exists(UI) else AR
UIB = os.path.join(FD, "Cairo_600SemiBold.ttf"); UIB = UIB if os.path.exists(UIB) else AR

PAGE="#FAF9F5"; CARD="#FFFFFF"; BORD="#E4E1D9"; TP="#2B2B29"; TS="#5F5E5A"; TM="#9A9992"
FAM={"blue":("#E6F1FB","#185FA5"),"green":("#EAF3DE","#3B6D11"),"gray":("#F1EFE8","#7F7E78"),
     "purple":("#EEEDFE","#534AB7"),"amber":("#FAEEDA","#854F0B")}
SOLID={"green":"#639922","gray":"#B4B2A9"}
BAND={"blue":(24,95,165),"green":(59,109,17)}
S=2
def px(v): return int(round(v*S))
_fc={}
def F(path,size):
    k=(path,px(size))
    if k not in _fc: _fc[k]=ImageFont.truetype(path,px(size),layout_engine=RAQM)
    return _fc[k]
def measure(s,size,path=AR): return F(path,size).getlength(s)/S
def new(w,h):
    im=Image.new("RGBA",(px(w),px(h)),PAGE); return im, ImageDraw.Draw(im), w, h
def rrect(d,x,y,w,h,r,fill,outline=None,ow=1):
    d.rounded_rectangle([px(x),px(y),px(x+w),px(y+h)],radius=px(r),fill=fill,outline=outline,width=(px(ow) if outline else 1))
def circ(d,cx,cy,r,fill,outline=None,ow=1):
    d.ellipse([px(cx-r),px(cy-r),px(cx+r),px(cy+r)],fill=fill,outline=outline,width=max(1,px(ow)))
def band(d,x,y,w,h,rgb,a=110):
    d.rounded_rectangle([px(x),px(y),px(x+w),px(y+h)],radius=px(h/2),fill=(rgb[0],rgb[1],rgb[2],a))
def T(d,x,y,s,size,fill,path=UI,anchor="mm"):
    d.text((px(x),px(y)),s,font=F(path,size),fill=fill,anchor=anchor,direction="rtl")
def save(im,name):
    bg=Image.new("RGB",im.size,PAGE); bg.paste(im,mask=im.split()[3]); bg.save(os.path.join(OUT,name)); print("wrote",name)

def ayah(d,words,bx,bw,cy,size,h,gap=13,pad=22,align="right",hi=None):
    def W(sz): return [measure(w,sz)+22 for w in words]
    ws=W(size); tot=sum(ws)+gap*(len(words)-1); avail=bw-2*pad
    if tot>avail: size*=avail/tot; ws=W(size); tot=sum(ws)+gap*(len(words)-1)
    xr=(bx+bw/2+tot/2) if align=="center" else (bx+bw-pad)
    x=xr; cen=[]
    for i,(w,wpx) in enumerate(zip(words,ws)):
        cx=x-wpx/2
        if hi is not None and i==hi: rrect(d,cx-wpx/2,cy-h/2,wpx,h,10,FAM["gray"][0],SOLID["gray"],2)
        else: rrect(d,cx-wpx/2,cy-h/2,wpx,h,10,CARD,BORD,1)
        T(d,cx,cy,w,size,TP,AR); cen.append((cx,wpx)); x-=wpx+gap
    return cen

FAT=["إِيَّاكَ","نَعْبُدُ","وَإِيَّاكَ","نَسْتَعِينُ"]

# 01 modes
im,d,W,H=new(760,300)
T(d,W/2,30,"الأوضاع: القراءة الخاشعة — الدراسة",18,TP,UIB)
T(d,722,60,"وضع القراءة الخاشعة (بلا علامات)",13,TS,UI,anchor="rm")
rrect(d,30,72,700,66,12,CARD,BORD); ayah(d,FAT,30,700,105,24,44)
T(d,722,158,"وضع الدراسة",13,TS,UI,anchor="rm")
rrect(d,30,170,700,98,12,CARD,BORD)
cen=ayah(d,FAT,30,700,214,24,44)
rrect(d,704,188,6,52,3,FAM["green"][0],FAM["green"][1],1)
band(d,cen[1][0]-cen[1][1]/2,233,cen[1][1],7,BAND["blue"],130)
circ(d,cen[0][0],186,10,FAM["blue"][0],FAM["blue"][1],1); circ(d,cen[3][0],186,10,FAM["purple"][0],FAM["purple"][1],1)
T(d,W/2,286,"علامات محيطية فوق الكلمات + خطّ سُفلي + شريط المُحكَم الهامشي",12,TM,UI)
save(im,"01_modes.png")

# 02 undertext
im,d,W,H=new(760,230)
T(d,W/2,30,"الخطّ السُّفلي شبه الشفّاف تحت الكلمة",18,TP,UIB)
rrect(d,40,64,680,92,12,CARD,BORD)
cen=ayah(d,FAT,40,680,110,26,52)
for cx,w in cen: band(d,cx-w/2,130,w,8,BAND["blue"],90)
T(d,W/2,192,"يُرسَم خلف الحروف بشفافية فلا يحجب النص أو التشكيل",12,TM,UI)
save(im,"02_undertext_line.png")

# 03 glyphs
im,d,W,H=new(760,230)
T(d,W/2,30,"علامات العائلات فوق الكلمات + شريط المُحكَم",18,TP,UIB)
rrect(d,40,62,680,94,12,CARD,BORD)
rrect(d,700,80,6,58,3,FAM["green"][0],FAM["green"][1],1)
cen=ayah(d,FAT,40,680,112,25,50)
circ(d,cen[0][0],80,13,FAM["blue"][0],FAM["blue"][1],1)
circ(d,cen[2][0],80,13,FAM["gray"][0],FAM["gray"][1],1)
circ(d,cen[3][0],80,13,FAM["purple"][0],FAM["purple"][1],1)
T(d,W/2,194,"أزرق: فهم — بنفسجي: تطبيق — رمادي: متشابه — الأخضر: مِرساة المُحكَم",12,TM,UI)
save(im,"03_family_glyphs.png")

# 04 legend
im,d,W,H=new(560,360)
T(d,W/2,34,"مفتاح عائلات العلامات",18,TP,UIB)
rows=[("blue","فهم لغوي","تدفّق المعنى، المتكلّم، الالتفات، انزياح الدلالة"),
      ("green","مُحكَم","مِرساة: ابْنِ فهمك وعملك هنا"),
      ("gray","متشابه","تريّث: غيب مطلق أو إحالة إلى المُحكَم"),
      ("purple","تطبيق","دعاء، ذكر، محاسبة، عادة، تفاعل"),
      ("amber","أدلة وحوار","إعجاز، نبوءة، دفاع (اختياري)")]
y=64
for fam,t,dd in rows:
    cy=y+23; rrect(d,30,y,500,46,12,CARD,BORD)
    circ(d,503,cy,13,FAM[fam][0],FAM[fam][1],1)
    T(d,474,cy-9,t,14.5,TP,UIB,anchor="rm"); T(d,474,cy+11,dd,11.5,TS,UI,anchor="rm"); y+=54
save(im,"04_legend.png")

# 05 reveal
im,d,W,H=new(620,360)
T(d,W/2,30,"اللمس يكشف قائمة العلامات (قد يحمل الموضع أكثر من واحدة)",15,TP,UIB)
rrect(d,40,52,540,66,12,CARD,BORD)
cen=ayah(d,["بِسْمِ","اللَّهِ","الرَّحْمَٰنِ","الرَّحِيمِ"],40,540,85,26,44,align="center")
band(d,cen[2][0]-cen[2][1]/2+6,106,cen[2][1]-12,8,BAND["blue"],150)
T(d,560,132,"مرتّبة بحسب نسبة الخطأ — الأكثر التباسًا أعلى",11.5,TM,UI,anchor="rm")
def lrow(y,fam,t,dd,pct=None):
    cy=y+27; rrect(d,40,y,540,54,12,CARD,BORD); circ(d,548,cy,13,FAM[fam][0],FAM[fam][1],1)
    T(d,518,cy-10,t,14,TP,UIB,anchor="rm"); T(d,518,cy+11,dd,11.5,TS,UI,anchor="rm")
    if pct: T(d,72,cy,pct,11,TM,UI,anchor="lm")
lrow(150,"blue","الرحمٰن مقابل الرحيم","رحمتان مختلفتان في السعة — يُظنّان كلمة واحدة","٧١٪ خطأ")
lrow(214,"purple","اسم من أسماء الله","أضِفه إلى وردك من الذكر والدعاء")
T(d,W/2,314,"التوسيع يفتح: لمحة ثم مصدر ثم اختبرني ثم محادثة",11.5,TM,UI)
save(im,"05_touch_reveal_list.png")

# 06 sync
im,d,W,H=new(760,240)
T(d,W/2,30,"المزامنة كلمة بكلمة: «المتلوّة الآن» مقابل «كلمة معلَّمة»",16,TP,UIB)
rrect(d,40,58,680,90,12,CARD,BORD)
cen=ayah(d,FAT,40,680,104,24,48,hi=1)
band(d,cen[0][0]-cen[0][1]/2,126,cen[0][1],8,BAND["blue"],150)
circ(d,cen[0][0],80,10,FAM["blue"][0],FAM["blue"][1],1)
rrect(d,150,189,22,14,4,FAM["gray"][0],SOLID["gray"],1); T(d,185,196,"الكلمة المتلوّة الآن",12,TS,UI,anchor="lm")
band(d,462,191,22,9,BAND["blue"],150); T(d,497,196,"الكلمة المعلَّمة",12,TS,UI,anchor="lm")
save(im,"06_word_sync.png")

# 07 axes
im,d,W,H=new(760,300)
T(d,W/2,28,"محاور التحكّم الثلاثة (يضبطها المستخدم استقلالًا)",18,TP,UIB)
axes=[("الكثافة البصرية — كم ترى",["لا شيء","خطّ موحّد","لون العائلة","رموز+عناوين"],1),
      ("الصوت — كم يقاطع",["صامت","نبض لمسي","ملخّص عند الوقفات","روبوت مرشد"],1),
      ("عمق الكشف — كم يعمّق اللمس",["لمحة","مصدر","اختبرني","محادثة"],0)]
ty=60
for title,rungs,on in axes:
    T(d,724,ty+4,title,13.5,TP,UIB,anchor="rm")
    bx,bw,gap=34,163,10
    for i,r in enumerate(rungs):
        fx=bx+i*(bw+gap)
        if i==on: rrect(d,fx,ty+18,bw,40,8,FAM["blue"][0],FAM["blue"][1],1); T(d,fx+bw/2,ty+38,r,12.5,FAM["blue"][1],UI)
        else: rrect(d,fx,ty+18,bw,40,8,CARD,BORD,1); T(d,fx+bw/2,ty+38,r,12.5,TS,UI)
    ty+=80
save(im,"07_three_axes.png")

# 08 spine
im,d,W,H=new(620,330)
T(d,W/2,30,"الشريط الهامشي: المُحكَم والمتشابه بأنواعه",16,TP,UIB)
items=[("green","مُحكَم","مِرساة الفهم والعمل — أمّ الكتاب"),
       ("gray","متشابه: غيب مطلق","الحروف المقطّعة، الساعة، الروح — تريّث"),
       ("gray","متشابه: قابل للبيان","إحالة إلى المُحكَم المُبيِّن له"),
       ("gray","متشابه: منطقة التأويل","الصفات — عدسات موسومة اختيارية فقط")]
y=56
for fam,t,dd in items:
    cy=y+27; rrect(d,558,y,6,54,3,SOLID.get(fam,SOLID["gray"]) if fam=="gray" else FAM["green"][1])
    rrect(d,40,y,510,54,12,CARD,BORD)
    T(d,525,cy-10,t,14,TP,UIB,anchor="rm"); T(d,525,cy+11,dd,11.5,TS,UI,anchor="rm"); y+=62
save(im,"08_margin_spine.png")
print("ALL DONE")

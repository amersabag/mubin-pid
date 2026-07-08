# مُبِين — حزمة وثيقة بدء المشروع (PID Package)

منصّة العلامات لفهم القرآن الكريم وتطبيقه. هذه الحزمة تحتوي كل مخرجات المشروع القابلة لإعادة الإنتاج.

## المخرجات (Deliverables)

- **presentation.html** — **المصدر الموثوق الوحيد لمشروع مُبِين**: العرض الكامل (٤٣ شريحة) بصيغة reveal.js مع صوت خارجي يعمل في أي متصفح. التفاصيل الموسّعة (خطة المراحل بالمخرجات ومعايير الخروج، تفاصيل نظام التصميم، جدول إيماءات السمّاعات، قوائم الأصوات الخلفية، المسرد) محفوظة في **ملاحظات المتحدّث** — اضغط **S** في المتصفح لعرضها.
- **Terms_of_Service_Mubin.md** — مسودة شروط الخدمة (Markdown) مع علامات المراجعة القانونية.

## تشغيل العرض HTML

```bash
cd Mubin_PID
python3 -m http.server 8000
#  http://localhost:8000/presentation.html
#  نفق:  cloudflared tunnel --url http://localhost:8000
```
reveal.js يُحمَّل من CDN (يلزم اتصال إنترنت)؛ كل الصور والصوت محلية ونسبية.

## المجلدات

- `images/` — ٨ صور توضيحية (PNG + SVG).
- `audio/` — عيّنات التأثير المحايدة (01–06).
- `reverb_effects/` — مجموعات أمثلة أنواع الـ Reverb (١٠ أنواع × ٤ أنماط).
- `reverb_sets/` — مجموعات (room/plate/hall/cathedral × ٤ أنماط).
- `bg_examples/` — أمثلة الصوت الخلفي خلف الكلمة (١٥ نوعًا).
- `ex0…ex4_*.wav`, `alikhlas_*` — عيّنات سورة الإخلاص الحقيقية ومخرجاتها.
- `fonts/` — خطوط Amiri وCairo (لازمة لإعادة توليد الصور).

## إعادة الإنتاج (Regeneration)

```bash
pip install Pillow arabic-reshaper python-bidi numpy soundfile huggingface_hub

python3 gen_images.py            # يولّد الصور PNG في images/
python3 build_html.py            # يبني presentation.html
python3 mix_bg.py                # يولّد bg_examples/ (يحتاج bg_sounds/)
python3 render_effect_sets.py    # يولّد reverb_effects/
python3 fetch_and_render_alikhlas.py  # يجلب تلاوة الإخلاص وينتج المزامنة
```

## ملاحظات مهمة

- **الأصوات الخام** `bg_sounds/` (≈٢٣٩ ميغابايت) غير مضمّنة لتوفير المساحة؛ أعِد جلبها بـ `download_bg_sounds.py` (تحتاج مفتاح Freesound API).
- **تلاوة سورة الإخلاص** من `MuazAhmad7/Surah_Ikhlas-Labeled_Dataset` (Hugging Face) برخصة **CC-BY-4.0** (تتطلّب الإسناد).
- **الأصوات الخلفية** من Freesound برخصة **CC0** (لا تتطلّب إسنادًا).
- **تنبيه شرعي:** تأثير الـ Reverb والأصوات الخلفية على التلاوة الحقيقية لا يُطبَّق إلا باعتماد شرعي وموافقة القارئ (القسم ١٠ في الوثيقة). المقاطع المحايدة الحالية للتوضيح فقط.

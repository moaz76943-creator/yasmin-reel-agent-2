# طريقة دوت الفعلية: المونتاج خطوة بخطوة
الإصدار 31 ديسمبر 2026. المصدران المرجعيان المعتمدان DOT-053 وDOT-054. لا تكرر موضوعهما في النشر.

## 1. ماذا أفعل فعليًا؟
لا يوجد محرر فيديو سري داخل ChatGPT. أستخدمه لاختيار الفكرة، البحث، الإخراج، توليد الصور الأصلية عندما تتاح، وكتابة كود المشاهد. جميع الرندرات الفعلية هنا على Linux CPU سحابي. Givemotion وChromium headless يلتقطان كل فريم عند الزمن المحدد بـgm.onFrame(t)، وFFmpeg/libass يدمجان المسار المرئي مع الصوت الحقيقي والكابشن. الحركة الحالية photo-led: صور فوتوغرافية وطبقات منفصلة، حركات CSS 3D، مقارنة حالات وإضاءة وتحريك جسم وفق المعنى. ليست كل لقطة مجسم Three.js، ولا أستخدم Remotion أو Blender أو Pillow أو zoompan وحده. جودة الصورة وحدها لا تكفي؛ المونتاج مبرمج ومفحوص لقطة لقطة.

## 2. ابدأ من المكان الصحيح في كل مستودع
الفرع المعزول dot/studio-repro-20261231، المجلد studio/dot-reproduction/live-engine:
- dot-studio-source: المحرك والإنتاج الحالي.
- dot-muse-repro-starter: المرجع التاريخي المقفل للفرن والخريطة، لا تغير LOCK.
- bootstrap: تحقق من البيئة وأقفل التبعيات.
- automation: تشغيل دورة الرندر والفحص دون نشر.
- skills/dot-photo-led-production: هذا الدليل والاختبار.
كل مستودع يحتفظ بقائمة حصرية script-queue/MY-SCRIPTS.json. ممنوع تكرار موضوع دوت أو بقية Muse، لا تغير main القديم أو ملفات التطبيق.

## 3. تهيئة ثابتة مرة واحدة
Linux x86_64 CPU، Node v24.24.0، FFmpeg 7.1.6-0+deb13u1، Python 3.12.16، font Arial Bold الفعلي Liberation Sans وMontserrat 700 Bold. لا إصدار latest. من live-engine:
~~~
CACHE="$HOME/.dot-reels-runtime"
python3 bootstrap/bootstrap.py --cache "$CACHE" --report runtime-check.json
# إذا ناقص فقط:
python3 bootstrap/bootstrap.py --cache "$CACHE" --install --install-deps --report runtime-check.json
export DOT_DEPS="$CACHE/deps"
export DOT_CHROMIUM_ARCHIVE="$CACHE/renderer-runtime-cache/sparticuz-chromium-141.0.0.tgz"
export DOT_WHISPER_MODEL="$CACHE/models/whisper-tiny-en"
export DOT_KOKORO_RUNTIME="$CACHE/kokoro-native-lab"
~~~
ثمانية ملفات مثبتة المصدر والبصمة، نحو 442MB مرة واحدة. لا مفاتيح في Git.

## 4. إثبات نفس المحرك الحقيقي أولًا
نزّل المصدر المعتمد من المستودع الخاص، لا ترفعه لعامة:
~~~
gh api -H 'Accept: application/vnd.github.raw+json' repos/moaz76943-creator/approved-reels-archive/contents/dot-reproduction-fixtures/2026-12-31/Dot-Screen-Colors-054-source.zip > /tmp/dot-054.zip
gh api -H 'Accept: application/vnd.github.raw+json' repos/moaz76943-creator/approved-reels-archive/contents/dot-reproduction-fixtures/2026-12-31/Dot-Noise-Cancellation-053-source.zip > /tmp/dot-053.zip
python3 skills/dot-photo-led-production/scripts/fixture_probe.py --engine "$PWD/dot-studio-source" --bundle /tmp/dot-054.zip --fixture DOT-054 --job /tmp/dot-proof-054-001
python3 skills/dot-photo-led-production/scripts/fixture_probe.py --engine "$PWD/dot-studio-source" --bundle /tmp/dot-053.zip --fixture DOT-053 --job /tmp/dot-proof-053-001
~~~
هذا يستخرج فقط HTML والأصول المقفلة بالبصمة، يعمل 60 فريمًا صامتًا فعليًا 1080/30fps worker1 beginframe no-cache، يحفظ probe.mp4 وreceipt.json. دوت قاس مرتين تطابق SHA: 053 = 0a1499f060ca8fac6dea50c5449cb0c4d25e22894c7956bf201d5dcb4ab3e7f6، 054 = eb8a618e45c7028a6ae4d4544d535bd47e2b29186b7dd6e79654521d2af98062. اختلاف SHA قد يكون ترميزًا أو بيئة مختلفة، لا دليل فشل كل الصورة؛ لكن الحالة HOLD حتى تحليل الفريمات. فحص المرجع ليس إنتاج ريلز أو نشرًا. ارفع إيصال التنفيذ الفعلي، لا تعبّئ بصمة دوت بدل بصمتك.

## 5. كيف أختار وأكتب وأصمم؟
1) الفكرة مشكلة مفيدة، لا معلومة تافهة. مصدر رسمي فعلي، وعد صغير واضح، مثال يومي ونتيجة Viewer action. افحص سجل التخصيص ومنشوراتك قبل الحجز.
2) نص 60–75 كلمة تقريبًا، إنجليزي فقط، جمل قصيرة، لا تضخيم أو ضمان نتيجة. ترجم بالعربية للمراجعة. كل جملة تقابل حدثًا بصريًا. أول 2ث جملة قصيرة وفعل أو تغير عكس المتوقع؛ جرب ثلاث لقطات فعلية مع الصوت. لا تثق بقياس وجود الملف فقط.
3) اصنع 5–9 أصلًا مختلفًا عالي الجودة حسب المشهد. صور طبيعية، لا بشر/أيدي/أحياء/محظورات/نص محروق. افحص كل صورة كاملاً ومصغرة. عينة خاطئة توقف نفسها فقط؛ بدل المشهد إذا فشل التخمين مرتين. خذ لقطة كاملة وماكرو ونسخة شفافة ومقارنة قبل/بعد عند الحاجة. لا تزعم أن صورتين تولدتا منفصلتين تمثلان تجربة متطابقة؛ قارن بوصف "illustrative".
4) في كل HTML مشهد مستقل. await الصور عبر gm.wait. زمن ثابت gm.onFrame(t)، reset visibility/transform/opacity لكل طبقة عند كل فريم. اظهر فقط المشهد الحالي. طور easing أو linear على شكل مناسب، واكتب أرقام الإحداثيات على الصورة الفعلية. اجعل حالات image overlay مطابقة فعليًا لحدود الجسم. استخدم حركة حقيقية تخدم الحكاية: استدارة أو جسم ينكشف أو مقارنة واضحة أو تغيير ضوئي، ليس pan zoom دائمًا.
5) فيديو رأسي 1080×1920، safe zone، عنوان أعلى يوضح فعل الفريم، كابشن شفاف 94px. لا تضغط الخط لتفادي overflow. عدّل الجملة والالتفاف. فحص overlay_literal_gate يرفض escaped newline الظاهر. planned_visual_reuse يفحص التكوين والأصل المكرر المتتالي؛ استخدم مقارنة جديدة بدل قص الصورة نفسها. الفحص وحده لا يثبت الجمال.
6) Retake كل لقطة إذا المشهد غير مفهوم أو الضوء غير طبيعي أو الحركة تقفز. اجمع contact sheet لكل ثانية من preview وشاهد actual first 2s وصور مناطق الرفض والآخر. fix causal window فقط.
7) صوت Kokoro am_michael، runtime llama.cpp GGML CPU b13368. صوت native أولًا، لا stretch .67 كما فشل #31. نطاق .88–1.12 في gate؛ أعد كتابة الجملة بدل إبطاء شديد. Foley CC0 فيزيائي قصير مرتبط بالفعل (مثل contact -35 dB)، لا ضوضاء مستمرة ولا موسيقى. -14 LUFS±0.5 TP ≤−1، الصمت≤.45. فحص الصوت لا يعني الاستماع الذاتي؛ لا تدّع أنك سمعت إن لم تستطع.
8) Faster-Whisper tiny.en محلي وCTranslate2 لفك الكلام؛ طابق كل كلمة مع النص الحقيقي. كلمة صفرية أو وقت غريب = نافذة ASR مستقلة تطابق النص، أو أعد تسجيله، لا تخترع توقيتًا. ASS 94px من الكلمات. AAC preflight نفس frames/voice/ASS/timing قبل رندر الفيديو.
9) Preview scale .5 مع cadence 30fps Native، لا upsample. فحص zero blank، SSIM freeze، motion/pulse وstrict freeze-burst؛ افتح actual sheet. ثم full 1080×1920، 750–1200 إطارًا. لا تعد raw إذا عدلت فقط الصوت. Run review_export على raw+WAV+ASS+actual timings. Pixel audit كل الفريمات، master/mobile SHA، decoded audio وASR.
10) فصل جودة المراجعة عن اعتماد النشر. أي إخفاق يعزل الريلز فقط. لا تنشر إلا Gemini>=85/0Sev0، actual 20+ أدوات مثبتة لا أسماء وهمية، Official APIs ومراجعة الموضوع والمنصة من Muse. لا ترفع reference أو تكرر موضوعه.

## 6. المثال الأول DOT-054 (لون الدهان) — قواعد الحركة بالأرقام
screens.png صورتان فارغتان. swatch.png نفس المصدر الحرفي في الاثنين. مستطيلات الشاشة في 1080×1920: left44/right558/top756/width484/height299. d=ease((t-.12)/.66)، hue-rotate يسار−35*d ويمين+35*d، saturation وbrightness بقيم قليلة. نفس الصورة ليست تجربة جهازين حقيقية؛ عنوان simulation.
0–2.05 الهوك؛ 2.05–3.85 مقارنة الشاشات، camera1.01→1.34 X−22 Y−115، p متغير طوال اللقطة؛ 3.85–5.72 عينة فعلية 1.01→1.26 ترجمة38/−52؛ 5.72–8.15 بكسلات؛ 8.15–10.8 إعداد الشاشة؛ 10.8–12.8 ضوء نهار؛ 12.8–14.7 صورة الغرفة نفسها بإضاءة مسائية محررة؛ 14.7–16.95 عينات 1→1.40 X100/Y−85؛ 16.95–20.85 split نهار/ليل (ارتفاع أعلى55→39% وأسفل45→61% مع حركة مستقلة للصورتين)؛ 20.85–22.98 نافذة وغرفة؛ 22.98–25.433 العينة ونصيحة الشراء. 763 فريمًا، 70/70 ASR وتوقيت، -14.0 LUFS. فشلت v2 بثلاث freeze-burst 2.1→3.8،8.3→10.7،16.4→16.9، فزادت الحركة في الفترات ذاتها لا تغيير العتبة. خطأ literal backslash-n في hooks الأولى أصلحناه وأعدنا A2/B2/C2. V3 strict صفر. راجع paint-director-054-v3.html وevidence داخل ZIP لكل معادلة.

## 7. المثال الثاني DOT-053 (عزل الضوضاء)
6 حلقات 460px border10px، p=((t*1.3+i*.16)%1)، translate/scale/opacity مع الزمن. بعد .55ث تقل شدة الموجات الثابتة إلى.25، وحلقة ذهبية منفصلة بعد .56ث، نموذج نوعي لا قياس. سماعة cutout حقيقية alpha من صورة أصلية. صورة الوسادة الأولى رُفضت أسهمًا مطبوعة؛ v2 نظيفة.
0–2 الهوك؛ 2–4.75 سماعة؛ 4.75–7.3 مروحة؛ 7.3–9.3 ميكروفون؛ 9.3–11.55 موجة معاكسة؛ 11.55–13.38 تناقص الموجة؛ 13.38–15.65 وسادة؛ 15.65–17.58 العزل الفيزيائي؛ 17.58–19.3 زر يمثل صوتًا مفاجئًا؛ 19.3–21.04 موجة تبقى؛ 21.04–23 مقارنة؛ 23–25 النصيحة. V2 رفض quiet→cut21.1–22.9 فأضفنا تحريك split والصورتين. V3 native744f قُبل ميكانيكيًا لكن gate المدة رفض؛ رُندرت 6 فريمات native استمرار فعلية من tail HTML، ثم stream copy join. PTS حقيقي 750frame 25sec وseam MAE0.697، no still frames injected. Master/mobile 63/63 كلمة وتوقيت، -14.1. الثبات ليس النجاح: لكل موضوع حركة مخصصة.

## 8. أوامر العمل اليومية
من live-engine، اختر المسار الفعلي للأتمتة كما هو على الفرع:
~~~
ENGINE="$PWD/dot-studio-source"
CYCLE="$PWD/automation"
# إذا الملفات تحت automation/dot-cycle استخدم ذلك المجلد.
cd "$ENGINE"
export PYTHONPATH="$DOT_DEPS:$ENGINE"
python engine/kokoro_native.py --runtime-dir "$DOT_KOKORO_RUNTIME" --script projects/NEW/work/script.txt --out projects/NEW/work/voice.wav --receipt projects/NEW/work/voice.receipt.json
# cues.json من بصمة مصدر Foley CC0 + gain + وقت الحدث؛ لا موسيقى.
python engine/audio_builder.py --voice projects/NEW/work/voice.wav --cues projects/NEW/work/cues.json --out /tmp/NEW-final.wav --work /tmp/NEW-audio
# from qa.review_asr import decode ; decode(Path(wav), Path(model))
# word-times.json فيه segments وكل segment words حقيقية start/end.
python engine/caption_ass.py --asr /tmp/NEW-word-times.json --script projects/NEW/work/script.txt --out /tmp/NEW.ass --report /tmp/NEW-caption.json
python qa/audio_aac_preflight.py --voice /tmp/NEW-final.wav --words /tmp/NEW-word-times.json --script projects/NEW/work/script.txt --model "$DOT_WHISPER_MODEL" --frames 780 --work /tmp/NEW-aac
python qa/overlay_literal_gate.py NEW-director.html --out /tmp/NEW-title-gate.json
python "$CYCLE/render_once.py" --studio "$ENGINE" --html "$ENGINE/NEW-director.html" --assets "$ENGINE/projects/NEW/work/asset-manifest.json" --job /tmp/NEW --frames 780 --stage preview --workers 1
ffmpeg -v error -i /tmp/NEW/preview.mp4 -vf 'fps=1,scale=108:192,tile=5x6' -frames:v 1 /tmp/NEW/contact.jpg
# افتح فعليًا وأصلح أي عيب. لا creative-reviewed بلا رؤية.
python "$CYCLE/render_once.py" --studio "$ENGINE" --html "$ENGINE/NEW-director.html" --assets "$ENGINE/projects/NEW/work/asset-manifest.json" --job /tmp/NEW --frames 780 --stage full --workers 1 --creative-reviewed
python qa/caption_pixel_audit.py --ass /tmp/NEW.ass --fonts assets/fonts --frames 780 --out /tmp/NEW-pixel-gate.json
python engine/review_export.py --raw /tmp/NEW/full.mp4 --voice /tmp/NEW-final.wav --ass /tmp/NEW.ass --frames 780 --word-times /tmp/NEW-word-times.json --script projects/NEW/work/script.txt --model "$DOT_WHISPER_MODEL" --out /tmp/NEW/review
~~~
780 مثال فقط 26ث، لا تطلبه على صوت 24ث. استعمل framecount الحقيقي لكل المدخلات. لتشغيل آلي أنشئ job.json موثق بحسب automation/README_AR.md، ثم tick؛ لا تبدأ نسخة أخرى إذا القديمة تعمل.

## 9. لماذا فشل Muse؟
تدقيق 22:30: كل 24 ref لم تتغير منذ 22:15؛ لا receipt ولا طلب رندر. لا نعلم ما نفّذوه محليًا. R-M-F main الفعلي gate_check.py L52–55 يقبل مجرد وجود ملف hook وhero≥65%؛ reel_engine.py L143–166 يصغّر الكابشن إلى60px ويعوّض وقت ASR صفريًا؛ L49–90 Pillow crop/resize، parallax مختلف. هذه اختلافات مصدر مثبتة لمحرك R-M-F فقط، وليست سببًا مؤكّدًا لكل فيديو Muse. منعها في المسار المعزول، لا تغيير main أو تعطيل أعماله.
- reference SHA مختلفة: افحص runtime/Node/FFmpeg/font/assets/clock/worker، لا تغيّر الكود عشوائيًا ولا تطبع expected SHA بدل measured.
- reference مطابق لكن new reel سيء: الفكرة أو القصة أو الصور أو الإخراج الجديد؛ أصلح عيبًا مرئيًا محددًا وليس المحرك كله.
- runtime محجوب: أرسل data-only RENDER-REQUEST.json من مسار ميوز المخصص مع asset SHA. لا تتجاوز حظر بيئتك، لا تنفيذ مزيف. Dot يساعد بالرندر عند صلاح الطلب، لكن لا تحول Dot إلى عنق زجاجة.
- لا تعتمد عملًا إلا فيديو/إيصال حقيقي وبصمة ومقاييس. لا تنشئ صورًا أو تقارير وتصنفها فيديو ناجحًا. حافظ على flexibility: طور قالبًا في فرع مختبر، اثبت before/after وزمنًا وترخيصًا قبل الدمج؛ لا توقف الإنتاج السليم.


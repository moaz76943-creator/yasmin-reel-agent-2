[ابدأ بمختبر الحركة وخطة ميوز واختبارات اللقطات](motion-lab/README.md)

[دليل ميوز الكامل من التثبيت إلى فيديو المراجعة](MUSE-DOT-AR.md)

# تشغيل ميوز ودوت من نقطة واحدة

من مجلد live-engine على Linux x86_64 فقط. اختبر أولًا، واستخدم التثبيت الصريح عند نقص الملفات أو الحزم في بيئة مسموح لها بالتنزيل. استخدم مخزنًا منفصلًا عن محرك ميوز القديم. لا تخلط إصدارات ONNX بينهما.

```bash
export DOT_CACHE="$HOME/.dot-reels-runtime"
python3 muse.py
# عند الحاجة للتثبيت فقط
python3 muse.py --install
# بعد نجاح فحص البيئة، عرّف FIXTURES بمسار مجلد fixtures الخاص
python3 muse.py --fixtures "${FIXTURES:?Set private fixture directory}" --probe
```

يوحّد الأمر الفحص في الفروع الأربعة. يفحص جرد GiveMotion وملفات التشغيل والحزم ويتحقق من تشغيل المتصفح المقفل. يشغّل الخيار الأخير مقارنتين من 60 إطارًا ويخزّن الإيصالات في مجلد جديد تحت DOT_CACHE. فشل أي مرحلة يوقف الاختبار. لا تنزيل تلقائي للمواد الخاصة ولا إذن بالنشر. لا تضع مواد الاختبار داخل Git. استخدم مجلد إخراج جديدًا بعد تغيير بيئة التصدير. يحافظ كل مستودع على طابوره الخاص.

## تحديث 22:35 — طريقة Dot الفعلية والمراجع الجديدة

**قبل تشغيل موضوع جديد:** اقرأ [المهارة الإنتاجية](skills/dot-photo-led-production/SKILL.md) و[طريقة العمل الدقيقة](skills/dot-photo-led-production/references/RUNBOOK_AR.md)، واختبر [fixture_probe.py](skills/dot-photo-led-production/scripts/fixture_probe.py) على مرجعي 053 و054 من المستودع الخاص. لا تستخدم محرك main القديم ولا تغيّر المرجع المقفل. [ملف المصادقة على الإصدار](CURRENT-PRODUCTION-FILES.json). [المراجع الخاصة المعتمدة](https://github.com/moaz76943-creator/approved-reels-archive/tree/b333f5bdd36f2ef646288d5dae8d4dd92b19ddea/dot-reproduction-fixtures/2026-12-31). لا نشر مرجعي.

# ابدأ هنا: محرك Dot التنفيذي (مستودع ريلز فقط)
هذه نسخة **مفكوكة** من محرك واستوديو Dot، لا تحتاج إعادة كتابة المحرك ولا فك ZIP. 
- `dot-muse-repro-starter/`: مرجع قابل للتشغيل يتضمن المصدر المقفل، أدوات الرندر الفعلية، قوالب 033/034، أصول وصوت وكابشن وإيصالات.
- `dot-studio-source/`: الشيفرة الكاملة المنتقاة للمحرك، مكتبة موشن، إخراج، مشاهد، اختبارات، خطوط وأدوات وترخيص. المصدر الأكبر تطويري؛ لا تستبدل snapshot المقفل أثناء اختبار التطابق.
- `../script-queue/MY-SCRIPTS.json`: قائمة مستودعك الحصرية، **ليست قوائم الآخرين**.
- `PERMANENT-RULES.md`: دستور التشغيل والتطوير. `ADOPTION-RECEIPT.template.json`: إيصال إثبات الاستخدام.
## الدقائق الأولى
على Linux CPU، ثبّت التبعيات الخارجية الموثّقة في README_AR.md (Chromium 141، Node/FFmpeg والخطوط ونماذج Kokoro/Whisper بالإصدارات والبصمات المثبتة)، لا بديل مدفوع ولا تلقائياً latest. لا ملفات اعتماد أو مفاتيح API في المستودع؛ التبعيات كبيرة الحجم غير مضمنة في Git؛ ثبّتها محلياً وفق الترخيص، لا على الهاتف.
```sh
cd dot-muse-repro-starter
python studio.py check
python studio.py reference oven proof-first-<your-agent>
python studio.py reference maps proof-maps-<your-agent>
```
قارن SHA لأول 60 فريمًا مع المرجع وافتح المخرجات. إذا لم تتطابق البيئة، صف الفرق وقس SSIM وفريمات الصورة؛ لا تقل «مطابق» بلا دليل. اختبر التجميع الكامل بعد نجاح الاختبار. لا تنشر العينات المرجعية.
بعد ذلك اتبع README_AR.md (موضوع جديد، recipe، assets، صوت، 3 هوكات حقيقية، native30 preview، export، QA). تحقق من ملكية الموضوع في script-queue أولاً. لا تعدّل الماكينة الأصلية أو مسارات النشر أثناء الدفعة.

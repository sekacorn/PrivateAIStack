# PrivateAIStack

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <strong>العربية</strong>
</p>

<div dir="rtl">

**منظومة ذكاء اصطناعي محلية أولًا: تنفيذ مضبوط للنماذج، وحفظ صريح لبيانات RAG، وقابلية تدقيق، ونشر تطويري قابل لإعادة الإنتاج.**

> هذا المستند ملخص مترجم لملف [README](README.md) الإنجليزي، والنسخة الإنجليزية هي المرجع عند أي اختلاف. آخر مزامنة: 2026-12-21. نرحب بتحسينات المتحدثين الأصليين.

إصدار تجريبي (Beta) · Apache-2.0 · Python 3.11–3.13 · أحدث إصدار: [![privateaistack](https://img.shields.io/pypi/v/privateaistack.svg?label=privateaistack)](https://pypi.org/project/privateaistack/)

## نظرة عامة

PrivateAIStack لتشغيل سير عمل وكلاء ذكاء اصطناعي محكوم على بنية تحتية تتحكم بها. يجمع FastAPI، وForge من `agentforge-oss`، وOllama، وPostgreSQL/pgvector، وسجلات تدقيق قابلة للنقل، وأدوات حتمية لجودة الشيفرة، وتتبعًا اختياريًا عبر OpenTelemetry. لا يستخدم مزوّدين مستضافين افتراضيًا، ولا ينزّل نماذج كبيرة تلقائيًا.

هذا المشروع جزء من منظومة [Linux of AI](https://github.com/sekacorn/Linux-of-Ai) ويمكن استخدامه وحده. Linux of AI مشروع مستقل مفتوح المصدر، وليس تابعًا لمؤسسة Linux Foundation ولا معتمدًا أو مدعومًا منها.

## الميزات

- خدمة FastAPI مع Swagger، تستخدم `qwen2.5:3b` عبر Ollama افتراضيًا
- يحفظ مقاطع المستندات في PostgreSQL افتراضيًا؛ إذا تعذّر الوصول إلى المخزن المُعدّ يفشل التشغيل بدل أن يتراجع بصمت
- مراجعة المستودعات المحلية في وضع `safe-static` مع تقارير بصيغ Markdown وJSON وبنمط SARIF
- أحداث تدقيق JSONL قابلة للنقل، ونسخ احتياطي واستعادة وتصدير
- تصدير قاعدة المعرفة بتنسيق `agent-memory.v1` عبر `privateaistack memory export`؛ أي مقطع يشبه بيانات اعتماد يوقف التصدير
- إعادة بناء مخزن المتجهات بنموذج تضمين مدمج آخر (`reembed run`) ومقارنتهما عبر **توافق الجوار** (neighborhood agreement، لا جودة البحث) باستخدام `reembed quality`، والعتبات تحددها أنت
- اختياري: إرسال التتبعات إلى Jaeger عبر OpenTelemetry Collector

## التثبيت

</div>

```bash
python -m pip install privateaistack
privateaistack --version
```

<div dir="rtl">

## بدء سريع

</div>

```bash
privateaistack init ./privateaistack-deploy
cd privateaistack-deploy
privateaistack config check --directory .
privateaistack up --directory .
privateaistack model pull --directory . --model qwen2.5:3b
privateaistack health --directory .
```

<div dir="rtl">

## القيود والحدود

- ليس نموذجًا تأسيسيًا ولا عزلًا على مستوى الآلة الافتراضية، ولا يدّعي الامتثال لأي تنظيم؛ التشغيل المحلي لا يعني تلقائيًا تشغيلًا آمنًا.
- مراجعة safe-static لا تشغّل اختبارات المشروع ولا تثبّت الاعتماديات، ولا تثبت أن الشيفرة آمنة.
- قد تكون مخرجات النماذج المحلية خاطئة وتحتاج إلى مراجعة بشرية.
- المصادقة بمفتاح API مفتاح مشترك واحد؛ لا تقدّم تفويضًا ولا تعدد مستأجرين ولا إدارة هويات.
- إعدادات Compose الافتراضية للتطوير؛ قبل الإنتاج على المشغّل توفير الأسرار وسياسة الشبكة وTLS والاحتفاظ والتحقق من النسخ الاحتياطية وسائر الضوابط.

## الأمان

| التنبيه الأمني | الإصدارات المتأثرة | أُصلح في |
|---|---|---|
| [GHSA-mhfj-hqw5-84h5](https://github.com/sekacorn/PrivateAIStack/security/advisories/GHSA-mhfj-hqw5-84h5): كانت إعدادات URL تقبل بيانات اعتماد ورموزًا في سلسلة الاستعلام قد تظهر في سجلات INFO | `<= 0.2.0b2` | `0.2.0b3` |

للإبلاغ عن ثغرة، استخدم **Report a vulnerability** في تبويب Security (الإبلاغ الخاص عن الثغرات في GitHub)، ولا تفتح issue علنيًا. راجع [SECURITY.md](SECURITY.md).

## التوثيق الكامل (بالإنجليزية)

تجد الأوامر والإعدادات وواجهة البرمجة والقائمة الكاملة للقيود في ملف [README](README.md) الإنجليزي.

## الترخيص

يُوزَّع المشروع بموجب [Apache License 2.0](LICENSE).

</div>

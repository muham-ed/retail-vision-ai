# 👁️ Retail Vision AI — Master System Blueprint & Hand-off Prompt

**GitHub Repository:** [https://github.com/muham-ed/retail-vision-ai](https://github.com/muham-ed/retail-vision-ai)  
**Lead AI & Systems Architect:** Mohamed Ala'a  

---

## 1. 📐 خريطة تدفق البنية المعمارية (Architectural Data Pipeline)

```
[كاميرا RTSP / ملف فيديو فيديو العميل]
        │
        ▼
main.py ingest  ──►  جدول video_tasks (PENDING)
        │
        ▼
main.py worker  ──►  DistributedWorker (core/worker.py)
        │                ├── Heartbeat Thread
        │                ├── Reaper Thread (reap_dead_tasks)
        │                └── fetch_next_task (FOR UPDATE SKIP LOCKED)
        │
        ▼
VideoProcessor.process_video_task (core/video_processor.py)
        │
        ├── RFDetrDetector.detect (CLAHE + RF-DETR Large)
        ├── SupervisionTracker.update (ByteTrack)
        ├── ScenarioRegistry (10 سيناريوهات تشغيلية)
        └── DatabaseManager.save_all_scenario_results  (UPSERT ON CONFLICT)
        │
        ▼
جدول scenario_results (PostgreSQL)  ──►  dashboard.py (Streamlit Live Telemetry & PDF Export)
```

---

## 📊 2. تحليل SWOT الاستراتيجي الشامل (SWOT Analysis)

| العنصر | التقييم والتفاصيل الفنية والإنتاجية |
| :--- | :--- |
| **💪 نقاط القوة (Strengths)** | • **صفر أجهزة كاميرات جديدة:** يعمل على كاميرات المراقبة التقليدية الحالية عبر RTSP/ONVIF.<br>• **مرفوع محلياً 100% (Offline Air-Gapped):** المعالجة تتم على سيرفر المحل دون إرسال أي بث للسحابة أو دفع بالدولار.<br>• **الخصوصية التامة (Zero Biometrics):** لا يتعرف على الوجوه متوافق مع قانون 151 لسنة 2020 و GDPR.<br>• **ترخيص أمان للشركات:** مبني على مكتبات RF-DETR (Apache 2.0) و Supervision (MIT) وخالي من قيود AGPL المعقدة. |
| **⚠️ التحديات (Weaknesses)** | • **متطلبات المعالجة المحلية:** تحليلات البث اللحظي لأكثر من 4 كاميرات بـ 25 FPS تتطلب كارت شاشة محلي (NVIDIA GPU / CUDA 12.1). |
| **📈 الفرص (Opportunities)** | • **استعادة المبيعات الضائعة:** استعادة 2% فقط من المبيعات الضائعة بسبب طوابير الكاشير تُغطي تكلفة النظام بـ 2.7 ضعف (ROI).<br>• **سوق تجزئة ضخم:** أكثر من 8,000 فرع متوسط وكبير بسلاسل المهايبرماركت بمصر والشرق الأوسط.<br>• **نموذج Paid Pilot محكم:** أسبوعين على كاميرا واحدة بمبلغ رمزي يُخصم عند التعاقد لضمان الـ `Cash-in-first`. |
| **🛡️ التهديدات والتحوط (Threats)** | • **المنافسة السحابية الأجنبية:** يتم التغلب عليها بتقديم حل محلي (Offline) أرخص بنسبة 60% وأكثر أماناً لحماية خصوصية بيانات المتجر. |

---

## 🛠️ 3. كشف مخرجات الكود وقاعدة البيانات (Audit Summary)

* ✅ **PostgreSQL Schema & Constraints:** جدول `scenario_results` يحتوي على `CONSTRAINT unique_task_scenario UNIQUE (task_id, scenario_name)` مما يضمن نجاح استعلامات الـ UPSERT.
* ✅ **DatabaseManager:** تم تجهيز وتأكيد تنفيذ `save_all_scenario_results` و `get_camera_config` و `fetch_latest_scenario_results`.
* ✅ **utils/logger.py:** منفذ بـ Loguru ويعمل بكفاءة عالية مع جميع الأوامر.
* ✅ **الكود المختبر:** تم تشغيل `python main.py --init-db` بنجاح وإنشاء الهيكل الكامل بقاعدة البيانات.

---

## 🤖 4. برومبت الماستر الشامل للاستخدام المباشر (Hand-off Master Prompt)

> **امسح الجزء ده وانسخ البرومبت التالي وضعه مع رابط جيت هب لأي نموذج ذكاء اصطناعي أو مراجع تقني:**

```markdown
أنت مهندس برمجيات أول ومهندس معماري لأنظمة الرؤية الحاسوبية (Senior AI & Systems Architect).
رابط مستودع المشروع الرسمي على GitHub: https://github.com/muham-ed/retail-vision-ai

المشروع عبارة عن منصة الذكاء الاصطناعي وتحليل كاميرات المتاجر (Retail Vision AI).
المطلوب منك دراسة المشروع وفحص الكود والملفات بالكامل (main.py, dashboard.py, core/, database/, scenarios/):

1. **التحقق من بنية تدفق البيانات:** من مرحلة Ingest وإضافة المهمة في جدول video_tasks، إلى تنفيذ الـ Worker بكاشف RF-DETR وتتبع ByteTrack، إلى حفظ النتائج بـ DatabaseManager.save_all_scenario_results في جدول scenario_results، وحتى عرضها بـ Streamlit dashboard.py.
2. **التحقق من استقرار الأداء والإنتاجية (FPS & Memory):** تحسين المعالجة وتفادي التكرار غير الضروري لـ frame.copy() وتنفيذ خوارزميات التتبع والعد بدقة.
3. **تطوير ربط الداشبورد بالقراءة الحية:** الاعتماد المباشر على استعلامات SQL من قاعدة بيانات PostgreSQL عبر DatabaseManager.fetch_latest_scenario_results وإظهار مؤشرات الأداء الفعلية والـ Heatmaps ورسوم البياني.

ابدأ بالفحص الفوري واعرض تقريرك واقترح التعديلات بالترتيب الصارم!
```

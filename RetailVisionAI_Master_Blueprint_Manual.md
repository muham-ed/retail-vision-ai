# 📘 Retail Vision AI: The Master Operating Blueprint & Technical Field Manual
# 📘 دليل التشغيل والتنفيذ الميداني الشامل لنظام Retail Vision AI

---

## 📑 Table of Contents / جدول المحتويات
1. [Executive Overview & Value Proposition / نظرة عامة وقيمة المنتج للمتاجر](#1-executive-overview--value-proposition--نظرة-عامة-وقيمة-المنتج-للمتاجر)
2. [Complete Project Codebase Study Roadmap / خريطة مذاكرة ودراسة كود المشروع بالتفصيل](#2-complete-project-codebase-study-roadmap--خريطة-مذاكرة-ودراسة-كود-المشروع-بالتفصيل)
3. [Deep-Dive Architecture & Data Pipeline / شرح المعمارية التقنية ومسار معالجة البيانات](#3-deep-dive-architecture--data-pipeline--شرح-المعمارية-التقنية-ومسار-معالجة-البيانات)
4. [The 10 Analytical Vision Scenarios / السيناريوهات التحليلية العشرة بالتفصيل وكيفية حسابها](#4-the-10-analytical-vision-scenarios--السيناريوهات-التحليلية-العشرة-بالتفصيل-وكيفية-حسابها)
5. [End-to-End On-Site Installation & Networking Manual / دليل التركيب والتشغيل الميداني وشبكات الكاميرات](#5-end-to-end-on-site-installation--networking-manual--دليل-التركيب-والتشغيل-الميداني-وشبكات-الكاميرات)
6. [Server Hardware & Edge Computing Sizing / مواصفات واختيار عتاد السيرفر الصغير](#6-server-hardware--edge-computing-sizing--مواصفات-واختيار-عتاد-السيرفر-الصغير)
7. [Exact Terminal & Script Execution Commands / أوامر التشغيل والصيانة البرمجية](#7-exact-terminal--script-execution-commands--أوامر-التشغيل-والصيانة-البرمجية)
8. [Commercial Strategy, Pricing Tiers & Commission Structuring / استراتيجية التسعير، الباقات والعمولات](#8-commercial-strategy-pricing-tiers--commission-structuring--استراتيجية-التسعير-الباقات-والعمولات)
9. [Objection Handling & Sales Scripts / أسلوب الرد على اعتراضات العملاء وإقناع أصحاب المحلات](#9-objection-handling--sales-scripts--أسلوب-الرد-على-اعتراضات-العملاء-وإقناع-أصحاب-المحلات)
10. [Academic References, Documentation & External Libraries / المراجع العلمية والتوثيقات الرسمية](#10-academic-references-documentation--external-libraries--المراجع-العلمية-والتوثيقات-الرسمية)

---

## 1. Executive Overview & Value Proposition / نظرة عامة وقيمة المنتج للمتاجر

### English:
**Retail Vision AI** is an enterprise-grade Computer Vision and Edge Analytics platform that transforms legacy closed-circuit television (CCTV) security networks (DVRs and NVRs) into proactive business intelligence engines.

#### Why Do Retailers Buy This?
1. **From Dumb Security to Intelligent Operations:** Traditional cameras only record passive video footage used after a theft or incident occurs. Retail Vision AI extracts structured mathematical telemetry: counting pedestrian footfall, monitoring queue dwell times, inspecting zone occupancy, alerting staff shortages, and calculating foot-traffic conversion rates.
2. **Zero Hardware Waste:** It works on top of existing Dahua, Hikvision, Uniview, or standard ONVIF/RTSP IP cameras. The store owner does not need to replace their existing camera infrastructure.
3. **Actionable ROI:** It pinpoints store dead zones, measures staff responsiveness, eliminates checkout bottlenecks, and links footfall to sales revenue.

---

### بالعربي:
**نظام Retail Vision AI** هو منصة متقدمة للرؤية الحاسوبية (Computer Vision) وتحليلات الحافة (Edge AI Analytics) تقوم بتحويل كاميرات المراقبة التقليدية الموجودة في المحل (أجهزة الـ DVR والـ NVR) إلى مستشار مبيعات رقمي ومحرك ذكاء تجاري مباشر.

#### لماذا يشتري أصحاب المتاجر هذا النظام؟
1. **التحول من تسجيل أمني سلبي إلى تقارير ربحية:** الكاميرات العادية بتسجل فيديو فقط وترجع لها لما تحصل سرقة أو مشكلة. نظامنا بيستخرج بيانات وأرقام فورية: بيعد الزوار بدقة، بيقيس وقت الانتظار عند الكاشير، بيراقب الأقسام، بينبه في حال غياب الموظف، وبيحسب نسبة تحويل الزوار إلى مشترين حقيقيين.
2. **استغلال الكاميرات الحالية بدون أي هدر:** النظام متوافق تماماً مع كاميرات Dahua و Hikvision و Uniview وأي كاميرا تدعم بروتوكول RTSP/ONVIF. صاحب المحل لن يغير كاميراته الحالية ولن يتحمل مصاريف شراء كاميرات جديدة.
3. **عائد مادي سريع وملموس (ROI):** يكشف الأماكن الميتة في المحل، يقيس سرعة استجابة الموظفين، يمنع هروب العملاء بسبب طوابير الكاشير، ويربط عدد الزوار بالأرباح الفعلية.

---

## 2. Complete Project Codebase Study Roadmap / خريطة مذاكرة ودراسة كود المشروع بالتفصيل

```
┌───────────────────────────────────────────────────────────────────────────┐
│ Stage 1: Foundational Architecture & Configuration                        │
│ المرحلة 1: الإعدادات والبيئة وقاعدة البيانات                              │
│ Files: config/settings.py | database/schema.sql | database/db_manager.py  │
└─────────────────────────────────────┬─────────────────────────────────────┘
                                      │
                                      ▼
┌───────────────────────────────────────────────────────────────────────────┐
│ Stage 2: Core Vision Engine & Tracking Pipeline                           │
│ المرحلة 2: محرك الكشف والتتبع ومعالجة الفيديو                              │
│ Files: core/detector.py | core/tracker.py | core/video_processor.py       │
└─────────────────────────────────────┬─────────────────────────────────────┘
                                      │
                                      ▼
┌───────────────────────────────────────────────────────────────────────────┐
│ Stage 3: The 10 Analytic Scenarios Engine                                 │
│ المرحلة 3: محرك السيناريوهات التحليلية العشرة                             │
│ Files: scenarios/base_scenario.py | scenarios/registry.py | scenarios/*   │
└─────────────────────────────────────┬─────────────────────────────────────┘
                                      │
                                      ▼
┌───────────────────────────────────────────────────────────────────────────┐
│ Stage 4: Distributed Worker, Resilience & CLI Execution                   │
│ المرحلة 4: نظام إدارة المهام الموزعة والتشغيل الميداني                    │
│ Files: core/worker.py | main.py | check_results.py                        │
└───────────────────────────────────────────────────────────────────────────┘
```

---

### Detailed Stage Breakdown / تفصيل مراحل المذاكرة:

#### المرحلة 1: الإعدادات والبيئة وقاعدة البيانات (Configuration & Database)
* **[config/settings.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/config/settings.py):**
  * *English:* Uses `pydantic-settings` to load `.env` parameters, database credentials (PostgreSQL on port 5433), AI model thresholds (`RFDETR_CONFIDENCE_THRESHOLD = 0.35`, `DEVICE = "cuda"`), and worker heartbeat intervals.
  * *عربي:* بيقرأ إعدادات البيئة من ملف `.env`، بيحدد بيانات الاتصال بقاعدة بيانات PostgreSQL على البورت 5433، بيضبط حساسية الموديل واستخدام كارت الشاشة (CUDA)، وفترات فحص المهام ونبض الحياة (Heartbeat).
* **[database/schema.sql](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/database/schema.sql):**
  * *English:* Contains relational tables: `stores`, `cameras` (storing JSONB calibration lines/polygons), `video_tasks` (task queuing state machine), `scenario_results` (telemetry payload), and `workers` (health tracking).
  * *عربي:* بيحتوي على جداول النظام: جدول المحلات `stores`، جدول الكاميرات `cameras` وإحداثيات الخطوط والمناطق بنظام JSONB، جدول طابور المهام `video_tasks`، وجدول النتائج التحليلية `scenario_results`.
* **[database/db_manager.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/database/db_manager.py):**
  * *English:* Implements atomic task claim via `FOR UPDATE SKIP LOCKED` for thread-safe multi-worker distribution, heartbeat updates, stale task reaping, and batch metric persistence.
  * *عربي:* كلاس إدارة العمليات على الداتابيز: سحب المهام بأمان بدون تصادم `FOR UPDATE SKIP LOCKED`، تحديث الـ Heartbeat، واسترجاع المهام المعلقة عند انقطاع الكهرباء، وحفظ نتائج السيناريوهات.

#### المرحلة 2: محرك الذكاء الاصطناعي والتتبع (Core AI & Tracking)
* **[core/detector.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/core/detector.py):**
  * *English:* Wraps the state-of-the-art **RF-DETR (Real-time Flexible Detection Transformer)** model, processes raw frames, isolates human detections (`PERSON_CLASS_ID = 1`), and packages them into `supervision.Detections`.
  * *عربي:* محرك الكشف المعتمد على موديل **RF-DETR Transformer** فائق السرعة، يستقبل الفريم، يكتشف الأشخاص فقط، ويحول المخرجات لصيغة `supervision.Detections`.
* **[core/tracker.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/core/tracker.py):**
  * *English:* Leverages the **ByteTrack** algorithm to assign consistent `tracker_id`s to individuals across video frames, maintaining identity continuity through visual occlusions.
  * *عربي:* نظام تتبع الأشخاص باستخدام خوارزمية **ByteTrack** لإعطاء كل عميل رقم ID فريد ومستمر طوال تواجده بالمحل حتى لو اختفى مؤقتاً خلف عمود أو رف.
* **[core/video_processor.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/core/video_processor.py):**
  * *English:* Coordinates video decoding via `cv2.VideoCapture`, frame rate handling, frame skipping (`FRAME_SKIP`), and orchestrates pipeline dispatching to registered scenarios.
  * *عربي:* المحرك التنفيذي المسؤول عن قراءة الفيديو أو البث الحي وتطبيق تخطي الفريمات لتوفير موارد الجهاز وتوزيع المخرجات على السيناريوهات المسجلة.

#### المرحلة 3: الإضافات وسيناريوهات التحليل (Analytic Plugin Architecture)
* **[scenarios/base_scenario.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/scenarios/base_scenario.py) & [scenarios/registry.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/scenarios/registry.py):**
  * *English:* Abstract Base Class design pattern. Defines `initialize()`, `process_frame()`, and `get_final_results()`. The `@ScenarioRegistry.register` decorator enables plug-and-play scenario detection without core modifications.
  * *عربي:* معمارية المكونات القابلة للإضافة (Plugins). أي سيناريو جديد يوضع في مجلد `scenarios/` يعمل تلقائياً بمجرد إضافة `@ScenarioRegistry.register` دون تعديل البرنامج الأساسي.

#### المرحلة 4: تشغيل المهام والـ Worker الميداني (Worker & CLI)
* **[core/worker.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/core/worker.py) & [main.py](file:///C:/xampp/htdocs/برنامج_Python_لتحليل_تسجيلات_كاميرات/main.py):**
  * *English:* Continuous daemon process polling for pending tasks, handling crash recovery (up to 3 retries), and exposing CLI modes: `--mode worker`, `--mode ingest`, and `--mode calibrate`.
  * *عربي:* خادم التشغيل الآلي لمعالجة الفيديوهات وسحب المهام دورياً، مع واجهة الأوامر للتشغيل والمعايرة وإدخال الكاميرات.

---

## 3. Deep-Dive Architecture & Data Pipeline / شرح المعمارية التقنية ومسار معالجة البيانات

```
┌────────────────────────────────────────────────────────┐
│ IP Camera (RTSP Stream: Dahua / Hikvision / ONVIF)    │
│ كاميرا المراقبة (بث مباشر بروتوكول RTSP)               │
└──────────────────────────┬─────────────────────────────┘
                           │ Network Cable (LAN)
                           ▼
┌────────────────────────────────────────────────────────┐
│ Ingest / OpenCV Frame Decoding                         │
│ فك تشفير إطارات البث عبر OpenCV                       │
└──────────────────────────┬─────────────────────────────┘
                           │ Frame (numpy array)
                           ▼
┌────────────────────────────────────────────────────────┐
│ RF-DETR Transformer Detection (Person Class Isolated) │
│ كشف الأشخاص باستخدام موديل RF-DETR Transformer        │
└──────────────────────────┬─────────────────────────────┘
                           │ Bounding Boxes & Confidence
                           ▼
┌────────────────────────────────────────────────────────┐
│ ByteTrack Multi-Object Tracker (Tracker IDs Assigned)  │
│ خوارزمية التتبع وتعيين الأرقام الموحدة للأفراد        │
└──────────────────────────┬─────────────────────────────┘
                           │ Tracked Detections
                           ▼
┌────────────────────────────────────────────────────────┐
│ 10 Analytical Vision Scenarios Engine                  │
│ محرك السيناريوهات العشرة بالتوازي                      │
│ (Line Counter, Dwell, Heatmap, Queue, Shelf, etc.)     │
└──────────────────────────┬─────────────────────────────┘
                           │ JSON Telemetry Metrics
                           ▼
┌────────────────────────────────────────────────────────┐
│ PostgreSQL Relational Storage (JSONB Results Table)    │
│ حفظ النتائج والإحصائيات في قاعدة بيانات PostgreSQL    │
└──────────────────────────┬─────────────────────────────┘
                           │ Rest API / Realtime Sync
                           ▼
┌────────────────────────────────────────────────────────┐
│ Store Owner Dashboard & Mobile Application             │
│ تطبيق الموبايل ولوحة تحكم صاحب المحل                   │
└────────────────────────────────────────────────────────┘
```

---

## 4. The 10 Analytical Vision Scenarios / السيناريوهات التحليلية العشرة بالتفصيل وكيفية حسابها

### 1. `scenario_01_line_counter.py` - Line Crossing Visitor Counter / عداد الزوار بخط العبور
* **English:** Uses a mathematical vector line $(x_1, y_1) \to (x_2, y_2)$ positioned across the entrance. By tracking the `BOTTOM_CENTER` anchor point of each bounding box, it registers directional crossings (`in_count` vs `out_count`).
* **عربي:** يعتمد على رسم خط افتراضي ثنائي الأبعاد عند باب المحل. بتتبع النقطة السفلية لأقدام العميل، يسجل النظام عدد الداخلين وعدد الخارجين بدقة تتجاوز 95%.

### 2. `scenario_02_zone_dwell.py` - Zone Dwell Time / قياس وقت المكوث في الأقسام
* **English:** Defines a 2D geometric polygon zone. For every visitor inside the polygon, it accumulates frame count:
  $$\text{Dwell Time (seconds)} = \frac{\text{Frames inside polygon}}{\text{FPS}}$$
* **عربي:** يحدد مضلعاً جغرافياً داخل قسم محدد (مثل الملابس أو العطور)، ويحسب بالثواني مدة بقاء كل عميل بالداخل ومتوسط وقت مكوث الزوار.

### 3. `scenario_03_heatmap.py` - Heatmap Density Accumulator / الخريطة الحرارية للمحل
* **English:** Accumulates 2D Gaussian density coordinates from visitor footfalls. Renders a colored thermal overlay (Turbo/Jet palette) indicating store hot-spots and dead zones.
* **عربي:** مصفوفة تراكمية تسجل أماكن خطوات أقدام المتسوقين، وتنتج صورة حرارية تبرز الممرات الأكثر ازدحاماً باللون الأحمر والممرات المهجورة باللون الأزرق.

### 4. `scenario_04_queue_length.py` - Checkout Queue Length / طول طابور الكاشير
* **English:** Monitored polygon covering the checkout register. Calculates instantaneous queue headcount, peak congestion periods, and average queue length.
* **عربي:** مضلع مراقبة أمام ماكينة الكاشير، يقيس عدد الأفراد المصطفين في الطابور لحظياً ويحذر عند وصول الطابور للحد الأقصى لفتح كاشير إضافي.

### 5. `scenario_05_queue_wait_time.py` - Queue Wait Time / زمن انتظار العميل للدفع
* **English:** Tracks timestamp entry and exit of unique `tracker_id`s inside the checkout zone to calculate real cashier transaction handling duration.
* **عربي:** يحسب الزمن الفعلي الذي يقضيه العميل في الطابور حتى إنهاء عملية الدفع ومغادرة منطقة الكاشير.

### 6. `scenario_06_employee_absence.py` - Staff Absence Alert / تنبيه غياب الموظف
* **English:** Watchdog timer applied to service desks. If no staff member is present inside the designated workstation polygon for $> 180$ seconds during business hours, an alert event is logged.
* **عربي:** مؤقت أمان يراقب كاونتر الخدمة أو الكاشير؛ إذا خلت المنطقة من الموظف لأكثر من 3 دقائق متصلة أثناء ساعات العمل، يسجل النظام مخالفة فورية.

### 7. `scenario_07_zone_occupancy.py` - Zone Occupancy Headcount / الكثافة اللحظية للأقسام
* **English:** Real-time occupancy monitor preventing store overcrowding and measuring concurrent shopping volume across different departments.
* **عربي:** قياس عدد الزوار المتواجدين في نفس اللحظة في قسم معين لتقييم الكثافة وإدارة الازدحام.

### 8. `scenario_08_shelf_stoppage.py` - Shelf Engagement & Stoppage / التفاعل والتوقف أمام الأرفف
* **English:** Filters walking shoppers from engaged shoppers by tracking duration threshold ($> 5$ seconds) directly in front of targeted product shelves.
* **عربي:** يميز بين العميل المار سريعاً والعميل الذي يقف أمام الرف لأكثر من 5 ثوانٍ، مما يعطي مؤشراً تسويقياً على مدى جاذبية المنتجات والأسعار المعروضة.

### 9. `scenario_09_path_analysis.py` - Shopper Trajectory & Path Analysis / مسارات حركة المتسوقين
* **English:** Sequential trajectory mapping $(x_t, y_t)$ analyzing prevailing customer traffic flow patterns across store corridors.
* **عربي:** تتبع مسار حركة العميل منذ دخوله وحتى خروجه لتحديد اتجاه الحركة الشائع داخل أروقة المتجر.

### 10. `scenario_10_cashier_conversion.py` - Conversion Rate / معدل التحويل البيعي
* **English:** Correlates main entrance traffic to checkout zone visitors:
  $$\text{Conversion Rate (\%)} = \left( \frac{\text{Unique Shoppers at Checkout}}{\text{Total Entrance Count}} \right) \times 100$$
* **عربي:** يحسب نسبة المتسوقين الذين اتجهوا للشراء الفعلي مقارنة بإجمالي الداخلين للمتجر لمعرفة كفاءة المتجر في تحويل الزوار إلى مشتريات.

---

## 5. End-to-End On-Site Installation & Networking Manual / دليل التركيب والتشغيل الميداني وشبكات الكاميرات

```
┌────────────────────────────────────────────────────────┐
│ Step 1: Site Survey & NVR Audit                        │
│ خطوة 1: المعاينة وفحص الـ DVR/NVR وشبكة المحل          │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Step 2: Mini PC Placement & UPS Power Backup           │
│ خطوة 2: تثبيت السيرفر على رف علوي مع جهاز الـ UPS     │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Step 3: Static IP Setup & RTSP Extraction              │
│ خطوة 3: تثبيت الآي بي واستخراج روابط البث RTSP         │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Step 4: Software Calibration (Lines & Zones)           │
│ خطوة 4: تشغيل السوفتوير ومعايرة خطوط ومناطق الكاميرات  │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Step 5: 24-Hour Ground-Truth Soak Testing              │
│ خطوة 5: التشغيل التجريبي 24 ساعة ومطابقة الأرقام       │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Step 6: Client Handover & Mobile Dashboard Training    │
│ خطوة 6: تسليم الحساب وتدريب العميل على تقارير الموبايل │
└────────────────────────────────────────────────────────┘
```

---

### Step-by-Step Technical Execution / خطوات التنفيذ الميداني بالتفصيل:

#### 1. المعاينة الميدانية (Site Survey):
* **فحص الكاميرات:** فحص نوع جهاز التسجيل (DVR/NVR) والتأكد من بيانات الدخول (Admin Username & Password).
* **فحص زوايا الكاميرات:**
  * كاميرا المدخل: يجب أن تكون بزاوية ميلان بين $30^\circ$ إلى $45^\circ$ لتجنب حجب الأشخاص لبعضهم.
  * كاميرا الكاشير: تكشف مسار الطابور ومكان المحاسب.

#### 2. تثبيت العناوين واستخراج روابط الـ RTSP (RTSP Stream Extraction):
* يجب الدخول لإعدادات الـ DVR وضبط عنوانه ليكون **Static IP ثابت** (مثال: `192.168.1.100`) حتى لا يتغير عند انقطاع الكهرباء عن الراوتر.

**صيغ روابط RTSP الرسمية لكافة الأجهزة:**
* **كاميرات Dahua (داهوا):**
  * البث الرئيسي (عالي الجودة):
    `rtsp://admin:password@192.168.1.108:554/cam/realmonitor?channel=1&subtype=0`
  * البث الثانوي (موصى به - Sub-stream موفر للمعالج):
    `rtsp://admin:password@192.168.1.108:554/cam/realmonitor?channel=1&subtype=1`
* **كاميرات Hikvision (هيكفيجن):**
  * البث الرئيسي:
    `rtsp://admin:password@192.168.1.64:554/Streaming/Channels/101`
  * البث الثانوي:
    `rtsp://admin:password@192.168.1.64:554/Streaming/Channels/102`
* **كاميرات ONVIF العامة:**
  `rtsp://admin:password@192.168.1.50:554/live/ch0`

> [!TIP]
> **اختبار سريع باللابتوب:** افتح برنامج **VLC Player** واضغط `Media` $\to$ `Open Network Stream` وضع الرابط. لو اشتغل البث بثوانٍ بدون تقطيع، الرابط سليم ومبروك عليك الخطوة الأولى.

#### 3. العتاد والحماية المادية (Physical & Electrical Safety):
* **ممنوع تماماً وضع السيرفر على الأرض:** يوضع السيرفر على رف علوي جيد التهوية أو داخل راك كبائن الشبكة (Cabinet) بجوار الـ DVR.
* **توصيل جهاز UPS إلزامي:** يجب ربط السيرفر والراوتر بجهاز مزود طاقة غير منقطع (UPS 650VA - 1000VA) لحماية الهارد والداتابيز من التلف عند انقطاع الكهرباء المفاجئ.
* **التوصيل السلكي:** الربط يكون بكابل شبكة إيثرنت LAN مباشر مع الراوتر أو السويتش، ولا تعتمد أبداً على الواي فاي.

#### 4. المعايرة واختبار الـ 24 ساعة (Calibration & Ground-Truth Test):
* معايرة خط العبور باستخدام وضع المعايرة:
  ```bash
  python main.py --mode calibrate --video "rtsp://..." --camera cam_entrance --output outputs/calib_entrance.mp4
  ```
* التأكد من أن الخط يغطي فتحة الباب بالكامل.
* تشغيل السيرفر لمدة 24 ساعة ومقارنة الأرقام المحسوبة مع عد يدوي لساعة واحدة (Ground Truth Verification). يجب أن تتطابق الأرقام بنسبة $\ge 95\%$.

---

## 6. Server Hardware & Edge Computing Sizing / مواصفات واختيار عتاد السيرفر الصغير

| المتطلب التقني / الفئة | الباقة الاقتصادية والمحلات الصغيرة (1 - 4 كاميرات) | باقة المتاجر الكبيرة والسلاسل (4 - 12 كاميرا) |
| :--- | :--- | :--- |
| **نوع الجهاز (Form Factor)** | Mini PC صناعي (Intel NUC / Lenovo Tiny / HP Mini) | Small Form Factor (SFF) Workstation أو سيرفر مكتبي |
| **المعالج (Processor)** | Intel Core i5 (الجيل 10 فما فوق - 6 Cores) | Intel Core i7 أو AMD Ryzen 7 (8 Cores / 16 Threads) |
| **الرامات (RAM)** | 16GB DDR4 (2666MHz / 3200MHz) | 32GB DDR4/DDR5 |
| **سعة التخزين (SSD)** | 512GB NVMe M.2 SSD | 1TB NVMe M.2 SSD عالية السرعة |
| **كارت الشاشة (GPU)** | معالجة مدمجة CPU (مع تخفيض السحب لـ 5 FPS) | NVIDIA GeForce RTX 3050 أو RTX 3060 (8GB/12GB) |
| **مزود الطاقة والحماية** | محول أصلي + جهاز UPS 650VA خارجي | باور سبلاي 80 Plus Gold + جهاز UPS 1000VA |

---

## 7. Exact Terminal & Script Execution Commands / أوامر التشغيل والصيانة البرمجية

### 1. تجهيز بيئة العمل (Setup Python Virtual Environment):
```bash
# إنشاء بيئة العمل وتفعيلها
python -m venv venv
.\venv\Scripts\activate

# تثبيت المكتبات المطلوبة
pip install -r requirements.txt
```

### 2. تشغيل حاوية قاعدة البيانات (Docker PostgreSQL):
```bash
# تشغيل قاعدة البيانات في الخلفية
docker compose up -d

# التحقق من أن قاعدة البيانات تعمل بنجاح
docker ps
```

### 3. إدخال كاميرا إلى طابور المعالجة (Ingest Camera Stream):
```bash
# لكاميرا بث مباشر RTSP في المحل
python main.py --mode ingest --video "rtsp://admin:pass@192.168.1.108:554/cam/realmonitor?channel=1&subtype=1" --camera cam_gate_01

# لملف فيديو مسجل مسبقاً للاختبار
python main.py --mode ingest --video "videos/store_test.mp4" --camera cam_gate_01
```

### 4. تشغيل خادم المعالجة الذكي (Run AI Analytics Worker):
```bash
python main.py --mode worker
```

### 5. فحص وعرض النتائج المستخرجة (Inspect Database Telemetry):
```bash
python check_results.py
```

---

## 8. Commercial Strategy, Pricing Tiers & Commission Structuring / استراتيجية التسعير، الباقات والعمولات

---

### أولاً: الباقة الاقتصادية (المحلات الفردية والسوبرماركت الصغير)
* **الفئة المستهدفة:** محلات التجزئة الصغيرة، محلات الملابس الفردية، محلات الإكسسوارات.
* **رسوم التركيب والتأسيس (تدفع أول مرة):** **4,500 جنيه مصري** (تشمل المعاينة، التركيب والبرمجة، واشتراك أول شهر).
* **الاشتراك الشهري (خدمة مستمرة):** **750 جنيه مصري / شهرياً**.
* **عمولة الفريق على كل صفقة:** **1,125 جنيه مصري** تقسم فورياً:
  * **375 جنيه** لك (الإدارة التقنية والبرمجة).
  * **375 جنيه** لمسؤول المبيعات الميداني (نوفل).
  * **375 جنيه** لمسؤولي التسويق وحجز المواعيد (ريهام / شاهيناز).

---

### ثانياً: باقات B2B المؤسسية (السلاسل والمتاجر الكبيرة)

| الباقة (Plan) | عدد الكاميرات (Cameras) | رسوم التأسيس والعتاد (مرة واحدة) | الاشتراك الشهري (Monthly SaaS) | عمولة المبيعات (15% شهرياً) |
| :--- | :--- | :--- | :--- | :--- |
| **Starter Plan** | حتى 4 كاميرات | **15,000 ج.م** *(أو 7,500 مقدم + 7,500 بعد أسبوعين)* | **5,000 ج.م / شهر** | **750 ج.م شهرياً** طول فترة العقد |
| **Pro Enterprise**| حتى 12 كاميرا | **15,000 ج.م** | **7,500 ج.م / شهر** | **1,125 ج.م شهرياً** طول فترة العقد |

* **ميزات Starter:** عداد زوار المدخل + طابور الكاشير + الخريطة الحرارية للمحل.
* **ميزات Pro:** السيناريوهات العشرة كاملة + تفاعل الرفوف + غياب الموظف + تقارير مبيعات استشارية أسبوعية وتنبيهات واتساب.

---

## 9. Objection Handling & Sales Scripts / أسلوب الرد على اعتراضات العملاء وإقناع أصحاب المحلات

### الاعتراض 1: "مبلغ الـ 15,000 جنيه رسوم تأسيس غالي جداً!"
* **English Response:**
  > *"The 15,000 EGP is a one-time infrastructure investment, not a recurring fee. It includes an edge AI compute server and an enterprise UPS power backup installed in your store that you own outright. Your ongoing subscription is only 5,000 EGP/month—roughly 166 EGP a day, less than the cost of two cups of coffee. In return, you eliminate lost sales, optimize staffing, and track exact footfall conversion."*
* **الرد العربي بالعامية المصرية الذكية:**
  > *"يا فندم الـ 15,000 جنيه دي بتدفعها مرة واحدة فقط في العمر ومش بتدفعها تاني، دي تمن جهاز سيرفر ذكاء اصطناعي وجهاز حماية كهربائية UPS بالكامل بنركبه في محلك والجهاز بيبقى ملك لمحلك مش إيجار، غير كابلات التوصيل وظبط زوايا الكاميرات. بعد كدة اشتراكك 5,000 جنيه في الشهر، يعني في اليوم بحوالي 166 جنيه، أقل من تمن اتنين قهوة في اليوم! في المقابل حضرتك بتعرف في اليوم الواحد كام عميل دخل المحل، مين اشترى ومين خرج زعلان أو زهق من طابور الكاشير، وده بيزود مبيعاتك بعشرات الآلاف شهرياً."*
  > *(ولو العميل تردد: "ممكن نسهلها على حضرتك ونقسمها: 7,500 جنيه وقت التعاقد والـ 7,500 الباقية بعد أسبوعين بعد ما تشوف التقارير بنفسك وتتأكد من الشغل").*

### الاعتراض 2: "أنا عندي كاميرات وشايف المحل على الموبايل، محتاجكم في إيه؟"
* **English Response:**
  > *"CCTV cameras are passive recording tools. They show you video after an incident occurs, but they do not provide business intelligence. Retail Vision AI turns your existing cameras into a sales optimization consultant that tracks entry traffic, detects empty staff desks, measures queue wait times, and explains why footfall dropped."*
* **الرد العربي بالعامية المصرية الذكية:**
  > *"الكاميرات اللي عند حضرتك كاميرات عمياء، بتسجل فيديو بس ولو حصلت سرقة بترجع تبص فيها، لكن هل الكاميرات دي بتقول لحضرتك في كام عميل دخل المحل النهاردة؟ هل بتقولك ليه إيراد يوم الجمعة نزل رغم إن المحل كان مليان ناس؟ نظامنا بياخد الكاميرات دي ويحولها لمستشار مبيعات بيكتبلك تقرير يومي يقولك: دخل 400 عميل، 80 اشتروا، و320 خرجوا بدون شراء لأن الكاشير كان عليه زحمة والرف الفلاني كان مفيش موظف واقف جنبه."*

### الاعتراض 3: "هل هحتاج أغير الكاميرات أو أكسر في الحيطان؟"
* **الرد العربي:**
  > *"نهائياً! إحنا بنشتغل على نفس الكاميرات وجهاز الـ DVR اللي راكب عندك حالياً أياً كان نوعه، بنوصل كابل شبكة واحد بس في راوتر المحل بدون أي تكسير وبدون أي تكلفة إضافية."*

---

## 10. Academic References, Documentation & External Libraries / المراجع العلمية والتوثيقات الرسمية

1. **RF-DETR (Real-time Flexible Detection Transformer):**
   * *Documentation & Repository:* [Roboflow RF-DETR GitHub](https://github.com/roboflow/rf-detr)
   * *Subject:* Real-time Transformer Object Detection with High Inference Speed.
2. **ByteTrack Paper:**
   * *Academic Citation:* Zhang et al., "ByteTrack: Multi-Object Tracking by Associating Every Detection Box", ECCV 2022.
   * *URL:* [https://arxiv.org/abs/2110.06864](https://arxiv.org/abs/2110.06864)
3. **Roboflow Supervision:**
   * *Documentation:* [Supervision Python Suite](https://supervision.roboflow.com/)
   * *Primitives:* `sv.LineZone`, `sv.PolygonZone`, `sv.ByteTrack`, `sv.HeatMapAnnotator`.
4. **OpenCV Video I/O:**
   * *Documentation:* [OpenCV VideoCapture & RTSP](https://docs.opencv.org/)
5. **PostgreSQL Concurrency Control & Row Locking:**
   * *Documentation:* [PostgreSQL Explicit Locking & SKIP LOCKED](https://www.postgresql.org/docs/current/explicit-locking.html)
6. **IETF RTSP Specification (RFC 2326):**
   * *Standard Reference:* [Real Time Streaming Protocol RFC 2326](https://datatracker.ietf.org/doc/html/rfc2326)

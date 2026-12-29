# ⚡ Android Titan Pro GSM Suite v6.0 — Multi-Brand Edition

> **منظومة برمجية هندسية احترافية شاملة لصيانة وتفليش وتشخيص أجهزة أندرويد — بواجهة عربية RTL قوية ومحركات ثنائية حقيقية تعمل 100% محلياً داخل المتصفح، مع توافق كامل مع `TitanPro.exe` وخادم `FastAPI`.**

---

## 🌟 أبرز الميزات والأقسام (17 قسماً متكاملاً)

| القسم / الأداة | الوصف |
| :--- | :--- |
| **🎛️ لوحة التحكم (`Dashboard`)** | مؤشرات فورية، مصفوفة الإقلاع السريع (7-Way Reboot Hub)، ومصفوفة تشخيص وإصلاح الـ Bootloop |
| **🧪 مختبر الهندسة (`Engineering Lab v6`)** | 8 محركات ثنائية وتشخيصية حقيقية تعمل بدون رفع ملفاتك لأي خادم |
| **📋 الموديلات المدعومة (`124 موديلاً`)** | Samsung, Xiaomi/Redmi/POCO, OPPO, Realme, OnePlus, TECNO, Infinix, itel, ZTE/nubia, Huawei/Honor, Motorola, Lenovo, TCL, Vivo, Pixel |
| **📂 مستخرج ZIP الجزئي (`Partial ZIP`)** | قراءة `EOCD` و`Central Directory` لملفات ZIP الضخمة واستخراج ملف واحد فقط محلياً عبر `DecompressionStream` + أوامر `remotezip` |
| **🔑 خزنة الرموز السرية (`76 كوداً`)** | أكواد صيانة وهندسة حقيقية لـ 7 ماركات مع المفضلة وشارات الخطورة وأمر إرسال عبر `ADB` |
| **🧰 موسوعة أوامر البوكسات (`78 أمراً`)** | SamFW, Z3X Pro, Chimera, Octoplus, UnlockTool, EFT Pro, DFT Pro, UMT, Infinity CM2, Hydra, SigmaKey / HalabTech |
| **🌐 استوديو التعريب و APN** | تعريب بدون روت، إظهار اللغات المخفية، تسجيل المكالمات، `VoLTE/5G`، وضبط `APN` للشركات العربية |
| **⚡ Universal ADB & Safe Debloater** | فحص العتاد والبطارية والروت + مولّد سكربت الإزالة الآمنة للمستخدم `0` وسكربت الاسترجاع `Undo` |
| **🚀 Fastboot & Dynamic Partitions** | `getvar all`، `ARB`، `FastbootD`، `Slot A/B`، ومولّد أوامر تفليش البارتشنات |
| **💎 Samsung Suite (Odin / CSC / PIT)** | 24 كود `CSC` مع دعم تسجيل المكالمات + **محلل ثنائي حقيقي لملفات `.pit` (`0x12349876`)** |
| **🐉 Qualcomm EDL 9008** | خريطة `TestPoint` تفاعلية SVG (10 موديلات) + **محلل `rawprogram0.xml` الفعلي** |
| **🔥 MediaTek BROM / Dimensity** | مرجع `14` معالج `HW Code` + **محلل `*_Android_scatter.txt` الفعلي** مع تمييز `NVRAM/NVDATA` |
| **📱 مركز المنصات المتعددة** | Xiaomi, Transsion, OPLUS, Huawei/Kirin, Unisoc/SPD, Exynos/EUB + **محوّل `Motorola flashfile.xml` إلى سكربت Fastboot** |
| **🔬 ROM & Firmware Lab** | **باتش `vbmeta.img` AVB2 الفعلي (`0x7B`)** + حاسبة هاش **`SHA-256 / SHA-1`** محلياً |
| **📟 طرفية أوامر المودم (`44 أمر AT`)** | Hayes/3GPP + Samsung + Qualcomm LTE/5G مع ربط `WebSerial` |
| **🩺 طبيب التعريفات (`24 VID/PID`)** | قاعدة معرّفات USB + **مركز التعريفات والمكتبات الأساسية (`Drivers & Libraries Hub`)** |

---

## 🧪 المحركات الثنائية الحقيقية داخل المتصفح (Zero-Upload)
1. **حارس ومحلل حماية سامسونج (`Binary / Bit Downgrade Guard`)** — يمنع خطأ `SW REV CHECK FAIL`.
2. **محلل تقارير `getprop` & `fastboot getvar all`** — مع تصدير **تقرير فحص رسمي قابل للطباعة (`HTML`)**.
3. **محلل `boot.img / init_boot.img` (`ANDROID!` v0–v4)** — يفك ترميز `os_version` والـ Security Patch ويحدد هدف التفليش.
4. **محلل صور `Sparse` (`0xED26FF3A`)** — يعرض الحجم الفعلي والقطع ونسبة الضغط.
5. **محلل لودرات `Qualcomm Firehose` (`ELF / MBN`)** — يفحص المعمارية ويبحث عن تلميحات المعالج ونوع الذاكرة.
6. **محلل ملفات OTA `payload.bin` (`CrAU + Protobuf`)** — يقرأ الترويسة فقط ويفكك `DeltaArchiveManifest` حتى لملفات 6GB+.
7. **محلل البارتشنات الديناميكية `super.img` (`LpMetadata gDla / 0PLA`)**.
8. **مستخرج أرشيفات `ZIP` الجزئي (`EOCD + Central Directory + DecompressionStream`)**.
9. **باتش `vbmeta.img` AVB2** + **محلل `Samsung PIT`** + **محلل `MTK Scatter`** + **محلل `rawprogram0.xml`** + **محوّل `Motorola flashfile.xml`**.

---

## 🚀 طرق التشغيل

### 1. التشغيل المباشر في المتصفح (Standalone)
افتح ملف [`index.html`](./index.html) مباشرة في Chrome أو Edge (يدعم `Ctrl+K` للبحث الفوري و4 سمات قابلة للتبديل).

### 2. الاستخدام مع `TitanPro.exe` (Windows)
استبدل ملف `index.html` الموجود بجانب `TitanPro.exe` بالنسخة الجديدة؛ تتصل تلقائياً بجميع مسارات `/api/*` وتتحول لوضع المرجع الآمن عند عدم تشغيل المحرك.

### 3. تشغيل خادم Python FastAPI المحلي
```bash
pip install -r requirements.txt
python3 main.py --server --port 8000
```
ثم افتح المتصفح على `http://localhost:8000` (أو استعرض توثيق API عبر `http://localhost:8000/docs`).

### 4. تشغيل واجهة CLI
```bash
python3 cli.py
```

### 5. التثبيت كتطبيق أندرويد (Offline PWA)
افتح رابط GitHub Pages في Chrome على هاتفك الأندرويد:
```text
https://samrahabib48-cyber.github.io/android-titan-pro-gsm/
```
ثم اضغط زر **«📲 تثبيت»** أعلى الشاشة (أو من قائمة Chrome: **Add to Home screen / تثبيت التطبيق**) — يعمل بالكامل **Offline** بعد أول تحميل بفضل `sw.js` و`manifest.json`.

### 6. التشغيل عبر Termux على أندرويد
```bash
git clone https://github.com/samrahabib48-cyber/android-titan-pro-gsm.git
cd android-titan-pro-gsm
chmod +x termux_setup.sh && ./termux_setup.sh
```
ثم افتح `http://127.0.0.1:8000` في متصفح الهاتف.

---

## 🗂️ هيكلية المستودع

```text
android-titan-pro-gsm/
├── index.html                          # الواجهة التفاعلية الكاملة v6.0 (RTL + 17 Studio + Binary Engines)
├── api_server.py                       # خادم FastAPI (33 مسار API — /api/* و /api/v4/* و /api/v6/*)
├── main.py                             # نقطة الدخول الموحدة
├── cli.py                              # واجهة الطرفية للمحترفين
├── requirements.txt                    # اعتماديات Python
├── تعليمات_التشغيل_ويندوز.txt          # دليل التشغيل على ويندوز
├── core/
│   ├── box_catalog.py                  # قاعدة البيانات الموحدة (124 موديل، 76 كود، 78 أمر، 44 AT، 24 CSC...)
│   ├── adb_manager.py
│   ├── fastboot_manager.py
│   ├── qualcomm_edl.py
│   ├── mediatek_brom.py
│   ├── samsung_odin.py
│   ├── firmware_unpacker.py
│   ├── serial_at.py
│   └── driver_doctor.py
├── docs/
│   └── TitanPro_v3.5_Documentation.md  # التوثيق الأصلي للإصدار v3.5
└── releases/
    └── TitanPro_v6_MultiBrand_Suite.zip
```

---

> **ملاحظة الاستخدام المسؤول:** يقتصر هذا المشروع على وظائف الصيانة والتشخيص والتفليش والنسخ الاحتياطي وتحليل الفيرموير الشرعية، ولا يتضمن أدوات تجاوز أقفال الحماية (`FRP / KG / MDM`) أو استغلال ثغرات `Auth / Temp-Root` أو تعديل `IMEI`.

# ⚡ Android Titan Pro GSM Suite v3.5.0 (Ultimate Edition)
> **منظومة برمجية هندسية احترافية شاملة لصيانة وتفليش وتشخيص كافة أجهزة وهواتف أندرويد**

---

## 🌟 نظرة عامة (Overview)
تم تصميم وتطوير أداة **Android Titan Pro** لتكون المنظومة المتكاملة التي تجمع كافة بروتوكولات السوفت وير الاحترافية لهواتف أندرويد في واجهة تفاعلية حديثة بنمط **Obsidian Cyber Dark**، مع دعم التشغيل عبر المتصفح (WebUSB / WebSerial)، والواجهة التفاعلية المستقلة، وطرفية الـ CLI المباشرة، وخادم الـ API المحلي.

---

## 🚀 المعالجات والماركات المدعومة (Supported Platforms)

| المعالج / العلامة التجارية | الأوضاع المدعومة | أبرز العمليات والبروتوكولات |
| :--- | :--- | :--- |
| **Qualcomm (Snapdragon)** | EDL 9008, Fastboot, Diag | بروتوكول Sahara v2، محلل Firehose MBN/ELF، تفكيك XML، بنك نقاط TestPoint |
| **MediaTek (Helio / Dimensity)** | BROM, Preloader, Meta Mode | قراءة ملفات الـ Scatter، تخطي حماية SLA/DAA، حماية وسحب NVRAM و NVDATA |
| **Samsung (Galaxy)** | Odin Download, MTP, Modem AT | فحص Tar.MD5، قراءة PIT، مغير كود الدولة CSC، إطلاق شاشة الاختبار `*#0*#` |
| **Xiaomi / Poco / Redmi** | Fastboot, Sideload, Mi Assistant | فحص مؤشر الحماية من الرجوع (ARB Index)، تفليش الفلاشات الرسمية دون فك البوتلودر |
| **Unisoc / Spreadtrum (SPD)** | Diag, FDL1 / FDL2 | قراءة البارتشنات، فحص الاتصال التسلسلي |
| **Universal Android** | ADB, FastbootD (Dynamic) | فحص العتاد، فحص البطارية، التبديل بين Slot A/B، إيقاف تطبيقات الشركة (Debloat) |

---

## 💎 الميزات الاحترافية غير التقليدية (Unconventional Pro Features)

1. **دعم WebUSB & WebSerial المباشر:**
   - إمكانية ربط الهاتف أو منفذ الـ COM التسلسلي مباشرة من المتصفحات الحديثة (Chrome / Edge) دون الحاجة لبرامج وسيطة.

2. **مختبر الفيرموير المتقدم (ROM & Firmware Lab):**
   - **Payload.bin Extractor:** تفكيك وتجريد ملفات الأوفر-ذا-إير (OTA) لاستخراج `boot.img`, `init_boot.img`, `vbmeta.img`.
   - **Super.img Dynamic Unpacker:** فك وتجزئة البارتشنات الديناميكية الحديثة (`lpunpack` engine) لنظام EROFS و EXT4.
   - **VBMeta AVB2 Patcher:** تعديل فلاج بايت الحماية عند الأوفست `0x7B` إلى `0x03` لتعطيل `dm-verity` و `verification` بضغطة زر.
   - **Samsung LZ4 Engine:** فك ضغط فريمات الـ LZ4 فائقة السرعة لفلاشات سامسونج الحديثة.

3. **مصفوفة الإقلاع الفوري السداسية (Reboot Hub):**
   - أوامر تحويل فورية بضغطة واحدة إلى: Normal System, Recovery, Fastboot, FastbootD, Qualcomm EDL 9008, Samsung Download Mode, ADB Sideload.

4. **طبيب التعريفات والـ Hardware ID (Driver Doctor):**
   - كشف تلقائي لأرقام التعريف الفريدة (`VID/PID`) لأجهزة Google, Qualcomm 9008, MediaTek Preloader/BROM, Samsung MTP/Odin, مع إرشادات فورية لحل مشاكل التعريفات والمثلث الأصفر.

5. **طرفية مودم AT تفاعلية (Modem & Diag Terminal):**
   - إرسال أوامر AT مباشرة مع أزرار ماكرو فورية جاهزة لمعاينة الآيمي، رقم الموديل، كود الدولة، وفحص جودة الإشارة والشبكة.

---

## 🛠️ هيكلية المشروع (Project Architecture)

```text
android_titan_suite/
├── api_server.py           # خادم FastAPI للربط العتادي مع الويب والسطح المكتبي
├── cli.py                  # واجهة الأوامر التفاعلية الملونة للمحترفين
├── main.py                 # نقطة الدخول والتشغيل الموحدة
├── index.html              # تطبيق الواجهة التفاعلية الكامل (Obsidian Cyber)
├── README.md               # التوثيق الشامل ودليل الاستخدام
└── core/
    ├── __init__.py
    ├── adb_manager.py       # إدارة ADB وقراءة الخصائص وحذف تطبيقات النظام
    ├── fastboot_manager.py  # إدارة Fastboot، السلوت A/B، و FastbootD
    ├── qualcomm_edl.py      # بروتوكول Sahara 9008، Firehose، و TestPoints
    ├── mediatek_brom.py     # بروتوكول MTK BROM، ملفات Scatter، و NVRAM
    ├── samsung_odin.py      # فحص Tar.MD5، قراءة ملفات PIT، وقاعدة بيانات CSC
    ├── firmware_unpacker.py # تفكيك payload.bin و super.img وباتش VBMeta
    ├── serial_at.py         # الاتصال بمنافذ المودم وأوامر AT
    └── driver_doctor.py     # فحص وتشخيص تعريفات USB ومطابقة الـ VID/PID
```

---

## 💻 طرق التشغيل والاستخدام (How to Run)

### 1. تشغيل الواجهة الرسومية التفاعلية (Web GUI)
يمكنك فتح ملف `android_titan_pro.html` مباشرة في أي متصفح ويب، أو تشغيل خادم الـ API:
```bash
python3 main.py --server --port 8000
```
ثم فتح المتصفح على: `http://localhost:8000`

### 2. تشغيل واجهة الـ CLI للمحترفين
```bash
python3 main.py --cli
# أو مباشرة:
python3 cli.py
```

### 3. استخدام وحدات الـ Python داخل مشاريعك البرمجية
```python
from core.adb_manager import ADBManager
from core.fastboot_manager import FastbootManager
from core.qualcomm_edl import QualcommEDL

# قراءة أجهزة ADB
adb = ADBManager()
devices = adb.get_devices()
print(devices)

# فحص نقاط التيست بوينت لكوالكوم
edl = QualcommEDL()
print(edl.get_testpoints())
```

---
*تم التطوير بكل فخر لدعم فنيي ومهندسي السوفت وير بأعلى معايير الدقة والاحترافية البرمجية.*

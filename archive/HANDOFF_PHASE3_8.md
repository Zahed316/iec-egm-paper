# Session Handoff: `iec-egm-paper` — فاز ۴ و ۵ (نگارش دوزبانه Q1 برای *Energy* و ممیزی نهایی ارسال) تکمیل‌شده

- **وضعیت کلی:** تمامی فازهای **۰ تا ۵** تکمیل و راستی‌آزمایی شده‌اند (`data/phase5_submission_audit_report.md`: **`10/10 PASS`**).
- **خروجی‌های اصلی فاز ۴–۵ (`manuscript/`):**
  - `manuscript/main_en.tex` + **`manuscript/main_en.pdf`** (`399 KB`, قالب دو‌ستونی الزویر `elsarticle` برای مجله ***Energy***، بدون هیچ خطای کامپایل یا ارجاع نامشخص).
  - `manuscript/highlights_en.tex` (`5` بولت، طول `[77, 77, 69, 66, 69] <= 85` کاراکتر).
  - `manuscript/references.bib` + `data/manuscript_refs_manifest.json` (تولید خودکار توسط `scripts/10_build_verified_bib.py`؛ `32` مرجع دارای DOI تأییدشده + `1` مرجع تاریخی `[No DOI]` `Wepfer1979`؛ `33/33` قبولی آزمون نام خانوادگی نویسنده).
  - `manuscript/manuscript_en.md` (آینه کامل انگلیسی Markdown برای بازبینی سریع).
  - `manuscript/manuscript_fa.md` (نسخه کامل هم‌تراز فصل‌بندی‌شده فارسی پایان‌نامه / مقاله علمی).
  - `scripts/11_audit_manuscript_consistency.py` → `data/phase5_submission_audit_report.md` (`10/10 PASS`, `24/24` لنگر عددی هم‌تراز در هر سه نسخه).
- **اقدامات دستی باقی‌مانده پیش از سابمیت نهایی به مجله *Energy*:**
  1. جایگزینی اطلاعات واقعی نویسنده، وابستگی سازمانی و ایمیل در `manuscript/main_en.tex` (خطوط `27–33`).
  2. *(اختیاری، در صورت دسترسی سازمانی بعدی):* جایگزینی `BM1–BM4` از وضعیت `PENDING_PDF_TABLE` با استخراج جداول PDF اصلی و به‌روزرسانی `data/benchmarks_verified.json` + `scripts/07_validate_benchmarks.py`.
- **آرشیو:** `archive/HANDOFF_PHASE3_8.md` (نسخه پیش از فاز ۴).
- **بکاپ ابری (Google Drive):** پوشه `iec-egm-paper-backup` شامل `main_en.pdf`، `manuscript_en.md`، `manuscript_fa.md`، `references.bib`، `phase5_submission_audit_report.md` و زیرپوشه `benchmark_previews_NOT_FULLTEXT` (۶ فایل پیش‌نمایش ScienceDirect آپلودشده کاربر).

# iec-egm-paper

پروژه پژوهشی مدل‌سازی تحلیلی/نیمه‌تحلیلی و کمینه‌سازی تولید آنتروپی (EGM) در مبدل تبخیری غیرمستقیم (**IEC / M-Cycle**) در حوزه HVAC.

## ساختار مخزن
- `DECISIONS.md` — تصمیم‌های قفل‌شده دامنه پژوهش
- `GLOSSARY.md` — واژه‌نامه قفل‌شده اصطلاحات
- `SESSION_LOG.md` — گزارش کامل سشن پژوهش تا این مرحله
- `scripts/01_fetch_seeds.py` — استخراج و یکتاسازی مقالات بذر از OpenAlex (فقط کتابخانه استاندارد پایتون)
- `scripts/02_snowball_and_gap.py` — زنجیره‌سازی استنادی (پیش‌رو/پس‌رو) و نگاشت شکاف پژوهشی
- `data/seeds_raw.json` — خروجی خام ۲۰ مقاله بذر از OpenAlex
- `data/seeds_table.md` — جدول Markdown مقالات بذر
- `data/snowball_works.json` — خروجی کامل ۴۰۲ مقاله یکتاسازی‌شده و برچسب‌خورده
- `data/gap_matrix.md` — ماتریس شکاف پژوهشی و ۲۵ مقاله برتر

## نحوه اجرا
```bash
export OPENALEX_API_KEY="YOUR_API_KEY"
python3 scripts/01_fetch_seeds.py
python3 scripts/02_snowball_and_gap.py
```

هیچ پکیج خارجی نیاز نیست؛ اسکریپت‌ها صرفاً از کتابخانه‌های استاندارد پایتون استفاده می‌کنند.

# iec-egm-paper

پروژه پژوهشی مدل‌سازی تحلیلی/نیمه‌تحلیلی، کمینه‌سازی تولید آنتروپی سه‌گانه (**EGM**)، استخراج شرایط بهینگی **KKT-پارتو** و ارزیابی **4E** در خنک‌کننده تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف (**Counter-Flow Regenerative M-Cycle Dew-Point IEC**).

## عنوان رسمی قفل‌شده (Phase 1 Locked Title)
- **فارسی:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **English:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*

## ساختار مخزن
- `AGENTS.md` — قواعد همیشه-فعال مخزن (خطوط قرمز استاد، استانداردهای API/کد و سیاست ثبت فشرده `SESSION_LOG.md`)
- `PHASE1_TOPIC_LOCK.md` — **سند نهایی بخش اول:** عنوان دوزبانه، اثبات اصالت، بیانیه نوآوری ۴بندی، جدول تمایز با رقبای ۲۰۱۹–۲۰۲۵ (با DOI) و معماری دولایه 4E
- `DECISIONS.md` — تصمیم‌های علمی و فنی قفل‌شده پروژه و خطوط قرمز استاد
- `GLOSSARY.md` — واژه‌نامه قفل‌شده اصطلاحات و شاخص‌های بی‌بعد ($\mathrm{Be}_{th}, \phi_m, N_s$)
- `SESSION_LOG.md` — گزارش کامل و گام‌به‌گام سشن‌های پژوهش
- `scripts/01_fetch_seeds.py` — استخراج و یکتاسازی ۲۰ مقاله بذر از OpenAlex (فقط کتابخانه استاندارد پایتون)
- `scripts/02_snowball_and_gap.py` — زنجیره‌سازی استنادی (پیش‌رو/پس‌رو روی ۴۰۲ مقاله) و نگاشت شکاف پژوهشی
- `scripts/03_novelty_check.py` — آزمون اصالت بولی و سنجش عدم تشابه عنوان در OpenAlex و CrossRef
- `data/seeds_raw.json` و `data/seeds_table.md` — خروجی خام و جدول مقالات بذر
- `data/snowball_works.json` و `data/gap_matrix.md` — خروجی ۴۰۲ مقاله و ماتریس شکاف پژوهشی
- `data/novelty_check.json` و `data/novelty_report.md` — خروجی آزمون اصالت عنوان و عدم هم‌پوشانی (`Virgin Gap = 0`, `Max Jaccard = 0.333`)

## نحوه اجرا
```bash
export OPENALEX_API_KEY="YOUR_API_KEY"
python3 scripts/01_fetch_seeds.py
python3 scripts/02_snowball_and_gap.py
python3 scripts/03_novelty_check.py
```

هیچ پکیج خارجی نیاز نیست؛ تمام اسکریپت‌های اکتشاف داده صرفاً از کتابخانه‌های استاندارد پایتون استفاده می‌کنند.

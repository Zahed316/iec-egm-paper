# iec-egm-paper

پروژه پژوهشی مدل‌سازی تحلیلی/نیمه‌تحلیلی، کمینه‌سازی تولید آنتروپی سه‌گانه (**EGM**)، استخراج شرایط بهینگی **KKT-پارتو** و ارزیابی **4E** در خنک‌کننده تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف (**Counter-Flow Regenerative M-Cycle Dew-Point IEC**).

## عنوان رسمی قفل‌شده (Locked Bilingual Title)
- **فارسی:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **English:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*

## وضعیت پیشرفت فازها
| فاز | عنوان | وضعیت |
| :---: | :--- | :---: |
| **۰–۱** | اکتشاف ادبیات (`20` بذر، `402` مقاله)، شکاف‌سنجی و قفل موضوع (`Virgin Gap = 0`) | **تکمیل و قفل‌شده** |
| **۲ (`v2.1`)** | معادلات حاکم با ۲۷ DOI تأییدشده، ممیزی خطی‌سازی، استخراج تحلیلی KKT (۶ رژیم، $\mathrm{Be}_{th}^*=0.50$) و دروازه‌های بستار `< 1e-12` | **تکمیل و ممیزی‌شده** |
| **۳** | پکیج حلگر غیرخطی FVM BVP (`src/iec_egm/`)، اعتبارسنجی سه‌مرحله‌ای، جبهه پارتوی ۲هدفه ($\varepsilon_{dp}$ vs $N_s$)، لایه ۲ `4E` + حساسیت سوبول و ۶ شکل برداری Q1 | **تکمیل و ممیزی‌شده** |
| **۳.۵–۳.۸** | ممیزی مستقل علمی/عددی (رفع ۱۴ ایراد داوری: بستار دوحجم‌کنترلی `CV-Core`/`CV-System`، همگرایی `r=0.15` با شتاب اندرسون و پسماندهای محلی `< 1e-10`، `GCI` با $p_{obs}=2.000$، ۶ رژیم KKT مستقل `11/11 pytest`، پارتوی واقعی $\varepsilon$-Constraint با `+37.68%` ابرحجم، بنچمارک OA `Liu et al. 2019`، سوبول `N_base=512 / 4096` با CI 95% و `COP_e,sys=38.2`) | **تکمیل و تأییدشده** |
| **۴–۵** | نگارش مقاله دوزبانه تراز Q1 برای *Energy* (`manuscript/main_en.{tex,pdf}`, `highlights_en.tex`, `references.bib`, `manuscript_{en,fa}.md`) و ممیزی خودکار نهایی ارسال (`10/10 PASS`) | **تکمیل و تأییدشده** |

## ساختار مخزن
### اسناد مرجع و قوانین
- `AGENTS.md` — قواعد همیشه-فعال مخزن (۴ خط قرمز استاد، استانداردهای API/کد، قواعد بستار/KKT/FVM/4E و سیاست ثبت فشرده `SESSION_LOG.md`)
- `PHASE1_TOPIC_LOCK.md` — سند نهایی فاز ۱ (عنوان دوزبانه، بیانیه نوآوری ۴بندی، جدول تمایز با رقبای ۲۰۱۹–۲۰۲۵)
- `PHASE2_MATHEMATICAL_MODEL.md` — مشخصات کامل معادلات حاکم ۱بعدی (`Eq. 1–30`)، اتحاد گیبس–دوهم، گوی–استودولا، لایه ۲ `4E` و جدول بستار (`DOF = 0`)
- `PHASE2_KKT_DERIVATION.md` — استخراج تحلیلی ممیزی‌شده `v2.1` شرایط KKT (`Eq. K1–K22`)، اثربخشی بازیافتی $\varepsilon_{dp}$، انتگرال دقیق اونسگر–بیژن، ۶ رژیم فعال (`LICQ/SOSC`) و قضیه شرطی سطح ۲ $H^*=(\mathcal{B}/\mathcal{A})^{1/4}, \mathrm{Be}_{th}^*=0.50$
- `DECISIONS.md`، `GLOSSARY.md`، `HANDOFF.md`، `SESSION_LOG.md` و `archive/` — لاگ تصمیم‌ها، واژه‌نامه SI، وضعیت تحویل و اسناد آرشیوشده فازهای قبل

### مقاله دوزبانه و کتاب‌شناسی (فاز ۴–۵)
- `manuscript/main_en.tex` و `manuscript/main_en.pdf` — مقاله انگلیسی مرجع در قالب دو‌ستونی الزویر (`elsarticle` برای مجله *Energy*)
- `manuscript/highlights_en.tex` — نکات برجسته ۵بندی مطابق سقف ۸۵ کاراکتر الزویر
- `manuscript/references.bib` — کتاب‌شناسی تولیدشده خودکار (`32` مرجع DOI تأییدشده + `1` مرجع تاریخی `[No DOI]`)
- `manuscript/manuscript_en.md` و `manuscript/manuscript_fa.md` — آینه انگلیسی و نسخه کامل هم‌تراز فصل‌بندی‌شده فارسی پایان‌نامه

### پکیج علمی، پیکربندی و آزمون‌ها (فاز ۳)
- `config/phase3_params.json` — پیکربندی مرکزی پارامترهای استک، ۴ اقلیم، هیدرودینامیک (`baseline_fd` و PDF-gated) و پایه بین‌المللی `2024 USD` لایه ۲
- `src/iec_egm/` — پکیج اصلی: `properties.py`، `hydrodynamics.py`، `bvp_solver.py`، `kkt_analytical.py`، `four_e.py`
- `tests/test_phase3_verification.py` — آزمون‌های مرحله ۱ تا ۳ (`11/11 PASSED`)

### اسکریپت‌ها، داده‌ها و شکل‌ها (`scripts/`, `data/`, `figures/`)
- **فاز ۱–۲ (کتابخانه استاندارد پایتون ۳ فقط):** `scripts/01_fetch_seeds.py` تا `scripts/06_phase2_closure_and_kkt_spotcheck.py` → خروجی‌ها در `data/`
- **فاز ۳ (`numpy`, `scipy`, `matplotlib`, `pytest`):** `scripts/07_validate_benchmarks.py`، `scripts/08_pareto_and_kkt_comparison.py`، `scripts/09_4e_and_sensitivity.py` → `data/phase3_*.{json,md,csv}` و `figures/fig1–fig6.{pdf,png}`
- **فاز ۴–۵ (کتابخانه استاندارد پایتون ۳ + `pdflatex`/`bibtex`):**
  - `scripts/10_build_verified_bib.py` → `manuscript/references.bib` و `data/manuscript_refs_manifest.json`
  - `scripts/11_audit_manuscript_consistency.py` → `data/phase5_submission_audit_report.md` (`10/10 PASS`)

## نحوه اجرا
```bash
# فاز ۱ و ۲ (فقط کتابخانه استاندارد پایتون)
export OPENALEX_API_KEY="YOUR_API_KEY"
python3 scripts/01_fetch_seeds.py
python3 scripts/02_snowball_and_gap.py
python3 scripts/03_novelty_check.py
python3 scripts/04_fetch_eq_refs.py
python3 scripts/05_psychrometric_linearization_audit.py
python3 scripts/06_phase2_closure_and_kkt_spotcheck.py

# فاز ۳ (نیازمند numpy, scipy, matplotlib, pytest)
pip install numpy scipy matplotlib pytest
pytest -v tests/test_phase3_verification.py
python3 scripts/07_validate_benchmarks.py
python3 scripts/08_pareto_and_kkt_comparison.py
python3 scripts/09_4e_and_sensitivity.py

# فاز ۴ و ۵ (کتاب‌شناسی، کامپایل PDF و ممیزی نهایی ارسال)
python3 scripts/10_build_verified_bib.py
(cd manuscript && pdflatex main_en.tex && bibtex main_en && pdflatex main_en.tex && pdflatex main_en.tex)
python3 scripts/11_audit_manuscript_consistency.py
```

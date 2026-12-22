# Session Handoff: `iec-egm-paper` — فاز ۲ (`v2.1`) و فاز ۳ تکمیل و تأییدشده، آماده ورود به فاز ۴ (نگارش مقاله دوزبانه Q1 / پایان‌نامه)

> **Instructions for the next session:** Treat this document together with `AGENTS.md`, `PHASE1_TOPIC_LOCK.md`, `PHASE2_MATHEMATICAL_MODEL.md`, `PHASE2_KKT_DERIVATION.md` (`v2.1`), `DECISIONS.md`, and `GLOSSARY.md` as the authoritative state of the project. Do not re-ask settled Phase 1–3 questions or re-litigate rejected alternatives in Section 3. Confirm briefly in Persian that you have loaded the context, check the 2 open questions in Section 5 (manuscript target journal/format and whether any PDF benchmark tables are available), and proceed directly to **Section 6 (Immediate Next Steps — Phase 4)**.

---

## 1. Objective & Constraints

- **هدف کلان پروژه:** تدوین یک **مقاله پژوهشی بنیادی دوزبانه (فارسی + انگلیسی)** در تراز مجلات **Q1 بین‌المللی** (*Energy*, *Applied Thermal Engineering*, *International Journal of Heat and Mass Transfer*) هم‌تراز با **پایان‌نامه دانشگاهی**.
- **عنوان رسمی قفل‌شده (Locked Bilingual Title):**
  - **EN:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
  - **FA:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **چهار خط قرمز غیرقابل‌مذاکره استاد (فعال در `AGENTS.md`):**
  1. **تمایز صریح از مقاله مادر (`Wang et al., 2019, Energy, 10.1016/j.energy.2019.01.099`):** ترم اصطکاکی $\dot{S}_{gen,\Delta P}$ با $(T(x), P(x))$ موضعی، استخراج تحلیلی KKT در ۶ رژیم (`LICQ/SOSC`)، قانون مجانبی $\mathrm{Be}_{th}^* = 0.50$، ماتریس بی‌بعد $(\mathrm{Be}_{th}, \phi_m, N_s)$ و ارزیابی دولایه 4E.
  2. **ردیابی ۱۰۰٪ DOI و ممنوعیت مطلق اعداد حدسی:** هیچ رابطه یا داده آزمایشگاهی بدون DOI و منبع دقیق وارد نشود؛ داده‌های استخراج‌نشده از PDF با پرچم صریح `PENDING_PDF_TABLE` / `baseline_fd` نگهداری شوند.
  3. **بسته‌بودن کامل ریاضی و فیزیکی:** $\mathrm{DOF}=0$، بستار جفت‌شده `cc` (`< 1e-12`) و `buck` تعدیل‌شده (`< 1e-11`)، شرایط مرزی دوسویه ($x=0, x=L$ با انشعاب $r$).
  4. **معماری دولایه 4E و تحلیل حساسیت پایتون:** هسته بهینه‌سازی کاملاً ترموهیدرولیک (لایه ۱) + ارزیابی پسا-بهینگی 4E و حساسیت تک‌متغیره و چندمتغیره سوبول روی $(T_{in}, \mathrm{RH}_{in}, H, L, r, u_f)$ (لایه ۲).
- **هنجارهای کاری:** مکالمه با کاربر به **فارسی**؛ مستندات علمی **دوزبانه (FA + EN)**؛ `SESSION_LOG.md` همیشه فشرده و تصمیم‌محور؛ انتقال `HANDOFF.md` به `archive/` پس از پایان هر فاز.

---

## 2. Current State & Progress

- **مخزن گیت‌هاب:** `https://github.com/Zahed316/iec-egm-paper` (`/home/antigravity/Zahed316/iec-egm-paper`)، شاخه `main`، آخرین کامیت پیش از این هندآف: **`5ccc748`** (`git status` پاک).
- **محیط پایتون VM:** Python `3.12.16` با `numpy 2.5.5`، `scipy 1.18.1`، `matplotlib 3.11.2`، `pytest 9.2.0` نصب و تأییدشده. پلاگین‌های متصل: `github` (`Zahed316`)، `gdrive`، و `$OPENALEX_API_KEY`.
- **وضعیت فازها:**
  - **فاز ۰ و ۱:** **۱۰۰٪ تکمیل و قفل‌شده** (`20/20` بذر، `402` مقاله یکتا، `Virgin Gap = 0`, `Max Jaccard = 0.333`).
  - **فاز ۲ (`v2.1` — پس از ممیزی مستقل علمی، کامیت `d81a80e`):** **۱۰۰٪ تکمیل، ممیزی‌شده و تأییدشده.**
    - `scripts/04_fetch_eq_refs.py` → `27/27 resolved & author-verified` (`data/phase2_eq_refs.md`).
    - `scripts/05_psychrometric_linearization_audit.py` → بازه تطبیقی امن روی ۴ اقلیم ($R^2 \in [0.9681, 0.9980]$).
    - `PHASE2_KKT_DERIVATION.md` (`v2.1`) → اصلاح ضریب ۴ Fanning ($\Delta P_d = 12\mu L u_{in}/H^2$)، تفکیک $(1+r)$ (افت فشار شاخه) از $(1+r^2)$ (توان هیدرولیکی)، اثربخشی بازیافتی $\varepsilon_{dp}(C^*,N)$ (`Eq. K11b`)، انتگرال دقیق اونسگر–بیژن (`Eq. K17`)، ۶ رژیم فعال KKT (`LICQ/SOSC`)، و قانون مجانبی دقیق $H^* = (\mathcal{B}/\mathcal{A})^{1/4}$ (`1.959 mm`) و $\mathrm{Be}_{th}^* = 1/2 = 0.50$.
    - `scripts/06_phase2_closure_and_kkt_spotcheck.py` → **تمام ۴ دروازه `PASS`:** انرژی `8.611e-16`، گیبس–دوهم `1.088e-13`، گوی–استودولا `6.313e-14`، پیوستگی $C^*=1$ برابر `6.947e-11` (`eps_dp_err=4.441e-16`)، گرادیان تحلیلی ۱۶مؤلفه‌ای `2.956e-09`، تطابق `Eq. K17` با GL16×64 برابر `1.557e-13`، و `Be_th* = 0.500000`.
  - **فاز ۳ (کامیت `7e271ef` + به‌روزرسانی `AGENTS.md` و `README.md` در `5ccc748`):** **۱۰۰٪ تکمیل و تأییدشده.**
    - **مرحله ۱ (`pytest -v tests/test_phase3_verification.py`):** **`6/6 PASSED`** (بستار جفت‌شده `cc < 1e-12` و `buck` تعدیل‌شده `< 1e-11` داخل حلگر غیرخطی FVM BVP، استقلال از شبکه مرتبه دوم `N=50..400`، تکینگی `0/0` در $\mathrm{Le}_f$، ناوردایی نگاشت استک `< 1e-14`، جفت‌شدن $\Delta P_{turn}$، حلگر مستقیم ۶ رژیم KKT با `LICQ/SOSC`).
    - **مرحله ۲ (`scripts/07_validate_benchmarks.py` → `data/phase3_benchmark_validation.md`):** دروازه سخت `PENDING_PDF_TABLE` برای ۴ بنچمارک بدون هیچ عدد حدسی + **اثبات کمی خط قرمز ۱ (Wang et al. 2019 vs. پژوهش حاضر):** مدل بدون اصطکاک به کران پایین $H = 1.50\,\mathrm{mm}$ ($\Delta P = 256.0\,\mathrm{Pa}$) سقوط می‌کند، در حالی که مدل ۳مؤلفه‌ای جفت‌شده کمینه داخلی مشخص در **$H^* = 2.50\,\mathrm{mm}$** ($\mathrm{Be}_{th} = 0.744, \phi_m = 0.193$) دارد.
    - **مرحله ۳ (`scripts/08_pareto_and_kkt_comparison.py` → `data/phase3_kkt_vs_bvp.md`, `data/phase3_pareto_front.csv`):**
      - مقایسه ۴ اقلیم KKT vs BVP روی استک متقارن ($N_{sides}=2$): $\mathrm{Be}_{th,KKT}^* \in [0.479, 0.509]$ (حول حد تحلیلی `0.50`) در برابر $\mathrm{Be}_{th,BVP}^* \in [0.514, 0.820]$؛ خطای خطی‌سازی $T_{sup}$ از `0.04 K` (`Cool-Dry`) و `0.10 K` (`Moderate-Dry`) تا `1.30 K` (`Hot-Dry`).
      - جبهه پارتوی ۲هدفه قفل‌شده ($\max\varepsilon_{dp}$ در برابر $\min N_s$ تحت $\dot{Q}_{cool}\ge 1500\,\mathrm{W}, \Delta P_{branch,w}\le 300\,\mathrm{Pa}, \mathrm{Re}_{D_h}\le 2300$): **`9` نقطه نامغلوب** تأییدشده روی `n_cells=120, tol=1e-13`؛ **نقطه زانویی (`Knee Optimum`):** $\varepsilon_{dp} = 0.657$، $\varepsilon_{wb} = 0.971$، $N_s = 0.0009$، $\mathrm{Be}_{th} = 0.887$، $\phi_m = 0.199$، $H = 4.14\,\mathrm{mm}$، $L = 0.91\,\mathrm{m}$، $r = 0.339$، $u_f = 1.39\,\mathrm{m/s}$، $\Delta P_{branch,w} = 42.7\,\mathrm{Pa}$.
    - **لایه ۲ 4E و حساسیت سراسری سوبول (`scripts/09_4e_and_sensitivity.py` → `data/phase3_4e_sensitivity_report.md`):**
      - مبنای اقتصادی: `International Baseline (2024 USD)` (`ASSUMED_BASELINE_SENSITIVITY_SWEPT ±50%`)؛ حالت مرجع اگزرژی: هوای محیط ورودی $(T_{in}, P_{in}, \mathrm{RH}_{in})$.
      - **نقطه زانویی:** $\mathrm{COP}_e = 153.1$، $\mathrm{WUR} = 1.88\,\mathrm{kg/kWh}$، $\eta_{ex} = 20.63\%$، $\Delta\dot{m}_{\mathrm{CO_2},ann} = 987.0\,\mathrm{kg/yr}$، و $\mathrm{UCC} = 0.0833\,\mathrm{USD/kWh}$.
      - **حساسیت سراسری سوبول (`128` اجرای BVP):** `RH_in` حاکم بر $N_s$ (`S_Ti = 1.075`)، فاصله کانال `H` حاکم بر $\mathrm{Be}_{th}$ (`S_Ti = 0.933`)، و $(H, \mathrm{RH}_{in}, \mathrm{CEPCI})$ عوامل تعیین‌کننده $\mathrm{UCC}$ (`0.0434–0.1231 USD/kWh` در جاروب `±50%` `CEPCI`).
    - **۶ شکل برداری تراز Q1 (`figures/fig1` تا `fig6`, هر دو فرمت `PDF` و `PNG 300 DPI`)** آماده درج در مقاله هستند.
  - **فاز ۴ (نگارش مقاله دوزبانه Q1 / پایان‌نامه):** **آماده شروع.**

---

## 3. Decisions Made (and Rejected Alternatives)

| محور تصمیم | انتخاب قفل‌شده | گزینه‌های ردشده و دلیل رد |
| :--- | :--- | :--- |
| **مقیاس‌بندی آرام و KKT (`v2.1`)** | $\Delta P_d = 12\mu L u_{in}/H^2$ (Fanning)، تفکیک $\Delta P_{branch,w}\propto(1+r)$ از $\dot{W}_{hyd,fric}\propto(1+r^2)$، مقیاس‌بندی $H^{-2}$، $H^*=(\mathcal{B}/\mathcal{A})^{1/4}$، $\mathrm{Be}_{th}^*=0.50$، ۶ رژیم فعال KKT با `LICQ/SOSC` | ترکیب دارسی $1/2$ با $f_F\mathrm{Re}=24$ (خطای ضریب ۴)، عامل آشفته $(1+r^3)$، توان نادرست $H^{-3}$ و $\mathrm{Be}_{th}^*=0.60$، طبقه‌بندی ناقص ۳ رژیم |
| **پایداری عددی FVM BVP** | گام کرانک–نیکولسونِ بدون قید پایدار (`Eq. 16`) در حلقه تکرار + یک گام نهایی دقیق پایستگی آنتالپی هنگام همگرایی (`< 1e-13`) + حفاظ $P\ge 5000\,\mathrm{Pa}, \omega\ge 10^{-7}$ + رفع تکینگی `0/0` در $\mathrm{Le}_f$ | تفریق صریح آنتالپی در تکرار (تقویت خطا با ضریب $2500$ و واگرایی در $r=0.15$) |
| **جبهه پارتو** | دوهدفه قفل‌شده ($\max\varepsilon_{dp}$ vs $\min N_s$) تحت بار برودتی ثابت $\dot{Q}_{cool}\ge 1500\,\mathrm{W}$ و قیدهای $\Delta P_{max}, \mathrm{Re}\le 2300$ روی استک `N_sides=2` | پارتوی ۳هدفه با $\Delta P_{branch,w}$ هم‌خط، یا حذف قید $\dot{Q}_{req}$ (سقوط بدیهی به $u_{f,min}$) |
| **حالت مرجع اگزرژی لایه ۲** | هوای محیط ورودی $(T_{in}, P_{in}, \mathrm{RH}_{in})$ مطابق Çalışkan (2011) و Farmahini Farahani (2012) $\implies \eta_{ex}=20.63\%$ | حالت مرجع ثابت $25^\circ\mathrm{C}$ وقتی $T_{in}=35^\circ\mathrm{C}$ است (باعث $ex_{in} > ex_{sup}$ و $\eta_{ex}=0\%$) |
| **دروازه خط قرمز ۲** | حالت `baseline_fd` + `PENDING_PDF_TABLE` در `data/benchmarks_verified.json` تا زمان استخراج جداول از PDF | درج اعداد حدسی برای نقاط آزمایشگاهی بنچمارک‌ها یا ضرایب $(C_4, m, K_{turn})$ |

---

## 4. Key Facts, Artifacts & References

- **اسناد مرجع ریشه:** `AGENTS.md`، `README.md`، `PHASE1_TOPIC_LOCK.md`، `PHASE2_MATHEMATICAL_MODEL.md`، `PHASE2_KKT_DERIVATION.md`، `DECISIONS.md`، `GLOSSARY.md`، `SESSION_LOG.md`، و `archive/{HANDOFF.md, HANDOFF_PHASE2.md, PHASE2_PLAN.md}`.
- **کد و پیکربندی فاز ۳:** `config/phase3_params.json`، `src/iec_egm/{__init__,properties,hydrodynamics,bvp_solver,kkt_analytical,four_e}.py`، `tests/test_phase3_verification.py`.
- **اسکریپت‌ها و گزارش‌ها:**
  - `scripts/01`–`06` → `data/{seeds_table,gap_matrix,novelty_report,phase2_eq_refs,linearization_audit,phase2_spotcheck_report}.md`
  - `scripts/07_validate_benchmarks.py` → `data/phase3_benchmark_validation.{json,md}` + `figures/fig1–fig2.{pdf,png}`
  - `scripts/08_pareto_and_kkt_comparison.py` → `data/phase3_kkt_vs_bvp.{json,md}`, `data/phase3_pareto_front.csv` + `figures/fig3–fig4.{pdf,png}`
  - `scripts/09_4e_and_sensitivity.py` → `data/phase3_4e_sensitivity.{json,md}`, `data/phase3_pareto_4e.csv` + `figures/fig5–fig6.{pdf,png}`

---

## 5. Open Questions & Blockers (Before Drafting Phase 4 Final Manuscript)

1. **قالب خروجی فاز ۴ (Manuscript Format & Target Journal):**
   - آیا مقاله انگلیسی در قالب **LaTeX (Elsevier `elsarticle` برای *Energy* / *Applied Thermal Engineering* / *IJHMT*)** + نسخه **Markdown/LaTeX فارسی (فصول پایان‌نامه)** نوشته شود، یا ابتدا نسخه کامل Markdown دوزبانه (`manuscript/`) تولید و سپس به LaTeX تبدیل شود؟
2. **جداول آزمایشگاهی PDF بنچمارک‌ها (`PENDING_PDF_TABLE`):**
   - در حال حاضر در بخش اعتبارسنجی مقاله باید به‌طور صادقانه وضعیت `baseline_fd` و دروازه `PENDING_PDF_TABLE` ذکر شود (یا اگر کاربر در سشن جدید جداول PDF بنچمارک ۱–۴ را ارائه دهد، پیش از نگارش بخش Validation در `data/benchmarks_verified.json` درج و `scripts/07` مجدداً اجرا شود).

---

## 6. Immediate Next Steps (Phase 4 Roadmap)

1. **تعیین ساختار و قالب مقاله/پایان‌نامه (`manuscript/`):**
   - طراحی سرفصل‌های استاندارد مجلات Q1 (Abstract, Highlights, Nomenclature, 1. Introduction + Equation-Level Novelty Comparison Table vs. Wang et al. 2019, 2. Mathematical & Thermodynamic Model, 3. Analytical KKT Derivation & Asymptotic Scaling, 4. Numerical Verification & Validation Framework, 5. Results & Discussion [Axial Profiles, Wang-2019 Ablation, KKT vs. BVP 4-Climate Audit, 6-Regime Map, 2-Obj Pareto Front, Tier-2 4E & Global Sobol Sensitivity], 6. Conclusions & Limitations).
2. **تولید فایل کتاب‌شناسی معتبر (`manuscript/references.bib`):**
   - ساخت خودکار BibTeX مستقیماً از `data/phase2_eq_refs.json` و `data/seeds_raw.json` (۱۰۰٪ DOIهای راستی‌آزمایی‌شده، بدون هیچ استناد حافظه‌ای).
3. **نگارش بخش‌به‌بخش مقاله انگلیسی Q1 + همتای فارسی (یا گزارش جامع پایان‌نامه) با ارجاع دقیق به `figures/fig1–fig6` و جداول عددی واقعی `data/phase3_*.md`.**
4. **ممیزی نهایی (چک‌لیست داوران Q1، تطابق نمادها با `GLOSSARY.md`، تطابق همه اعداد متن با `data/phase3_*.json`، و آرشیو این `HANDOFF.md` پس از تکمیل فاز ۴).**

# Session Handoff: `iec-egm-paper` — فاز ۳.۵–۳.۸ (ممیزی کامل ۱۴ ایراد داوری) تکمیل و تأییدشده، آماده ورود به فاز ۴ (نگارش مقاله دوزبانه Q1 / پایان‌نامه)

> **Instructions for the next session:** Treat this document together with `AGENTS.md`, `PHASE1_TOPIC_LOCK.md`, `PHASE2_MATHEMATICAL_MODEL.md`, `PHASE2_KKT_DERIVATION.md` (`v2.1` + conditional $\mathrm{Be}_{th}^*=0.50$), `DECISIONS.md` (Sections 1–8), `GLOSSARY.md`, and `data/phase3_5_audit_resolution.md` as the authoritative state of the project. Do not re-ask settled Phase 1–3.8 questions or re-litigate rejected alternatives in Section 3. Confirm briefly in Persian that you have loaded the context, check the single open preference in Section 5 (manuscript format/target journal), and proceed directly to **Section 6 (Immediate Next Steps — Phase 4)**.

---

## 1. Objective & Constraints

- **هدف کلان پروژه:** تدوین یک **مقاله پژوهشی بنیادی دوزبانه (انگلیسی به‌عنوان نسخه مرجع + همتای فارسی پایان‌نامه)** در تراز مجلات **Q1 بین‌المللی** (*Energy*, *Applied Thermal Engineering*, *International Journal of Heat and Mass Transfer*).
- **عنوان رسمی قفل‌شده (Locked Bilingual Title):**
  - **EN:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
  - **FA:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **چهار خط قرمز غیرقابل‌مذاکره استاد (فعال در `AGENTS.md`):**
  1. **تمایز صریح از مقاله مادر (`Wang et al., 2019, Energy, 10.1016/j.energy.2019.01.099`):** ترم اصطکاکی $\dot{S}_{gen,\Delta P}$ با $(T(x), P(x))$ موضعی، استخراج تحلیلی KKT در ۶ رژیم مستقل (`LICQ/SOSC`, `0/81` fallback)، قضیه مجانبی شرطی سطح ۲ $\mathrm{Be}_{th}^* = 0.50$، ماتریس بی‌بعد $(\mathrm{Be}_{th}, \phi_m, N_s)$، مقایسه Ceteris-Paribus در ۴ اقلیم و تحت $\dot{Q}_{cool}=1500\,\mathrm{W}$، و ارزیابی دولایه 4E سناریومحور.
  2. **ردیابی ۱۰۰٪ DOI و ممنوعیت مطلق اعداد حدسی:** هیچ رابطه یا داده آزمایشگاهی بدون DOI و منبع دقیق وارد نشود؛ `BM1–BM4` صادقانه با پرچم `PENDING_PDF_TABLE` بمانند و هرگز به‌عنوان «اعتبارسنجی آزمایشگاهی تکمیل‌شده» گزارش نشوند. اعتبارسنجی تجربی واقعی بر پایه بنچمارک دسترس‌باز **`BM5_OA` (`Liu et al., 2019`, `10.1016/j.enbuild.2019.05.038`)** با ذکر شفاف تفاوت هندسه/فیلم ریزشی انجام شده است.
  3. **بسته‌بودن کامل ریاضی و فیزیکی:** $\mathrm{DOF}=0$، بستار دوحجم‌کنترلی `CV-Core` و `CV-System` (`< 1e-12` در `cc`، `< 1e-11` در `buck` تعدیل‌شده)، گزارش هم‌زمان پسماند خام و تعدیل‌شده Buck، ۵ پسماند معادله محلی `< 1e-10`، مرتبه دوم رسمی `GCI` ($p_{obs,fine}=2.000$، $\mathrm{GCI}_{fine} \le 9.55\times 10^{-6}\%$) و تله‌متری حفاظ‌های عددی (`guards_active = False`).
  4. **معماری دولایه 4E و حساسیت آماری همگراشده:** لایه ۱ ترموهیدرولیک ناب + لایه ۲ سناریومحور (`COP_e,core` vs `COP_e,sys`, ماتریس تعرفه آب/برق و مقایسه با چیلر مرجع) + تحلیل حساسیت سراسری سوبول همگرا (`N_base = 512 / 4,096` اجرای BVP با CI 95% بوت‌استرپ و پایداری ۳ بذر اسپیرمن `1.0000`).
- **هنجارهای کاری:** مکالمه با کاربر به **فارسی**؛ مستندات علمی **دوزبانه (EN مرجع + FA)**؛ `SESSION_LOG.md` همیشه فشرده و تصمیم‌محور؛ `HANDOFF.md`های قبلی در `archive/` نگهداری می‌شوند (`archive/HANDOFF.md`, `archive/HANDOFF_PHASE2.md`, `archive/HANDOFF_PHASE3.md`).

---

## 2. Current State & Progress

- **مخزن گیت‌هاب:** `https://github.com/Zahed316/iec-egm-paper` (`/home/antigravity/Zahed316/iec-egm-paper`)، شاخه `main`.
- **بکاپ ابری (Google Drive):** پوشه بکاپ `iec-egm-paper-backup` روی Google Drive حساب متصل (`chatgptbehzad@gmail.com`) شامل آخرین `HANDOFF.md`، گزارش ممیزی `phase3_5_audit_resolution.md`، گزارش‌های `data/phase3_*.md`، شکل‌های `fig1–fig6`، آرشیو فشرده کد/داده، و PDF مرجع OA (`Liu et al., 2019` از Zenodo).
- **وضعیت محیط پایتون VM:** Python `3.12.16`، `numpy 2.5.5`، `scipy 1.18.1`، `matplotlib 3.11.2`، `pytest 9.2.0`، `pypdf 7.4.2` (`4` هسته CPU). پلاگین‌های متصل: `github` (`Zahed316`)، `gdrive`، و `$OPENALEX_API_KEY`.
- **وضعیت فازها:**
  - **فاز ۰–۱:** **۱۰۰٪ تکمیل و قفل‌شده** (`20/20` بذر، `402` مقاله یکتا، `Virgin Gap = 0`, `Max Jaccard = 0.333`).
  - **فاز ۲ (`v2.1`):** **۱۰۰٪ تکمیل و تأییدشده** (`27/27` DOI، `scripts/05` PASS، `scripts/06` 4/4 PASS: انرژی `8.611e-16`، آنتروپی `1.088e-13`، گوی–استودولا `6.313e-14`، `Be_th* = 0.500000`).
  - **فاز ۳ و ممیزی مستقل فاز ۳.۵–۳.۸ (`review.md` — تمامی ۱۴ ایراد برطرف‌شده):** **۱۰۰٪ تکمیل، بازبینی‌شده و تأییدشده.**
    - **مجموعه آزمون‌ها (`pytest -v tests/test_phase3_verification.py`):** **`11/11 PASSED`** (`35.61s`).
    - **موج ۱ (حلگر FVM، بستار دوحجم‌کنترلی، پسماندهای محلی، حفاظ‌ها و `GCI`):**
      - رفع باگ عدم همگرایی در `r=0.15` (خطای انرژی `0.086` قبلی در `Hot-Dry` → `1.06e-15` با حلگر سلولی جفت‌شده مرطوب + شتاب اندرسون ایمن در `14–15` تکرار؛ ۵ پسماند محلی `< 1e-10`؛ `guards_active = False`).
      - حذف $+\dot{W}_{hyd}$ تکراری از `Eq. (27)` در `CV-Core`؛ استفاده از `res.T_makeup` واقعی در `four_e.py` (`cv_core/cv_sys_exergy_rel_res` برابر `6.17e-14 / 6.05e-14` در `cc` و `7.24e-14 / 7.07e-14` در `buck` تعدیل‌شده).
      - گزارش هم‌زمان پسماند خام (`1.31e-3–2.07e-3` ناشی از انحنای تجربی Buck) و تعدیل‌شده (`<= 5.08e-13`) + `cc` خام (`<= 5.91e-13`).
      - `run_grid_convergence_study` ($N=50, 100, 200, 400$): $p_{obs,fine} = 2.000$ روی `T_sup, eps_dp, dP_branch_w, S_gen_local_tot`؛ $\mathrm{GCI}_{fine} \le 9.55\times 10^{-6}\%$.
    - **موج ۲ (۶ رژیم مستقل KKT، شرطی‌بودن $\mathrm{Be}_{th}^*=0.50$، پارتوی واقعی $\varepsilon$-Constraint، بنچمارک OA و مقایسه Wang 2019):**
      - شمارش کامل مجموعه‌های فعال KKT + پرچم صریح `is_slsqp_fallback` + تست مستقل هر ۶ رژیم I–VI (`0/81` fallback در نقشه `9x9`؛ رژیم I اکید با `fixed_L=0.8`).
      - `BM1–BM4` صادقانه **`PENDING_PDF_TABLE`** (تأییدشده در OpenAlex: `BM1/BM2/BM4` فاقد نسخه OA و `BM3` پشت چالش Cloudflare؛ هیچ فایل PDF توسط کاربر در دسترس نیست).
      - بنچمارک تجربی دسترس‌باز **`BM5_OA` (`Liu et al., 2019`, `10.1016/j.enbuild.2019.05.038`)** از Zenodo: ۱۷ ردیف Table 2 (فیلم ریزشی گرم: `MAE=3.22°C`, `RMSE=3.50°C`, `Mean Bias=-3.22°C`) + نقطه فیلم نازک Table 3 Test 8 (پمپ خاموش: `T_sup_pred=16.57°C` vs `17.8°C`, خطای `1.23°C` / `6.89%`، خطای ظرفیت `1.30%`).
      - مقایسه Ceteris-Paribus **Wang et al. (2019)** (`H in [1.5, 8.0] mm`): در $u_f=1.2\,\mathrm{m/s}$ مدل ۲مؤلفه‌ای در همه اقلیم‌ها به `1.50 mm` سقوط می‌کند، ولی ۳مؤلفه‌ای در `Hot-Dry=1.75 mm`, `Moderate-Dry=2.50 mm`, `Cool-Dry=2.75 mm`, `Humid=8.00 mm` قرار می‌گیرد؛ در بار برودتی ثابت $\dot{Q}_{cool}=1500\,\mathrm{W}$ (`Moderate-Dry`): `H*_2term=1.50 mm (91.9 Pa)` → `H*_3term=2.25 mm (40.9 Pa, Be_th*=0.828, phi_m*=0.135)`.
      - **KKT vs BVP (۴ اقلیم، قیود دقیق در `n_cells=120, tol=1e-13`, `guards_active=False`):**
        - `Hot-Dry`: `KKT H*=1.78mm, r*=0.283, Be*=0.509` | `BVP H*=2.49mm, r*=0.198, Be*=0.879, Q=1805.1W, dT_lin=1.23K, S_gap=21.14%`
        - `Moderate-Dry`: `KKT H*=2.38mm, r*=0.278, Be*=0.491` | `BVP H*=2.60mm, r*=0.241, Be*=0.614, Q=1504.6W, dT_lin=0.08K, S_gap=5.04%`
        - `Humid`: `KKT H*=3.31mm, r*=0.184, Be*=0.479` | `BVP H*=3.31mm, r*=0.216, Be*=0.501, Q=802.4W, dT_lin=1.41K, S_gap=15.04%`
        - `Cool-Dry`: `KKT H*=2.56mm, r*=0.344, Be*=0.483` | `BVP H*=2.67mm, r*=0.335, Be*=0.579, Q=1103.2W, dT_lin=0.13K, S_gap=6.34%`
      - **جبهه پارتوی مقید $\varepsilon$-Constraint (`max eps_dp` vs `min N_s` تحت قیود سخت دقیق):** **`17` نقطه نامغلوب** (`n_cells=120, tol=1e-13`, `guards_active=False`, `Q >= 1504.4 W`, `dP <= 299.11 Pa`, `Re <= 356.0`)؛ مغلوب‌کردن **`100%` (`6/6`)** جبهه پایه سوبول با **`+37.68%`** افزایش ابرحجم؛ هم‌مکانی **Utopia-Distance Compromise** و **Max-Curvature Knee** در `idx=13` ($\varepsilon_{dp}=0.9804, N_s=0.000459, \mathrm{Be}_{th}=0.676, \phi_m=0.130, H=2.14\,\mathrm{mm}, L=1.20\,\mathrm{m}, r=0.336, u_f=0.416\,\mathrm{m/s}, \Delta P=62.3\,\mathrm{Pa}, A_s=134.1\,\mathrm{m^2}$). *(نکته فیزیکی برای مقاله: در نقطه اکسترمم $\Delta P=299.1\,\mathrm{Pa}$ مقدار $\varepsilon_{dp}=1.0017$ به‌دلیل افت فشار موضعی کانال مرطوب و پایین‌آمدن $T_{dp}(P_w)$ به اندازه `~0.032 K` کاملاً فیزیکی است.)*
    - **موج ۳ (همگرایی آماری سوبول و 4E سناریومحور):**
      - **نقطه زانویی (`idx=13`, `Q_cool = 1504.4 W`):**
        - هسته ناب (`0 Pa, 0 W`): `W_elec = 9.32 W`, `COP_e,core = 161.3`, `eta_ex = 37.04%`, `dM_CO2 = 442.9 kg/yr`, `UCC = 0.4293 USD/kWh`.
        - واحد پکیج‌شده واقع‌گرایانه (`80 Pa, 15 W`): `W_elec = 39.39 W`, **`COP_e,sys = 38.2`**, `eta_ex = 29.66%`, `dM_CO2 = 415.9 kg/yr`, `UCC_pkg = 0.4333 USD/kWh` (هم‌تراز با مقادیر تجربی `Liu et al. 2019`: `20.0–42.8`).
        - واحد کانالی استاتیک بالا (`150 Pa, 25 W`): `W_elec = 62.58 W`, `COP_e,sys = 24.0`, `eta_ex = 25.71%`, `dM_CO2 = 395.0 kg/yr`, `UCC_duct = 0.4364 USD/kWh`.
        - چیلر تراکمی مرجع (`COP_vc=3.0`, `c_vc=350 USD/kW`): `W_vc = 501.47 W`, `UCC_vc,op = 0.0400`, `UCC_vc,tot = 0.0657 USD/kWh` (در ماتریس تعرفه آب `1.5–10 USD/m³` و برق `0.08–0.25 USD/kWh`: نسبت `UCC_pkg/UCC_vc,tot` از `8.52×` به `4.01×` در برق گران کاهش می‌یابد).
      - **تحلیل سوبول همگرا (`N_base = 16, 64, 256, 512`، کل `8,192` اجرای BVP، `0` ناموفق/حفاظ‌دار، مقادیر خام بدون برش + بوت‌استرپ ۹۵٪ `B=1000` + پایداری ۳ بذر اسپیرمن `1.0000`):**
        - $N_s$: `RH_in = 0.700 [0.609, 0.806]`, `r = 0.173 [0.145, 0.206]`, `T_in = 0.107 [0.091, 0.126]`.
        - $\mathrm{Be}_{th}$: `H = 0.645 [0.545, 0.762]`, `RH_in = 0.175 [0.143, 0.211]`, `L = 0.129 [0.104, 0.157]`.
        - $\mathrm{UCC}$: `u_f = 0.363 [0.289, 0.453]`, `RH_in = 0.279 [0.218, 0.352]`, `L = 0.194 [0.149, 0.251]`, `H = 0.127 [0.095, 0.162]`.
    - **شکل‌های برداری تراز Q1 (`figures/fig1–fig6`, `PDF + PNG 300 DPI`)** همگی بازتولید و از نظر بصری بررسی شده‌اند (`fig2` پس از اصلاح بریدگی عنوان زیرنمودار `b` دوباره تولید شد).
  - **فاز ۴ (نگارش مقاله دوزبانه Q1 / پایان‌نامه):** **آماده شروع.**

---

## 3. Decisions Made (and Rejected Alternatives)

| محور تصمیم | انتخاب قفل‌شده | گزینه‌های ردشده و دلیل رد |
| :--- | :--- | :--- |
| **بستار اگزرژی دوحجم‌کنترلی** | تفکیک دقیق `CV-Core` (بدون $+\dot{W}_{hyd}$ تکراری) و `CV-System` (فن+موتور) + استفاده از `res.T_makeup` واقعی | افزودن $+\dot{W}_{hyd}$ روی `ex(T,ω,P)` (دوباره‌شماری) یا هاردکد `T_in` به‌جای `T_makeup` |
| **پایداری حلگر FVM BVP** | حلگر سلولی جفت‌شده مرطوب + شتاب اندرسون ایمن (`14–15` تکرار در `r=0.15`) + محاسبه ۵ پسماند محلی + گزارش هم‌زمان پسماند خام و تعدیل‌شده Buck | تکرار کند پیکارد (باگ `energy_rel_res=0.086` در `Hot-Dry`) یا پنهان‌کردن پسماند خام Buck |
| **KKT و $\mathrm{Be}_{th}^*=0.50$** | شمارش کامل مجموعه‌های فعال، `is_slsqp_fallback` صریح، `fixed_L=0.8` برای رژیم I اکید، و بیان شرطی ۵فرضی $\mathrm{Be}_{th}^*=0.50$ | ادعای قانون عمومی $\mathrm{Be}_{th}^*=0.50$ یا تست ناقص فقط ۲ رژیم |
| **جبهه پارتو و نقطه زانو** | بهینه‌سازی مقید $\varepsilon$-Constraint با قیود سخت دقیق (`17` نقطه) + گزارش هم‌زمان `Utopia-Distance` و `Max-Curvature Knee` | نمونه‌برداری سوبول به‌عنوان جبهه اصلی یا تلورانس‌های شل (`0.99`, `302`, `2302`) |
| **اعتبارسنجی تجربی (`BM1–BM5_OA`)** | `BM5_OA` (`Liu et al., 2019` OA Zenodo) با ذکر شفاف تفاوت مدل + نگه‌داشتن صادقانه `BM1–BM4` روی `PENDING_PDF_TABLE` | حدس‌زدن یا دیجیتایز تقریبی از روی نمودار، یا ادعای «تکمیل اعتبارسنجی تجربی» برای `BM1–BM4` |
| **سوبول و 4E** | نردبان `N_base=16..512` خام بدون برش + بوت‌استرپ ۹۵٪ + ۳ بذر؛ تفکیک `COP_e,core` از `COP_e,sys` واقعی؛ مقایسه با چیلر مرجع و تعرفه کم‌آب | `N_base=16` با برش `max(0, ...)` یا گزارش صرف `COP_e,core = 153–161` به‌عنوان عملکرد دستگاه واقعی |

---

## 4. Key Facts, Artifacts & References

- **اسناد مرجع ریشه:** `AGENTS.md`، `README.md`، `PHASE1_TOPIC_LOCK.md`، `PHASE2_MATHEMATICAL_MODEL.md`، `PHASE2_KKT_DERIVATION.md`، `DECISIONS.md`، `GLOSSARY.md`، `SESSION_LOG.md`، و `archive/{HANDOFF.md, HANDOFF_PHASE2.md, HANDOFF_PHASE3.md, PHASE2_PLAN.md}`.
- **گزارش ممیزی جامع ۱۴ ایراد `review.md`:** `data/phase3_5_audit_resolution.md`.
- **کد و پیکربندی:** `config/phase3_params.json`، `src/iec_egm/{__init__,properties,hydrodynamics,bvp_solver,kkt_analytical,four_e}.py`، `tests/test_phase3_verification.py`.
- **داده و شکل‌ها:** `data/benchmarks_verified.json`، `data/phase3_benchmark_validation.{json,md}`، `data/phase3_kkt_vs_bvp.{json,md}`، `data/phase3_pareto_front.csv`، `data/phase3_pareto_4e.csv`، `data/phase3_4e_sensitivity.{json,md}`، `figures/fig1–fig6.{pdf,png}` (`data/.sobol_cache/` در `.gitignore`).

---

## 5. Open Questions & Blockers (Single Preference Before Drafting Phase 4)

1. **قالب خروجی فاز ۴ (Manuscript Format & Target Journal):**
   - آیا مقاله انگلیسی مرجع در قالب **LaTeX (`elsarticle` برای *Energy* / *Applied Thermal Engineering* / *IJHMT*)** + نسخه فارسی هم‌تراز (Markdown/LaTeX فصول پایان‌نامه) تولید شود، یا ابتدا نسخه کامل Markdown در `manuscript/`؟
   - *(توجه: موضوع PDFهای `BM1–BM4` بسته شده است؛ کاربر هیچ فایلی ندارد و پروژه با استراتژی صادقانه `BM5_OA` + `PENDING_PDF_TABLE` آماده نگارش است.)*

---

## 6. Immediate Next Steps (Phase 4 Roadmap)

1. **ایجاد ساختار `manuscript/` و فایل کتاب‌شناسی معتبر (`manuscript/references.bib`):** تولید خودکار BibTeX فقط از `data/phase2_eq_refs.json` و `data/seeds_raw.json` + رکورد تأییدشده `Liu et al. (2019)` (`10.1016/j.enbuild.2019.05.038`) — ۱۰۰٪ DOIهای راستی‌آزمایی‌شده، بدون استناد حافظه‌ای.
2. **نگارش بخش‌به‌بخش مقاله انگلیسی مرجع (Q1) مطابق ساختار پیشنهادی `review.md`:**
   - Abstract, Highlights, Nomenclature
   - 1. Introduction & Literature Review (با جدول مقایسه معادله‌به‌معادله با Wang et al. 2019)
   - 2. Physical & Mathematical Model (`CV-Core` vs `CV-System`, `Eq. 1–30`)
   - 3. Analytical KKT Derivation & Conditional Level-2 $\mathrm{Be}_{th}^*=0.50$ Theorem (6 regimes)
   - 4. Numerical Method, Verification (`GCI`, `p_obs=2.000`, `cc`/`buck`) & OA Experimental Validation (`BM5_OA` + transparent `PENDING_PDF_TABLE` note for `BM1–BM4`)
   - 5. Results & Discussion (Axial profiles, 4-climate + fixed-$Q$ Wang-2019 ablation, KKT vs BVP, 6-regime map, $\varepsilon$-constraint Pareto front + physical $\varepsilon_{dp}=1.0017$ note)
   - 6. Tier-2 4E Assessment (`COP_e,core` vs `COP_e,sys`, tariff matrix vs VC chiller) & Converged Global Sobol Sensitivity (`N_base=512`, 95% CIs)
   - 7. Limitations & Conclusions
3. **تولید نسخه فارسی پایان‌نامه از روی همان منبع انگلیسی** برای تضمین تطابق ۱۰۰٪ عددی و علمی.
4. **ممیزی نهایی پیش از ارسال (Phase 5):** تطابق همه اعداد متن با `data/phase3_*.json`، تطابق نمادها با `GLOSSARY.md`، راستی‌آزمایی کل DOIها و چک‌لیست داوران Q1.

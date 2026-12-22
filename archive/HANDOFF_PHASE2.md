# Session Handoff: `iec-egm-paper` — فاز ۲ ۱۰۰٪ تکمیل و تأییدشده، آماده ورود به فاز ۳ (حلگر ۱بعدی BVP، اعتبارسنجی ۴ بنچمارک، پارتو و 4E)

> **Instructions for the next session:** Treat this document together with `AGENTS.md`, `PHASE2_MATHEMATICAL_MODEL.md`, and `PHASE2_KKT_DERIVATION.md` as the authoritative state of the project. Do not re-ask settled Phase 1 or Phase 2 design questions, and do not re-litigate rejected alternatives in Section 3. Confirm briefly in Persian that you have loaded the context, check if the user wants to supply any PDF-only constants listed in Section 5 (or use clearly documented baseline defaults with sensitivity bands), and proceed directly to **Section 6 (Immediate Next Steps — Phase 3)**.

---

## 1. Objective & Constraints

- **هدف کلان پروژه:** تدوین یک **مقاله پژوهشی بنیادی دوزبانه (فارسی + انگلیسی)** در تراز مجلات **Q1 بین‌المللی** (*Energy*, *Applied Thermal Engineering*, *IJHMT*) هم‌تراز با **پایان‌نامه دانشگاهی** (اثبات تحلیلی KKT، کد پایتون بازتولیدپذیر، اعتبارسنجی با ۴ بنچمارک ادبیات موضوع، جبهه پارتو غیرخطی و ارزیابی چندهدفه 4E).
- **عنوان رسمی قفل‌شده (Phase 1 Locked Title):**
  - **EN:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
  - **FA:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **چهار خط قرمز غیرقابل‌مذاکره استاد (فعال در `AGENTS.md`):**
  1. **تمایز ماهوی با مقاله مادر (`Wang et al., 2019, Energy, 10.1016/j.energy.2019.01.099`):** ترم اصطکاکی $\dot{S}_{gen,\Delta P}$ با $(T(x), P(x))$ موضعی، اثبات تحلیلی KKT، ماتریس بی‌بعد $(\mathrm{Be}_{th}, \phi_m, N_s)$ و چارچوب دولایه 4E.
  2. **ردیابی ۱۰۰٪ معادلات و پارامترهای 4E با DOI معتبر:** هرگز ضریب یا رابطه‌ای بدون DOI تأییدشده وارد نشود؛ مراجع تاریخی بدون DOI صریحاً `[No DOI]` علامت‌گذاری شوند.
  3. **بسته‌بودن کامل ریاضی و فیزیکی:** حفظ $\mathrm{DOF} = 0$، شرایط مرزی دوسویه ($x=0, x=L$ با انشعاب $r$)، و چک عددی بستار انرژی/گیبس–دوهم/گوی–استودولا در حلگر پایتون.
  4. **معماری دولایه 4E و تحلیل حساسیت پایتون:** هسته KKT/پارتو کاملاً ترموهیدرولیک ($\dot{W}_{hyd}$ تنها، بدون وزن قیمتی سلیقه‌ای) + ارزیابی پسا-بهینه‌سازی 4E و تحلیل حساسیت تک‌متغیره و چندمتغیره روی $(T_{in}, \mathrm{RH}_{in}, H, L, r, u_{in})$.
- **قواعد عملیاتی و یادگیری پایدار (فعال در `AGENTS.md` و `~/.gemini/config/rules/subagent-reuse-cap.md`):**
  - زبان مکالمه با کاربر: **فارسی**؛ اسناد علمی: **دوزبانه (FA + EN)**.
  - `SESSION_LOG.md`: همیشه فشرده و تصمیم‌محور (بدون جداول تکراری `data/*`).
  - آرشیو اسناد مقطعی: اسناد برنامه‌ریزی/هندآف منقضی‌شده (`HANDOFF.md`, `PHASE*_PLAN.md`) پس از اتمام فاز به `archive/` منتقل می‌شوند.
  - **هشدار مهم درباره ساب‌ایجنت‌ها (به‌ویژه `flash_lite` / Helium):** هرگز به گزارش متنی ساب‌ایجنت بدون بررسی مستقیم فایل‌ها روی دیسک و اجرای واقعی اسکریپت‌ها اعتماد نشود (در فاز ۲ پیش‌نویس ساب‌ایجنت سبک حاوی پسماندهای هاردکدشده و لینک اشتباه بود که شناسایی و با پیاده‌سازی واقعی جایگزین شد). همچنین طبق قانون سراسری، هرگز ساب‌ایجنت قبلی با `send_message` دوباره بیدار نشود؛ همیشه ساب‌ایجنت تازه با `invoke_subagent` اجرا شود.

---

## 2. Current State & Progress

- **مخزن گیت‌هاب:** `https://github.com/Zahed316/iec-egm-paper` (`/home/antigravity/Zahed316/iec-egm-paper`)، شاخه `main`، آخرین کامیت پیش از این هندآف: `f80b255` (وضعیت `git status` کاملاً پاک).
- **پلاگین‌ها و کلیدهای محیطی فعال:** `github` (`Zahed316`)، `gdrive`، و `$OPENALEX_API_KEY`.
- **پیشرفت فازها:**
  - **فاز ۰ و ۱ (اکتشاف ادبیات، شکاف‌سنجی و قفل موضوع):** **۱۰۰٪ تکمیل و قفل‌شده** (`20/20` بذر، `402` مقاله یکتا / `306` IEC، `Virgin Gap = 0`, `Max Jaccard = 0.333`).
  - **فاز ۲ (معادلات حاکم با DOI، ممیزی خطی‌سازی، استخراج تحلیلی KKT و دروازه‌های عددی — نسخه ممیزی‌شده `v2.1`):** **۱۰۰٪ تکمیل، ممیزی علمی و پوش‌شده.**
    - **`scripts/04_fetch_eq_refs.py`** → **`27/27 resolved`** و **`27/27 author-verified`** (۳ DOI اشتباه قبلی کشف و اصلاح شدند؛ کاراکترهای `()<>` در URLهای مارک‌داون درصدکدگذاری شدند).
    - **`scripts/05_psychrometric_linearization_audit.py`** → بازه تطبیقی ایمن `[T_dp,in, 0.5(T_in+T_wb,in)]` روی ۴ اقلیم مرجع دارای $R^2 \in [0.9681, 0.9980]$ (در برابر $R^2 = 0.9257$ و خطای `151.17%` برای پنجره عریض `[5, 45]°C`، و ناایمن‌بودن `[T_dp, T_wb+10]` در اقلیم‌های `Humid` و `Cool-Dry`).
    - **`PHASE2_MATHEMATICAL_MODEL.md`** → `Eq. (1)–(30)` با DOIهای تأییدشده، شماتیک ۴ حجم کنترل (با مرز صریح فن بیرون CV-4)، اتحاد گیبس–دوهم، $f_{app}\mathrm{Re}$ (`Churchill–Usagi`)، آنتروپی سه‌گانه دقیق، گوی–استودولا، لایه 4E با `CEPCI`، جدول بستار ($\mathrm{DOF}=0$) و ۴ بنچمارک با $N_{sides}$.
    - **`PHASE2_KKT_DERIVATION.md` (`v2.1`)** → `Eq. (K1)–(K22)` ممیزی‌شده: اصلاح ضریب Fanning (`12 μ L u_in / H^2`) و تفکیک $(1+r)$ (افت فشار شاخه) از $(1+r^2)$ (توان هیدرولیکی)، اثربخشی بازیافتی $\varepsilon_{dp}(C^*, N)$، انتگرال دقیق اونسگر–بیژن `Eq. (K17)`، بسط تیلور مرتبه سوم در $C^*=1$، شرایط LICQ/SOSC و ۶ رژیم فعال کامل، و اثبات قانون مجانبی $H^* = (\mathcal{B}/\mathcal{A})^{1/4}$ و $\mathrm{Be}_{th}^* = 1/2 = 0.50$.
    - **`scripts/06_phase2_closure_and_kkt_spotcheck.py`** → **مرحله ۱ (راستی‌آزمایی ریاضی) — تمام ۴ دروازه عددی `PASS` (کوادراتور گوس–لژاندر ۱۶×۶۴ و مرجع ۵۰رقمی `Decimal`):**
      - بستار انرژی (`< 1e-12`): **`8.611e-16`** (`PASS`)
      - بستار آنتروپی گیبس–دوهم (`< 1e-12`): **`1.088e-13`** (`PASS`) | تعادل شیمیایی: `1.396e-16`
      - بستار اگزرژی گوی–استودولا (`< 1e-12`): **`6.313e-14`** (`PASS`) | اتحاد `ex_ch,l`: `1.612e-15`
      - پیوستگی $C^*=1$ روی $\varepsilon$ و $\varepsilon_{dp}$ (`< 1e-10`): **`6.947e-11`** (`PASS`؛ `eps_dp_err = 4.441e-16`)
      - گرادیان تحلیلی KKT ($\nabla S_{tot}$ و $\nabla Q_{cool}$) vs تفاضل مرکزی (`< 1e-6`): **`2.956e-09`** (`PASS`) | تطابق انتگرال `Eq. K17` با GL16×64: **`1.557e-13`** | قانون مجانبی: **`Be_th* = 0.500000`** (`H* = 1.959 mm`).
      - خطای تقریب اونسگر روی ۴ اقلیم: `Hot-Dry: 0.63%`, `Cool-Dry: 0.95%`, `Moderate-Dry: 1.90%`, `Humid: 3.43%`.
    - اسناد مقطعی پیشین (`HANDOFF.md` و `PHASE2_PLAN.md`) به `archive/` منتقل شدند.
  - **فاز ۳ (حلگر ۱بعدی غیرخطی BVP، مرحله ۲: اعتبارسنجی فیزیکی ۴ بنچمارک، مرحله ۳: اعتبارسنجی بهینه‌سازی KKT vs BVP و پارتو، ماژول 4E و تحلیل حساسیت):** **آماده شروع.**
  - **فاز ۴ (نگارش مقاله دوزبانه Q1 / پایان‌نامه + جدول مقایسه معادله‌به‌معادله اصالت):** پس از اتمام فاز ۳.

---

## 3. Decisions Made (and Rejected Alternatives)

| محور تصمیم | انتخاب قفل‌شده | گزینه‌های ردشده و دلیل رد |
| :--- | :--- | :--- |
| **بسته‌بندی KKT و مقیاس‌بندی (`v2.1`)** | سطح پیشانی کل ثابت $A_f = W H_{stack}$ و سقف حجم $V_{core} = A_f L \le V_{max}$ با $N_{ch}(H) = \frac{H_{stack}}{2(H+t_w)}$؛ $\Delta P_{branch,w}\propto (1+r)\frac{H+t_w}{H^3}$، $\dot{W}_{hyd,fric}\propto (1+r^2)\frac{H+t_w}{H^3}\to H^{-2}$، $H^*=(\mathcal{B}/\mathcal{A})^{1/4}$ و $\mathrm{Be}_{th}^*=0.50$؛ ۶ رژیم فعال KKT با LICQ/SOSC | تک‌کانال با دبی متغیر، $N_{ch}$ آزاد بدون $V_{max}$، توان نادرست $\dot{S}_{gen,\Delta P}\propto H^{-3}$ ($\mathrm{Be}_{th}^*=0.60$)، عامل جریان آشفته $(1+r^3)$ و خطای ضریب ۴ Fanning در `Eq. K4` |
| **بستار ترمودینامیکی (`< 1e-12`)** | مبنای $\dot{m}_{da}$ ثابت؛ $(c_{p,a}=1006, c_{p,v}=1860, c_{p,l}=4186, h_{fg,0}=2501000)$ ثابت در $(h, s)$؛ Tsilingiris (2008) منحصراً برای خواص انتقال $(\mu, k, D_{va}, \rho)$؛ `M_ratio = R_a/R_v` یکنواخت در تست بستار دقیق | $c_{p,ma}(T,\omega)$ متغیر داخل $(h,s)$ (شکستن گیبس–دوهم)، حذف بخار نفوذی جنسن یا آب جبرانی، $T_0$ ثابت در ترم اصطکاکی کل |
| **رفع تکینگی $C^*=1$ و $\varepsilon_{dp}$** | `math.expm1` (ایمن سرریز برای $C^*\gtrless 1$) + بسط تیلور مرتبه سوم (`Eq. K13–K15`) در ناحیه $|1-C^*| < 5\times 10^{-4}$ + رابطه بازیافتی `Eq. (K11b)` و انتگرال دقیق `Eq. (K17)` | بسط مرتبه دوم در `1e-4`، خلط $\varepsilon(C^*,N)$ با $\varepsilon_{dp}$ بدون اعمال شرط مرزی $T_w(L)=T_d(L)$ |
| **اصلاح ۳ DOI اشتباه فاز ۲** | Muzychka & Yovanovich (2009): **`10.1115/1.4000377`**؛ Qureshi & Zubair (2003): **`10.1002/er.933`** + Wepfer et al. (1979) `[No DOI]`؛ Farmahini Farahani et al. (2012): **`10.1016/j.energy.2012.01.075`** + Çalışkan et al. (2011): **`10.1016/j.ijrefrig.2011.02.001`** | `10.1115/1.1643091` (Holloway 2004)، `10.1115/1.3446858` (Drummond 1979)، انتساب نادرست `j.energy.2012.01.075` به Çalışkan |
| **اسناد مقطعی** | انتقال `HANDOFF.md` و `PHASE*_PLAN.md` به `archive/` پس از اتمام هر فاز | باقی‌ماندن فایل‌های برنامه‌ریزی قدیمی در ریشه مخزن |

---

## 4. Key Facts, Artifacts & Verified References

### فایل‌های مرجع ریشه مخزن (`/home/antigravity/Zahed316/iec-egm-paper`)
- `AGENTS.md` — قوانین پروژه، ۴ خط قرمز استاد، سیاست آرشیو، بررسی نام نویسنده DOI و قواعد دقت عددی.
- `PHASE1_TOPIC_LOCK.md` — سند قفل موضوع و آزمون اصالت فاز ۱.
- `PHASE2_MATHEMATICAL_MODEL.md` — **مرجع رسمی معادلات حاکم ۱بعدی (`Eq. 1–30`)، هیدرودینامیک، آنتروپی سه‌گانه، 4E، `Closure Audit` و ۴ بنچمارک**.
- `PHASE2_KKT_DERIVATION.md` (`v2.1`) — **مرجع رسمی ممیزی‌شده استخراج تحلیلی KKT (`Eq. K1–K22`)، ۶ رژیم فعال، LICQ/SOSC، اثربخشی بازیافتی $\varepsilon_{dp}$، انتگرال دقیق `Eq. K17` و قانون مجانبی $\mathrm{Be}_{th}^* = 0.50$**.
- `GLOSSARY.md` — واژه‌نامه قفل‌شده + جدول جامع نمادهای SI بر مبنای $\dot{m}_{da}$.
- `DECISIONS.md` و `SESSION_LOG.md` — لاگ تصمیم‌ها و تاریخچه فشرده فاز ۰–۲ (`v2.1`).
- `archive/PHASE2_PLAN.md` و `archive/HANDOFF.md` — اسناد آرشیوشده فاز ۲.

### اسکریپت‌ها و داده‌های تولیدشده (`scripts/` و `data/`)
- `scripts/01_fetch_seeds.py` → `data/seeds_raw.json`, `data/seeds_table.md`
- `scripts/02_snowball_and_gap.py` → `data/snowball_works.json`, `data/gap_matrix.md`
- `scripts/03_novelty_check.py` → `data/novelty_check.json`, `data/novelty_report.md`
- `scripts/04_fetch_eq_refs.py` → `data/phase2_eq_refs.json`, `data/phase2_eq_refs.md` (**27/27 DOIs resolved & author-verified**)
- `scripts/05_psychrometric_linearization_audit.py` → `data/linearization_audit.json`, `data/linearization_audit.md`
- `scripts/06_phase2_closure_and_kkt_spotcheck.py` → `data/phase2_spotcheck_report.md` (**Stage 1 Math Verification: 4/4 gates PASS**)

---

## 5. Open Questions & Items to Confirm Before Locking Phase 3 Final Numbers

1. **مقادیر عددی وابسته به PDF/منطقه (`[PDF/Region Verification Required]`):**
   - ضرایب افت موضعی ($K_{turn}, K_c, K_e$) از Shah & Sekulić (2003), Moshari & Heidarinejad (2017), Ham & Jeong (2016) و ضرایب ورودی $(C_4, m)$ از Muzychka & Yovanovich (2004, `10.1115/1.1643752`).
   - پارامترهای اقتصادی/زیست‌محیطی لایه ۲ (`CEPCI_base`, `CEPCI_2024`, نرخ تنزیل $i$، عمر مفید $n$، ساعات کارکرد سالانه $\tau_{op}$، تعرفه برق/آب و ضریب نشر $\mathrm{EF}_{\mathrm{CO_2}}$) و **اقلیم/منطقه هدف** برای ارزیابی 4E.
   - *(اگر کاربر PDF یا منطقه خاصی را اعلام نکرد، در فاز ۳ معماری کد به‌صورت کاملاً پارامتریک با فایل پیکربندی جداگانه ساخته می‌شود و مقادیر پایه استاندارد همراه با پرچم تأیید و تحلیل حساسیت گسترده گزارش می‌شوند.)*
2. **نکته دقت عددی در حلگر فاز ۳ (`Buck 1981` vs `p_v_sat_cc`):**
   - اختلاف `0.077%` در $25^\circ\mathrm{C}$ بین فشار اشباع `Buck (1981)` و فشار اشباع کلازیوس–کلاپیرون ثابت (`p_v_sat_cc`) وجود دارد. در حلگر فاز ۳ باید مشخص باشد که (الف) برای چک بستار خالص `< 1e-12` حالت `thermo_consistent_cc=True` قابل فعال‌سازی است و (ب) در شبیه‌سازی اصلی با `Buck (1981)`، باقیمانده انرژی همچنان `< 1e-12` و باقیمانده آنتروپی در حد اختلاف دقیق ترمودینامیکی Buck (`< 1e-3`) ردیابی و گزارش می‌شود.
3. **پکیج‌های پایتون فاز ۳:** اسکریپت‌های داده/ممیزی (`01`–`06`) محدود به کتابخانه استاندارد بودند؛ در فاز ۳ برای حلگر BVP، بهینه‌سازی پارتو (NSGA-II / $\varepsilon$-constraint) و نمودارهای Q1 (`matplotlib`) می‌توان از `numpy`، `scipy` و `matplotlib` استفاده کرد (در ابتدای فاز ۳ نصب/موجودیت آن‌ها در VM چک شود).

---

## 6. Immediate Next Steps (Phase 3 Execution Roadmap — 3-Stage Verification/Validation)

1. **طراحی معماری فاز ۳ (ماژولار در `src/iec_egm/` و اسکریپت‌های اجرا در `scripts/07_*` تا `10_*`):**
   - `src/iec_egm/properties.py`: خواص ثابت $(h, s)$ مطابق `Eq. (5)–(7)` + خواص انتقال Tsilingiris (2008) مطابق `Eq. (9)` + فشار اشباع Buck (1981) و حالت `p_v_sat_cc` برای تست بستار.
   - `src/iec_egm/hydrodynamics.py`: ضریب اصطکاک $f_{app}\mathrm{Re}$ (Muzychka & Yovanovich 2009)، $\mathrm{Nu}_x$ (Muzychka & Yovanovich 2004)، و افت‌های موضعی $(K_{turn}, K_c, K_e)$.
   - `src/iec_egm/bvp_solver.py`: حلگر ۱بعدی غیرخطی BVP جریان مخالف (دوپوینت $x=0, x=L$ با نسبت انشعاب $r$، دیواره $R''_{cond}$، آب جبرانی $h_l(T_{makeup})$ و عامل تقارن $N_{sides} \in \{1, 2\}$) + محاسبه دقیق آنتروپی سه‌گانه، $(\mathrm{Be}_{th}, \phi_m, N_s)$ و بستار انرژی/آنتروپی/گوی–استودولا.
   - `src/iec_egm/kkt_analytical.py`: پیاده‌سازی سطح ۱ (KKT نیمه‌تحلیلی دقیق در ۶ رژیم فعال با بررسی LICQ/SOSC و حل چندآغازی) و سطح ۲ (قوانین مقیاس‌بندی مجانبی $H^*=(\mathcal{B}/\mathcal{A})^{1/4}$ و $\mathrm{Be}_{th}^* = 0.50$).
   - `src/iec_egm/four_e.py`: ماژول لایه ۲ ارزیابی 4E (Energy, Exergy, Environmental $\mathrm{CO_2}$, Economic UCC با `CEPCI`) و تحلیل حساسیت روی $(T_{in}, \mathrm{RH}_{in}, H, L, r, u_{in})$.
2. **مرحله ۲ — اعتبارسنجی فیزیکی با ۴ بنچمارک (`scripts/07_validate_benchmarks.py`):**
   - مقایسه کمّی (`MAE`, `RMSE`, `Max % Error`) با داده‌های Riangvilaikul & Kumar (2010, $N_{sides}=1$), Lin et al. (2016) / Pakari & Ghani (2019, $N_{sides}=2$), Xu et al. (2017) / Moshari & Heidarinejad (2017, $N_{sides}=2$), و Wang et al. (2019, $N_{sides}=2$).
3. **مرحله ۳ — اعتبارسنجی بهینه‌سازی KKT خطی در برابر BVP غیرخطی و استخراج جبهه پارتو (`scripts/08_pareto_and_kkt_comparison.py`):**
   - اندازه‌گیری خطای خطی‌سازی (به‌ویژه اقلیم `Hot-Dry`) روی $T_{sup}, \dot{Q}_{cool}, \dot{S}_{gen,total}, H^*, r^*$ و جبهه پارتو، نقشه ۶ رژیم فعال KKT، و انحراف $\mathrm{Be}_{th}^*$ غیرخطی از حد مجانبی $0.50$.
4. **ارزیابی پسا-بهینه‌سازی 4E، تحلیل حساسیت و تولید نمودارهای تراز Q1 (`scripts/09_4e_and_sensitivity.py`):**
   - تولید جداول CSV/Markdown و شکل‌های برداری (`PDF/SVG/PNG 300 DPI`) آماده درج در مقاله فاز ۴.
5. **به‌روزرسانی `SESSION_LOG.md`، آرشیو این `HANDOFF.md` در پایان فاز ۳، و کامیت/پوش روی `origin main`.**

# گزارش فشرده و تصمیم‌محور پژوهش (`iec-egm-paper`)

- **مخزن:** `Zahed316/iec-egm-paper` | **بازه:** `2026-12-18` تا `2026-12-23`
- **استاندارد ثبت (قفل‌شده در `AGENTS.md`):** فقط تصمیم‌های قفل‌شده، مکالمات کلیدی، اصلاحات مهم و آمار خلاصه (بدون جداول تکراری موجود در `data/`).

---

## فاز ۰ و ۱ — اکتشاف ادبیات، نگاشت شکاف و قفل نهایی موضوع

### گام ۱: استخراج مقالات بذر (`scripts/01_fetch_seeds.py`)
- **ساختار اولیه:** ایجاد `DECISIONS.md`، `GLOSSARY.md` و اسکریپت پایتون صرفاً با کتابخانه استاندارد و احراز هویت `OPENALEX_API_KEY`.
- **اصلاح کلیدی کوئری‌ها (۲ بار پالایش به درخواست کاربر):**
  1. حذف مقالات نامرتبط با استناد بالا از طریق پرانتزگذاری بولی روی `OR`.
  2. تغییر از `search=` عمومی به `filter=title_and_abstract.search:...` → نتیجه: **۲۰/۲۰ مقاله بذر** کاملاً متمرکز بر IEC/M-Cycle، آنتروپی/اگزرژی و افت فشار (`data/seeds_table.md`).
- **انتخاب ۵ بذر طلایی:** `W2911593512` (2019)، `W2621198325` (2017)، `W3122782176` (2021)، `W1989655181` (2014)، `W3127925643` (2021).

### گام ۲: زنجیره‌سازی استنادی و ماتریس شکاف (`scripts/02_snowball_and_gap.py`)
- **پوشش داده‌ها:** ۵ بذر طلایی → ۲۱۴ ارجاع پس‌رو + ۲۴۰ استناد پیش‌رو → **۴۰۲ مقاله یکتا** (**۳۰۶ مقاله** در دامنه IEC/M-Cycle؛ خروجی در `data/gap_matrix.md`).
- **نتیجه آزمون شکاف سه‌گانه:**
  - Entropy/EGM به تنهایی: `6` | هم‌زمان Entropy + $\Delta P$: `1` | هم‌زمان Entropy + Mass/Conc: `0`
  - هم‌زمان هر سه مؤلفه (`Entropy + ΔP + Mass/Conc`) و ترکیب با `Optimization/Pareto/KKT`: **`0` (خلأ کامل)**.
- **انتشار اولیه مخزن:** ایجاد ریپوی عمومی `Zahed316/iec-egm-paper` و پوش گام‌های ۱ و ۲ (کامیت `97af771`).

### گام ۳: مصاحبه `/grill-me`، آزمون اصالت و قفل نهایی بخش اول (`scripts/03_novelty_check.py`)
- **تصمیم‌های قفل‌شده در مصاحبه ۸مرحله‌ای با کاربر:**
  1. **توپولوژی و هندسه:** `Counter-Flow Regenerative M-Cycle Dew-Point IEC` با کانال صفحه‌ای موازی صاف (جریان آرام) و متغیرهای $(H, L, r, u_{in})$.
  2. **بهینه‌سازی دوگانه:** استخراج تحلیلی شرایط فرم بسته **KKT** روی مدل خطی‌شده + استخراج **جبهه پارتو** روی مدل ۱بعدی کامل غیرخطی.
  3. **امضای بی‌بعد قانون دوم:** عدد بیژن ترموهیدرولیکی تعمیم‌یافته ($\mathrm{Be}_{th}$)، نسبت نفوذی ($\phi_m$) و $N_s$.
  4. **تراز هدف و ۴ خط قرمز استاد:** استاندارد مجلات **Q1 بین‌المللی** + پایان‌نامه دانشگاهی؛ (۱) تمایز شفاف با مقاله مادر ۲۰۱۹ (`10.1016/j.energy.2019.01.099`)، (۲) ردیابی ۱۰۰٪ معادلات با DOI، (۳) بسته‌بودن کامل ریاضی و فیزیکی، (۴) چارچوب **4E** و تحلیل حساسیت پایتون.
  5. **معماری دولایه 4E:** بهینه‌سازی KKT/پارتو روی فیزیک ناب ترموهیدرولیک + ارزیابی پسا-بهینه‌سازی Energy، Exergy، Environmental و Economic.
- **عنوان رسمی قفل‌شده:**
  - **FA:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
  - **EN:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
- **نتیجه آزمون اصالت (`data/novelty_report.md`):** هر ۴ کوئری بولی در OpenAlex برابر **`0` رکورد جهانی (`Virgin Gap = 0`)** و بیشینه تشابه واژگانی در OpenAlex/CrossRef برابر **`Max Jaccard = 0.333`** (زیر آستانه `0.50`).
- **خروجی‌های ثبت‌شده و پوش‌شده:** `PHASE1_TOPIC_LOCK.md`، به‌روزرسانی `DECISIONS.md`، `GLOSSARY.md`، `README.md` (کامیت `d2d5680`).

### حاکمیت مخزن و یادگیری پایدار (`/learn` — `2026-12-21`)
- ایجاد `AGENTS.md` در ریشه مخزن جهت بارگذاری خودکار قواعد پروژه، ۴ خط قرمز استاد، استاندارد کوئری OpenAlex و سیاست ثبت فشرده `SESSION_LOG.md`.
- فشرده‌سازی `SESSION_LOG.md` از `17.8 KB` به قالب تصمیم‌محور (~`4.5 KB`) با حذف مکالمات غیرضروری و جداول تکراری موجود در `data/`.

---

## فاز ۲ — برنامه‌ریزی و ممیزی عمیق ریاضی پیش از اجرا (`2026-12-21`)
- **۳ دور نقد فنی و ممیزی عمیق (`v1 → v4`، قفل‌شده در `PHASE2_PLAN.md`):**
  1. **رفع تکینگی‌ها و اصلاح مقیاس‌بندی KKT:** حذف مبنای تک‌کانال و $B_{eff}$ ثابت مصنوعی؛ قفل‌کردن سطح پیشانی ثابت $A_f = W H_{stack}$ و سقف حجم $V_{core} = A_f L \le V_{max}$ با $N_{ch}(H)$ تطبیقی؛ اصلاح خطای $\mathrm{NTU} \propto H^{-3}$ به $\mathrm{NTU} \propto L/[u_f H(H+t_w)]$ و $\Delta P_f \propto \mu u_f L(H+t_w)/H^3$؛ تفکیک ۳ رژیم KKT شامل قید $\mathrm{Re}_{D_h} \le 2300$.
  2. **ساختار تحلیلی بدون معادله درجه سوم و رفع تکینگی $C^*=1$:** کاهش بلوک-مثلثی با $\mathrm{Le}_f=1$ و حفظ $R''_{cond}$ داخل $U_d$؛ حد هوپیتال + تیلور در $|1-C^*|<10^{-4}$؛ تقریب درجه دوم اونسگر برای انتگرال بسته $\dot{S}_{gen,\Delta T}^*$ و $\dot{S}_{gen,\Delta \omega}^*$؛ خروجی دو سطحی (KKT نیمه‌تحلیلی دقیق + مقیاس‌بندی مجانبی).
  3. **بستار دقیق گیبس–دوهم و گوی–استودولا:** مبنای هوای خشک ثابت $\dot{m}_{da}$؛ ثابت‌بودن $(c_{p,a}, c_{p,v}, c_{p,l}, h_{fg,0})$ در $(h,s)$ و محدودکردن Tsilingiris (2008) به خواص انتقال؛ افزودن آنتروپی بخار نفوذی (جنسن)، آب جبرانی ($h_l$ و $-R_v T_0 \ln\mathrm{RH}_0$)، $(T(x), P(x))$ موضعی در اصطکاک، معیار هدایت محوری $M < 0.01$ (Maranzana 2004)، و تفکیک $f_{app}\mathrm{Re}$ از حد $(1+r^3)$.
  4. **خطی‌سازی بدون برون‌یابی و تست نقطه‌ای فاز ۲:** بازه $[5^\circ\mathrm{C}, 45^\circ\mathrm{C}]$ + بازه تطبیقی ایمن $[T_{dp,in}, 0.5(T_{in}+T_{wb,in})]$؛ افزودن اسکریپت تست نقطه‌ای `06_phase2_closure_and_kkt_spotcheck.py` (آستانه بستار `< 1e-12` و گرادیان KKT `< 1e-6`).
- **اصلاح استنادی و راستی‌آزمایی DOI (OpenAlex + CrossRef):**
  - اصلاح نام نویسندگان `10.1016/j.enbuild.2017.05.080` از `Cui / Zhan et al. (2017)` به **Moshari & Heidarinejad (2017)** در `PHASE1_TOPIC_LOCK.md` و `HANDOFF.md`.
  - حذف ارجاع ناقص `/ Sohani et al.` و تأیید DOIهای `K_turn` (`10.1002/9780470172605`, `10.1016/j.energy.2016.02.019`)، `CEPCI` (`10.1016/j.energy.2017.08.053`)، `4E` (`10.1016/j.jobe.2021.103466`, `10.1016/j.enbuild.2012.03.024`, `10.1016/j.ijft.2025.101292`) و ۴ بنچمارک با وضعیت صریح $N_{sides}$.
- **خروجی‌های برنامه فاز ۲:** `PHASE2_PLAN.md`، به‌روزرسانی `DECISIONS.md`، `PHASE1_TOPIC_LOCK.md`، `SESSION_LOG.md` و `HANDOFF.md`.

### اجرای کامل فاز ۲ و عبور از تمام دروازه‌های عددی (`2026-12-21`)
- **کشف و اصلاح ۳ خطای DOI در ممیزی `scripts/04_fetch_eq_refs.py` (همراه با بررسی اجباری نام نویسنده):**
  - `10.1115/1.1643091` (Holloway 2004) → جایگزین با **`10.1115/1.4000377`** (Muzychka & Yovanovich 2009, *J. Fluids Eng.*).
  - `10.1115/1.3446858` (تاریخچه بخش نفت ASME) → جایگزین با **`10.1002/er.933`** (Qureshi & Zubair 2003)؛ ثبت Wepfer et al. (1979, *ASHRAE Trans.*) به‌عنوان مرجع تاریخی `[No DOI]`.
  - `10.1016/j.energy.2012.01.075` → اصلاح نام نویسنده به **Farmahini Farahani et al. (2012)** و افزودن **`10.1016/j.ijrefrig.2011.02.001`** (Çalışkan et al. 2011).
  - خروجی نهایی `data/phase2_eq_refs.{json,md}`: **`27/27 resolved` و `27/27 author-verified`** (مقادیر عددی $K_{turn}$ و `CEPCI` در چکیده مقالات نبودند و برای تأیید PDF در فاز ۳ پرچم‌گذاری شدند).
- **ممیزی خطی‌سازی سایکرومتریک (`scripts/05_psychrometric_linearization_audit.py` → `data/linearization_audit.{json,md}`):**
  - پنجره `[5, 45]°C` دارای `R² = 0.9257` و خطای بیشینه `12.34 g/kg` (`151.17%`)؛ بازه تطبیقی ایمن `[T_dp,in, 0.5(T_in+T_wb,in)]` روی ۴ اقلیم بنچمارک: `R² = 0.9681–0.9980` (`Hot-Dry` تا `Humid`)، در حالی که `[T_dp, T_wb+10]` در اقلیم‌های `Humid` و `Cool-Dry` از `T_in` فراتر می‌رود.
  - اصلاح عنوان مرجع Riangvilaikul & Kumar (2010) به *"An experimental study of a novel dew point evaporative cooler"*.
- **تدوین نهایی و ممیزی مستقیم اسناد فاز ۲ (اصلاح ایرادهای پیش‌نویس اولیه ساب‌ایجنت):**
  - `PHASE2_MATHEMATICAL_MODEL.md`: معادلات `Eq. (1)–(30)` با DOIهای تأییدشده (حذف DOI اشتباه Wepfer)، شماتیک ۴ CV، اتحاد گیبس–دوهم، مدل `Churchill–Usagi` برای $f_{app}\mathrm{Re}$، آنتروپی سه‌گانه با $(T(x), P(x))$ موضعی و جمله جنسن، گوی–استودولا، چارچوب دولایه 4E و جدول بستار (`DOF = 0`).
  - `PHASE2_KKT_DERIVATION.md`: معادلات `Eq. (K1)–(K22)`، قضیه ۱ با ۳ رژیم KKT، کاهش بلوک-مثلثی $\mathrm{Le}_f=1$، بسط تیلور مرتبه سوم دقیق در $C^*=1$، تصحیح $\phi_m$ و اثبات عدد بیژن مجانبی دقیق $\mathrm{Be}_{th}^* = 3/5 = 0.60$.
- **تست نقطه‌ای واقعی فاز ۲ (`scripts/06_phase2_closure_and_kkt_spotcheck.py` → `data/phase2_spotcheck_report.md`):**
  - نسخه اولیه ساب‌ایجنت (حاوی اعداد هاردکدشده) حذف و با پیاده‌سازی واقعی (کوادراتور گوس–لژاندر ۱۶×۶۴، مرجع ۵۰رقمی `Decimal` و `math.expm1` در مرز سوئیچ `5e-4`) جایگزین شد.
  - **تمام ۴ دروازه عددی `PASS` (exit 0):** انرژی `8.611e-16` | آنتروپی گیبس–دوهم `1.088e-13` | تعادل شیمیایی `1.396e-16` | گوی–استودولا `6.313e-14` | پیوستگی $C^*=1$ برابر `6.947e-11` (`3.82e-13` در برابر `Decimal`) | گرادیان KKT برابر `7.064e-10` | خطای تقریب اونسگر روی ۴ اقلیم: `0.63%–3.43%`.
- **همگام‌سازی و آماده ورود به فاز ۳:** افزودن جدول کامل نمادهای SI بر مبنای $\dot{m}_{da}$ به `GLOSSARY.md` و ثبت کامیت/پوش پایان فاز ۲ روی `main`.
- **آرشیو اسناد مقطعی و ایمن‌سازی لینک‌های DOI (`2026-12-21`):** انتقال `HANDOFF.md` و `PHASE2_PLAN.md` به `archive/`، به‌روزرسانی لینک بالادستی در `PHASE2_KKT_DERIVATION.md`، و درصدکدگذاری کاراکترهای `()<>` در URLهای `Buck (1981)` و `Chengqin et al. (2002)` در اسناد و اسکریپت‌های `04` و `05`.

### اصلاحیه و ممیزی علمی فاز ۲ (`v2.1` — `2026-12-21`)
- **محرک:** داوری مستقل علمی روی مخزن که دو خطای بحرانی در `PHASE2_KKT_DERIVATION.md` را آشکار کرد (و در ممیزی داخلی یک خطای ضریب ۴ Fanning/Darcy نیز در `Eq. K4` کشف شد).
- **اصلاحات کلیدی انجام‌شده در `PHASE2_KKT_DERIVATION.md` (`v2.1`) و `PHASE2_MATHEMATICAL_MODEL.md`:**
  1. `Eq. (K4a–K4b)`: اصلاح ضریب Fanning ($\Delta P_d = 12\mu L u_{in}/H^2$) و تفکیک افت فشار شاخه $\Delta P_{branch,w} \propto (1+r)$ از توان هیدرولیکی اصطکاکی $\dot{W}_{hyd,fric} \propto (1+r^2)$ (حذف عامل اشتباه $1+r^3$).
  2. `Eq. (K20–K21)`: اصلاح مقیاس‌بندی مجانبی در $t_w \ll H$ به $\dot{S}_{gen,\Delta P}^* \propto H^{-2}$ (نه $H^{-3}$) $\implies$ اثبات دقیق $H^* = (\mathcal{B}/\mathcal{A})^{1/4}$ (بُعد دقیق $\mathrm{m}$، `1.959 mm` در اقلیم مرجع) و $\mathrm{Be}_{th}^* = 1/2 = 0.50$ (به‌جای $0.60$).
  3. `Eq. (K11b, K17)`: استخراج صریح اثربخشی بازیافتی $\varepsilon_{dp}(C^*,N)$ با شرط مرزی $T_w(L)=T_d(L)$ (با فرمول ایمن سرریز برای $C^*>1$) و بازاستخراج دقیق انتگرال اونسگر–بیژن $\Phi_{tr}(C^*, N)$ از حل ODE بلوک ۲×۲.
  4. `Section 5 & 8`: افزودن LICQ، SOSC، فعال‌بودن اجباری $g_Q$، کران‌های جعبه‌ای، طبقه‌بندی کامل ۶ رژیم فعال KKT، شفاف‌سازی مرز CV فن و تفکیک سه‌مرحله‌ای اعتبارسنجی.
- **راستی‌آزمایی مجدد واقعی (`scripts/06_phase2_closure_and_kkt_spotcheck.py` → `data/phase2_spotcheck_report.md`):** تمامی دروازه‌ها `PASS` (`exit 0`): انرژی `8.611e-16` | گیبس–دوهم `1.088e-13` | گوی–استودولا `6.313e-14` | پیوستگی $C^*=1$ روی $\varepsilon$ و $\varepsilon_{dp}$ برابر `6.947e-11` (`eps_dp_err=4.441e-16`) | گرادیان تحلیلی ۱۶مؤلفه‌ای ($\nabla S_{tot}, \nabla Q_{cool}$) vs تفاضل مرکزی `2.956e-09` | تطابق انتگرال `Eq. K17` با گوس–لژاندر ۱۶×۶۴ برابر `1.557e-13` | قانون مجانبی `Be_th* = 0.500000` (`H* = 1.959 mm`).

### تکمیل فاز ۳ — حلگر غیرخطی BVP، اعتبارسنجی سه‌مرحله‌ای، جبهه پارتو و 4E (`2026-12-22`)
- **پکیج علمی (`src/iec_egm/`):** پیاده‌سازی ماژول‌های `properties.py` (خواص ثابت $(h,s)$ + Tsilingiris 2008 + رفع تکینگی `0/0` در $\mathrm{Le}_f$ با `log1p`/تیلور)، `hydrodynamics.py` (`baseline_fd` بدون عدد حدسی + حالت PDF-gated)، `bvp_solver.py` (FVM کرانک–نیکولسونِ بدون قید پایدار + گام نهایی محافظه‌کارانه، جفت‌شدن $\Delta P_{turn}$، و نگاشت صریح تک‌جفت به استک $N_{ch}(H)$)، `kkt_analytical.py` (حلگر مستقیم ۶ رژیم KKT با LICQ/SOSC و تأیید متقابل SLSQP)، و `four_e.py` (لایه ۲ با حالت مرجع هوای محیط ورودی مطابق Çalışkan 2011 / Farmahini Farahani 2012).
- **نتایج اعتبارسنجی سه‌مرحله‌ای:**
  - **مرحله ۱ (`pytest -v tests/test_phase3_verification.py`):** **`6/6 PASSED`** (بستار جفت‌شده `cc < 1e-12` و `buck` تعدیل‌شده `< 1e-11`، استقلال از شبکه مرتبه دوم `N=50..400`، تکینگی $\mathrm{Le}_f$، ناوردایی نگاشت استک `< 1e-14`، `LICQ/SOSC` و `Be_th* = 0.50`).
  - **مرحله ۲ (`scripts/07_validate_benchmarks.py` → `data/phase3_benchmark_validation.md`):** دروازه سخت `PENDING_PDF_TABLE` برای ۴ بنچمارک بدون هیچ داده حدسی؛ اثبات کمی خط قرمز ۱ (مدل بدون اصطکاک Wang 2019 → کران $H=1.50\,\mathrm{mm}$ و $\Delta P=256\,\mathrm{Pa}$؛ مدل ۳مؤلفه‌ای پژوهش حاضر → کمینه داخلی $H^*=2.50\,\mathrm{mm}$ با $\mathrm{Be}_{th}=0.744$).
  - **مرحله ۳ (`scripts/08_pareto_and_kkt_comparison.py` → `data/phase3_kkt_vs_bvp.md`, `data/phase3_pareto_front.csv`):** مقایسه KKT vs BVP روی ۴ اقلیم ($\mathrm{Be}_{th,KKT}^* \in [0.479, 0.509]$ حول `0.50` در برابر $\mathrm{Be}_{th,BVP}^* \in [0.514, 0.820]$؛ خطای خطی‌سازی $T_{sup}$ برابر `0.04–1.30 K`)، نقشه ۶ رژیم KKT، و جبهه پارتوی دوهدفه قفل‌شده ($\max\varepsilon_{dp}$ vs $\min N_s$ تحت $\dot{Q}_{cool}\ge 1500\,\mathrm{W}$ با `9` نقطه نامغلوب؛ زانویی: $\varepsilon_{dp}=0.657, N_s=0.0009, \mathrm{Be}_{th}=0.887$).
  - **لایه ۲ 4E و حساسیت سوبول (`scripts/09_4e_and_sensitivity.py` → `data/phase3_4e_sensitivity_report.md`):** در نقطه زانویی `COP_e = 153.1`، `WUR = 1.88 kg/kWh`، `eta_ex = 20.63%`، `CO2 = 987.0 kg/yr` و `UCC = 0.0833 USD/kWh` (`2024 USD`)؛ حساسیت سراسری سوبول (`128` اجرای BVP) نشان داد `RH_in` بر $N_s$ (`S_Ti=1.075`)، $H$ بر $\mathrm{Be}_{th}$ (`S_Ti=0.933`)، و $(H, \mathrm{RH}_{in}, \mathrm{CEPCI})$ بر $\mathrm{UCC}$ حاکم‌اند.
- **شکل‌های برداری تراز Q1 (`figures/fig1` تا `fig6`, `PDF + PNG 300 DPI`)** تولید و `HANDOFF.md` فاز ۲ به `archive/HANDOFF_PHASE2.md` منتقل شد.

### ممیزی مستقل علمی و عددی فاز ۳.۵–۳.۸ (`2026-12-22` — رفع ۱۴ ایراد `review.md` در ۳ موج Helium)
- **محرک و معماری:** ممیزی مستقل پیش از فاز ۴ (`review.md`) ۱۴ ایراد بحرانی/اصلی را شناسایی کرد؛ رفع آن‌ها در ۳ موج پیاپی با ساب‌ایجنت‌های تازه Helium و بازبینی مستقیم دیسک/تست‌ها توسط جلسه ارکستراتور اجرا شد.
- **موج ۱ — حلگر FVM، بستار دوحجم‌کنترلی، حفاظ‌ها و `GCI` (`bvp_solver.py`, `four_e.py`, `PHASE2_MATHEMATICAL_MODEL.md`):**
  - رفع باگ عدم همگرایی در $r=0.15$ (قبلاً `energy_rel_res=0.086` در `Hot-Dry`) با حلگر جفت‌شده سلول مرطوب + شتاب اندرسون ایمن (`n_iter=14–15`، `energy_rel_res <= 4.8e-16`، ۵ پسماند محلی پس از پروجکشن `< 1e-10`).
  - تفکیک دقیق `CV-Core` (حذف $+\dot{W}_{hyd}$ تکراری در `Eq. 27`) از `CV-System`، استفاده از `res.T_makeup` واقعی در `four_e.py` (`cv_core/cv_sys_exergy_rel_res < 1e-12` در `cc` و `< 1e-11` در `buck` تعدیل‌شده)، گزارش هم‌زمان پسماند خام و تعدیل‌شده Buck، تله‌متری حفاظ‌های عددی (`guard_counts`/`guards_active`)، و `run_grid_convergence_study` ($N=50..400$: $p_{obs,fine}=2.000$، $\mathrm{GCI}_{fine} \le 9.55\times 10^{-6}\%$).
- **موج ۲ — ۶ رژیم KKT مستقل، پارتوی واقعی $\varepsilon$-Constraint و بنچمارک OA (`kkt_analytical.py`, `PHASE2_KKT_DERIVATION.md`, `benchmarks_verified.json`, `07`, `08`):**
  - شمارش کامل مجموعه‌های فعال KKT + پرچم صریح `is_slsqp_fallback` + تست مستقل هر ۶ رژیم I–VI (`0/81` fallback در نقشه `9x9`) + تصریح ۵ فرض قضیه شرطی سطح ۲ $\mathrm{Be}_{th}^*=0.50$.
  - جایگزینی پارتوی نمونه‌برداری با بهینه‌سازی مقید $\varepsilon$-Constraint تحت قیود سخت دقیق (`17` نقطه در `n_cells=120, tol=1e-13`، مغلوب‌کردن `100%` جبهه سوبول با `+37.68%` افزایش ابرحجم؛ هم‌مکانی `Utopia-Distance Compromise` و `Max-Curvature Knee` در `idx=13`: $\varepsilon_{dp}=0.980, N_s=0.00046, \mathrm{Be}_{th}=0.676$).
  - حفظ صادقانه `PENDING_PDF_TABLE` برای `BM1–BM4` + افزودن بنچمارک دسترس‌باز `BM5_OA` (`Liu et al., 2019`, `10.1016/j.enbuild.2019.05.038`: ۱۷ ردیف Table 2 با بایاس فیلم ریزشی گرم `MAE=3.22°C` + نقطه فیلم نازک Table 3 Test 8 با خطای `1.23°C` و `1.30%` روی $\dot{Q}_{cool}$) + مقایسه Ceteris-Paribus `Wang 2019` روی ۴ اقلیم و تحت $\dot{Q}_{cool}=1500\,\mathrm{W}$.
- **موج ۳ — همگرایی آماری سوبول و سناریوهای واقع‌گرایانه 4E (`four_e.py`, `phase3_params.json`, `09`):**
  - نردبان سوبول `N_base = 16, 64, 256, 512` (`4,096` اجرای BVP، `0` ناموفق/حفاظ‌دار، مقادیر خام بدون برش + CI 95% بوت‌استرپ `B=1000` + پایداری رتبه‌بندی ۳ بذر مستقل $\rho_s=1.0000$): $S_{Ti}(N_s)$ با حاکمیت `RH_in=0.700 [0.609, 0.806]`، $S_{Ti}(\mathrm{Be}_{th})$ با حاکمیت `H=0.645 [0.545, 0.762]`، $S_{Ti}(\mathrm{UCC})$ با حاکمیت `u_f=0.363 [0.289, 0.453]`.
  - تفکیک `COP_e,core = 161.3` از واحد پکیج‌شده واقع‌گرایانه (`80 Pa, 15 W` → `COP_e,sys = 38.2, eta_ex = 29.66%`) و کانالی (`150 Pa, 25 W` → `COP_e,sys = 24.0`) + ماتریس تعرفه آب/برق (`1.5–10 USD/m³`, `0.08–0.25 USD/kWh`) و مقایسه مستقیم با چیلر مرجع (`COP_vc=3.0`, `UCC_vc,tot=0.0657` در برابر `UCC_pkg=0.4333 USD/kWh`).
- **تأیید نهایی ارکستراتور:** `scripts/05` PASS، `scripts/06` 4/4 PASS، `pytest -v tests/test_phase3_verification.py` **`11/11 PASSED`** (`35.61s`).




## 2026-12-22 — Phases 4–5 Completed (Bilingual Q1 *Energy* Manuscript & Submission Audit)
- **User Decision:** Confirmed Option 1 (`elsarticle` LaTeX for Elsevier *Energy* + English Markdown mirror + Persian thesis-aligned Markdown) using audited Phase 3.8 results (`BM5_OA` open-access validation + transparent `PENDING_PDF_TABLE` gates for `BM1–BM4` after verifying the 6 user-uploaded PDFs were ScienceDirect Article Previews saved only to Google Drive `iec-egm-paper-backup/benchmark_previews_NOT_FULLTEXT/`).
- **Key Artifacts Added:** `scripts/10_build_verified_bib.py`, `manuscript/references.bib` (`32` DOI-verified + `1` `[No DOI]`), `data/manuscript_refs_manifest.json`, `manuscript/highlights_en.tex`, `manuscript/main_en.tex`, `manuscript/main_en.pdf` (`399 KB`, zero BibTeX/LaTeX undefined refs), `manuscript/manuscript_en.md`, `manuscript/manuscript_fa.md`, `scripts/11_audit_manuscript_consistency.py`, `data/phase5_submission_audit_report.md` (`10/10 PASS`, `24/24` numeric anchors synced).
- **Archival & Hygiene:** Copied previous handoff to `archive/HANDOFF_PHASE3_8.md`, updated `HANDOFF.md`, and added LaTeX intermediates to `.gitignore`.
- **Persian PDF & GitHub Polish (2026-12-22):** Built `manuscript/main_fa.tex` + **`manuscript/main_fa.pdf`** (`359 KB`, XeLaTeX + `xepersian` + `Vazirmatn` font, all 9 tables, 6 vector figures, 33 LTR BibTeX refs; fixed Nomenclature page break & duplicate References heading). Extended `scripts/11_audit_manuscript_consistency.py` to check `main_fa.pdf` (**`11/11 PASS`**). Redesigned `README.md` with badges, direct PDF download links, key results table, embedded figure gallery, roadmap, and transparency notes.

- تصویب دامنهٔ بازسازی علمی و روش ارزیابی KKT در دو دور نخست. تصمیم‌ها در [DECISIONS.md](DECISIONS.md) ثبت شدند.
- بازنگری محلی پس از داوری، با ثبت [پاسخ به ایرادها](docs/response_fa.md)، جداسازی ورودی‌های نسخهٔ 3894ddc، بازآزمایی ۲۱ طرح، ارزیابی هم‌بار و ساخت دو PDF. [بازداوری مستقل](docs/independent_review_fa.md) نیاز به Major Revision را گزارش کرد. شاخص‌های حساسیت دستهٔ دارای رد عددی و ادعای برتری ابرحجم پس گرفته شدند.
- 2026-12-23 — 28 tests and 12 manuscript checks passed. [Independent cost calculation](data/service_crosscheck.csv) agreed for all 15 eligible archived designs. Full sweep, fresh Pareto search and multi-seed sensitivity remain unverified.

- 2026-12-23 — Completed all three sensitivity batches and 425 spacing checks. Screened 16 fresh records down to 14 designs. Rebuilt both PDFs with seven figures. 32 tests and 13 document checks passed. [Decision and limits](docs/final_review.md).

### 2026-12-23 — Sobol recovery
- Reproduced and resolved all 132 numerical failures on the original mesh. [Audit and limits](docs/sobol_recovery.md) retain 8192 positions and document 4943 inlet Reynolds violations. Rankings withheld.
- Updated both manuscripts, PDFs, figure and scripts 09, 11, 14, 15, 20–22. 35 tests and 14 document checks passed. Local only.

- 2026-12-23 — The approved Sobol redesign froze the original short-core box after 64 corners and 1024 interior probes passed. Cumulative guard accounting exposed transient humidity clamps in a legacy replay. The archived batches were preserved and 824 data and cache file hashes verified. A coordinate-broadcasting correction preceded production, with checksum-verified qualification records carried forward to the corrected signature.
- 2026-12-23 — Sobol production recorded 12288 evaluations and 0 invalid samples. The numerical audit, 40 tests and 16 manuscript checks passed. Diagnostics and estimates are linked from [Sobol report](data/qualified_sobol_v1/report.md). Independent Energy reassessment remains Major Revision.

### 2026-12-23 — Reproducibility and release checks
- Published the scientific revision in `80dccae`; Git attributes preserve the archived replay bytes. Kept the full local archives and the published run signature unchanged.
- Separated the checkout Sobol audit from the full checkpoint audit. Added coordinate and Reynolds preflight, a resumable checkpoint smoke test, and an isolated working directory for independent runs.
- Added a repeatable bilingual finalizer, generated Sobol result blocks, PDF build hashes and a checkout workflow for tests, staged archive hashes and both audits. Updated the [handoff](HANDOFF.md) and linked technical review procedures from the project rules.
- A fresh checkout passed the checkpoint smoke test and qualified all 1,088 points with zero invalid cases. The full audit verified 824 archive hashes and 12,288 production records. All 42 tests and 18 manuscript checks passed. The audit rejected an altered Sobol value and a stale PDF.
- Regenerated the Sobol report and figure, rebuilt both PDFs and visually inspected the figure and all 21 pages. The [independent Energy reassessment](docs/energy_sobol_reassessment.md) verified the completed Sobol results and retained Major Revision. GitHub Actions passed after adding the missing Matplotlib dependency in `01d418d`.

### 2026-12-23 — Cooling-capacity review

- Aligned inlet density across the design models and independently verified a 1,519.25 W moderate-dry example against 1,500 W required. Added the Liu capacity pairs and Lin flat-plate comparison. Rebuilt both drafts. All 43 tests and 21 document checks passed. The full Sobol audit passed, and a fresh capacity run reproduced all three review data files. Frozen evidence was preserved. *Energy* remains at major revision. [Results and blockers](docs/capacity_review_revision.md). Local only.


### 2026-12-24 — Energy evidence follow-up

- Wang full text and the Lin workbook remain unavailable. Checked printed Lin temperature profiles against the author manuscript and retained the small wet-channel supersaturation finding.
- Reconstructed the 17 Liu duty residuals and tested existing saturation and Nusselt assumptions. Ran the common-duty-target KKT and nonlinear search in all four climates and independently replayed three direct candidates and a separate feasible cool-dry design.
- Updated both local manuscripts and the [readiness decision](docs/capacity_review_revision.md#follow-up-submission-evidence). Major revision remains. Frozen benchmark and Sobol evidence preserved.

### 2026-12-24 — Submission workflow safeguards

- Recorded the reference inventory and updated the Wang comparison guidance. Checked design table units and climate rows in both languages, bound verification to its input parameters and coordinates, and added climate-level search recovery. Corrected the generated wet-bulb residual statement. [Access and evidence](docs/submission_source_review.md) · [Verification and recovery](docs/capacity_review_revision.md#verification-limits-and-recovery)

- Prepared the bilingual research drafts and capacity evidence for the GitHub release. The release checks passed 47 tests and 26 manuscript checks. The full Sobol audit verified 824 original file hashes and 12,288 evaluations. The journal decision remains Major Revision.

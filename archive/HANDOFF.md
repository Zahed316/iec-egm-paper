# Session Handoff: `iec-egm-paper` — فاز ۲ قفل‌شده در نقشه `v4` (`PHASE2_PLAN.md`) و آماده اجرا

> **Instructions for the next session:** Treat this document and `PHASE2_PLAN.md` as the authoritative state of the project. Do not re-ask settled Phase 1 or Phase 2 v4 design questions, and do not re-litigate rejected pitfalls listed in Section 3. Confirm briefly that you have loaded the context, then execute **Section 6 (Immediate Next Steps)** starting immediately with `scripts/04_fetch_eq_refs.py`.

---

## 1. Objective & Constraints

- **هدف کلان پروژه:** تدوین یک **مقاله پژوهشی بنیادی دوزبانه (فارسی + انگلیسی)** در تراز مجلات **Q1 بین‌المللی** (*Energy*, *Applied Thermal Engineering*, *IJHMT*) هم‌تراز با **پایان‌نامه دانشگاهی** (اثبات تحلیلی KKT، کد پایتون بازتولیدپذیر، اعتبارسنجی با بنچمارک ادبیات موضوع).
- **عنوان رسمی قفل‌شده (Phase 1 Locked Title):**
  - **EN:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
  - **FA:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **چهار خط قرمز غیرقابل‌مذاکره استاد (فعال در `AGENTS.md`):**
  1. **تمایز ماهوی با مقاله مادر ۲۰۱۹ (`Wang et al., 2019, Energy, 10.1016/j.energy.2019.01.099`):** افزودن ترم اصطکاکی $\dot{S}_{gen,\Delta P}$، اثبات تحلیلی KKT، ماتریس بی‌بعد $(\mathrm{Be}_{th}, \phi_m)$ و ارزیابی دولایه 4E.
  2. **ردیابی ۱۰۰٪ معادلات و پارامترهای 4E با لینک DOI معتبر:** هیچ رابطه تجربی، ضریب انتقال، $K_{turn}$، ضریب $\mathrm{CEPCI}$، خاصیت ترموفیزیکی یا پارامتر 4E نباید بدون منبع و DOI معتبر وارد شود.
  3. **بسته‌بودن کامل ریاضی و فیزیکی (Mathematical & Physical Closure):** جدول `Closure Audit`، شرایط مرزی دوسویه ($x=0, x=L$ با انشعاب $r$)، اتحاد گیبس–دوهم (`< 1e-12`) و قضیه گوی–استودولا (`< 1e-12`).
  4. **معماری دولایه 4E و تحلیل حساسیت پایتون:** هسته KKT/پارتو کاملاً ترموهیدرولیک (بدون وزن قیمتی سلیقه‌ای) + ارزیابی پسا-بهینه‌سازی 4E و تحلیل حساسیت روی $(T_{in}, \mathrm{RH}_{in}, H, L, r, u_{in})$.
- **استاندارد زبان، کدنویسی و گزارش‌دهی:**
  - مکالمه با کاربر به **فارسی**؛ اسناد علمی دوزبانه (FA + EN).
  - اسکریپت‌های داده/مراجع/ممیزی (`01`–`06`) فقط با **کتابخانه استاندارد پایتون ۳** (بدون وابستگی ثالث).
  - OpenAlex: احراز هویت انحصاری با `$OPENALEX_API_KEY` (هرگز چاپ یا هاردکد نشود؛ `mailto` منسوخ ممنوع) + `filter=title_and_abstract.search:...` با پرانتزگذاری `OR` + **کدگذاری `urllib.parse.quote(doi, safe="")`** برای DOIهای دارای کاراکتر خاص (مانند Buck 1981) + **مسیر جایگزین CrossRef API fallback**.
  - `SESSION_LOG.md`: همیشه فشرده و تصمیم‌محور (طبق `AGENTS.md` §4).

---

## 2. Current State & Progress

- **مخزن گیت‌هاب:** `https://github.com/Zahed316/iec-egm-paper` (`/home/antigravity/Zahed316/iec-egm-paper`)، شاخه `main`.
- **پلاگین‌ها و کلیدهای محیطی فعال:** `github` (حساب `Zahed316`)، `gdrive`، و متغیر محیطی `$OPENALEX_API_KEY`.
- **وضعیت دقیق فازها:**
  - **فاز ۰ و ۱ (اکتشاف ادبیات، شکاف‌سنجی، آزمون اصالت و قفل موضوع):** **۱۰۰٪ تکمیل و قفل‌شده.** (۲۰/۲۰ بذر، ۴۰۲ مقاله یکتا / ۳۰۶ مقاله IEC، `Virgin Gap = 0` در ۴ کوئری تقاطعی، `Max Jaccard = 0.333`).
  - **فاز ۲ — برنامه‌ریزی و ممیزی عمیق (`v1 → v4`):** **۱۰۰٪ تکمیل و قفل‌شده در `PHASE2_PLAN.md`.**
    - نام نویسندگان `10.1016/j.enbuild.2017.05.080` به **Moshari & Heidarinejad (2017)** اصلاح و روی OpenAlex/CrossRef تأیید شد.
    - تمام DOIهای کلیدی برای $K_{turn}$، `CEPCI`، `4E` و ۴ بنچمارک پیشاپیش روی OpenAlex/CrossRef راستی‌آزمایی شدند.
  - **فاز ۲ — تولید اسکریپت‌ها و اسناد مرجع (`04`–`06`، `PHASE2_MATHEMATICAL_MODEL.md`، `PHASE2_KKT_DERIVATION.md`):** **آماده شروع فوری (هنوز تولید نشده‌اند).**
  - **فاز ۳ (حلگر ۱بعدی BVP، اعتبارسنجی، پارتو، ماژول 4E و حساسیت):** در انتظار اتمام فاز ۲.
  - **فاز ۴ (نگارش مقاله دوزبانه Q1 / پایان‌نامه):** در انتظار اتمام فاز ۳.

---

## 3. Decisions Made (and Rejected Alternatives)

### الف) تصمیم‌های قفل‌شده فاز ۱ و ۲ (`v4`)

| محور تصمیم | انتخاب قفل‌شده | گزینه‌های ردشده و دلیل رد |
| --- | --- | --- |
| **توپولوژی و هندسه** | `Counter-Flow Regenerative M-Cycle Dew-Point IEC` با کانال صفحه‌ای موازی صاف آرام؛ متغیرهای تصمیم $(H, L, r, u_{in})$ | IEC معمولی (سقف حباب مرطوب)، Cross-flow (نیازمند PDE دوبعدی)، کانال موج‌دار/مش‌دار (ضرایب تجربی مبهم) |
| **مبنای هندسی و بسته‌بندی KKT** | **سطح پیشانی کل ثابت $A_f = W H_{stack} = \text{const}$** و **سقف حجم هسته $V_{core} = A_f L \le V_{max}$** با تعداد کانال تطبیقی $N_{ch}(H) = \frac{H_{stack}}{2(H+t_w)}$ و تخلخل $\sigma(H) = \frac{H}{H+t_w}$؛ مقیاس‌بندی صحیح $\mathrm{NTU} \propto \frac{L}{u_f H(H+t_w)}$ و $\Delta P_f \propto \frac{\mu u_f L(H+t_w)}{H^3}$ | - *تک‌کانال با دبی متغیر* (قید $\dot{Q}_{req}$ از مسیر کاهش دبی مانع کوچک‌شدن $H$ می‌شود)<br>- *$N_{ch}$ آزاد بدون قید حجم/سطح پیشانی* (تکینگی $L \to 0, u_{in} \to 0, N_{ch} \to \infty$ با $\dot{S}_{gen,\Delta P} \to 0$)<br>- *$B_{eff} = N_{ch}W$ ثابت مصنوعی* (ارتفاع کل استک با $H$ تغییر می‌کند)<br>- *توان غلط $\mathrm{NTU} \propto H^{-3}$* (توان $-3$ مختص $\Delta P_f$ است) |
| **رژیم‌های بهینگی KKT** | **۳ رژیم صریح در قضیه ۱:** (۱) داخلی آزاد ($\mu_P = \mu_{\mathrm{Re}} = 0$)، (۲) محدود به سقف فن ($\mu_P > 0$)، (۳) محدود به گذار آرام ($\mu_{\mathrm{Re}} > 0$ روی $\mathrm{Re}_{D_h} = 2300$) | فرض همیشگی وجود جواب داخلی آزاد بدون بررسی قید آرام‌بودن جریان $\mathrm{Re}_{D_h} = \frac{4\rho u_f(H+t_w)}{\mu} \le 2300$ |
| **ساختار تحلیلی مدل KKT** | خطی‌سازی $\omega_{sat}(T_{film}) = \alpha_\omega + \beta_\omega T_{film}$ + تقریب $\mathrm{Le}_f = 1$ (کاهش **بلوک-مثلثی** بدون معادله درجه سوم) + حفظ $R''_{cond}$ داخل $U_d$ + حد هوپیتال و تیلور مرتبه دوم در $|1-C^*| < 10^{-4}$ + تقریب درجه دوم اونسگر برای انتگرال بسته $\dot{S}_{gen,\Delta T}^*, \dot{S}_{gen,\Delta \omega}^*$ + خروجی **۲ سطحی** (سطح ۱: KKT نیمه‌تحلیلی/ضمنی دقیق؛ سطح ۲: قوانین مقیاس‌بندی مجانبی) | - *فروکاستن کل مدل به آنتالپی $h_{sat}$* (نابودی تفکیک تحلیلی $\dot{S}_{gen,\Delta T}$ و $\dot{S}_{gen,\Delta \omega}$ و $\phi_m$)<br>- *حل مستقیم دستگاه ۳×۳ بدون $\mathrm{Le}_f=1$* (معادله مشخصه درجه سوم و معادلات سنگین غیرقابل‌فهم)<br>- *نادیده‌گرفتن تکینگی $C^*=1$* (انفجار مشتقات KKT)<br>- *ادعای فرم بسته بودن انتگرال دقیق $\ln(p_{v,sat}/p_{v,wet})$* |
| **بستار ترمودینامیکی و آنتروپی** | **مبنای دبی هوای خشک ثابت $\dot{m}_{da}$**؛ $(c_{p,a}, c_{p,v}, c_{p,l}, h_{fg,0})$ ثابت در $(h,s)$ برای اتحاد دقیق **گیبس–دوهم** (`< 1e-12`)؛ Tsilingiris (2008) منحصراً برای خواص انتقال $(\mu, k, D_{va}, \rho)$؛ آنتروپی نامنفی بخار نفوذی (نامساوی جنسن)؛ $(T(x), P(x))$ موضعی در $\dot{S}'_{gen,\Delta P}(x)$؛ آنتالپی و اگزرژی شیمیایی آب جبرانی ($h_l(T_{makeup})$, $-R_v T_0 \ln\mathrm{RH}_0$)؛ $f_{app}\mathrm{Re}$ در مدل غیرخطی در برابر $(1+r^3)$ منحصراً در حد توسعه‌یافته KKT؛ معیار هدایت محوری $M < 0.01$ | - *دبی هوای مرطوب متغیر بدون پایه $\dot{m}_{da}$* (نشتی جرم و انرژی)<br>- *$c_{p,ma}(T,\omega)$ متغیر داخل $(h,s)$* (شکستن اتحاد گیبس–دوهم و باقیمانده غیرصفر)<br>- *$T_0$ ثابت در ترم اصطکاکی چک کل حجم کنترل* (عدم برابری با $\Delta\dot{S}_{CV}$)<br>- *استفاده از $(1+r^3)$ همراه با $f_{app}\mathrm{Re}$* (تناقض درونی چون $\mathrm{Re}_{wet} = r\mathrm{Re}_d$)<br>- *حذف آب جبرانی یا $R''_{cond}$* (نشتی ۱–۲٪ انرژی و خطای گوی–استودولا) |
| **خطی‌سازی اشباع** | پنجره‌های ثابت تا $[5^\circ\mathrm{C}, 45^\circ\mathrm{C}]$ + بازه تطبیقی ایمن و بدون برون‌یابی فیلم آب $[T_{dp,in},\; 0.5(T_{in} + T_{wb,in})]$ (مقایسه با $[T_{dp,in}, T_{wb,in}+10\,\mathrm{K}]$) با تصریح وابستگی $(\alpha_\omega, \beta_\omega)$ به اقلیم | بازه محدود $[15, 30]/[15, 40]^\circ\mathrm{C}$ (کف $15^\circ\mathrm{C}$ نقطه شبنم $8\text{–}12^\circ\mathrm{C}$ را از دست می‌دهد) و سقف دلخواه $T_{wb,in}+5\,\mathrm{K}$ (برون‌یابی در $x=0$ اقلیم‌های گرم و خشک) |
| **امضای بی‌بعد و 4E** | $\mathrm{Be}_{th}$، $\phi_m$، $N_s$ + معماری دولایه 4E (تفکیک $\dot{W}_{hyd}$ در لایه ۱ و $\dot{W}_{fan,elec}$ در لایه ۲) + تراز اقتصادی همگن به `2024 USD` با شاخص `CEPCI` | ادغام هزینه/CO2 داخل KKT؛ ارجاع ناقص `/ Sohani et al.` (حذف شد)؛ استفاده بدون تراز سال مبنا از قیمت‌های سال‌های مختلف |
| **اعتبارسنجی فاز ۲** | اسکریپت سبک تست نقطه‌ای `06_phase2_closure_and_kkt_spotcheck.py` (آستانه بستار `< 1e-12` و گرادیان KKT `< 1e-6`) | تکیه صرف بر ممیزی متنی بدون چک عددی مشتقات و باقیمانده‌ها |
| **استناد `10.1016/j.enbuild.2017.05.080`** | **Moshari & Heidarinejad (2017)** (تأییدشده در OpenAlex و CrossRef) | انتساب نادرست قبلی در یادداشت فاز ۱ (اصلاح شد) |

---

## 4. Key Facts, Artifacts & Verified References

### فایل‌های کلیدی مخزن (`/home/antigravity/Zahed316/iec-egm-paper`)
- `AGENTS.md` — قوانین همیشه-فعال مخزن و ۴ خط قرمز استاد.
- `PHASE1_TOPIC_LOCK.md` — سند قفل فاز ۱ (نویسنده `Moshari & Heidarinejad (2017)` اصلاح‌شده).
- `PHASE2_PLAN.md` — **مرجع رسمی و قفل‌شده طراحی فاز ۲ (`v4`)**.
- `DECISIONS.md` — شامل بخش ۶ جدید برای تصمیم‌های قفل‌شده فاز ۲ `v4`.
- `GLOSSARY.md` — واژه‌نامه قفل‌شده (در فاز ۲ باید جدول کامل نمادهای SI بر پایه $\dot{m}_{da}$ اضافه شود).
- `SESSION_LOG.md` — گزارش فشرده فاز ۰–۱ و ممیزی ۳دوری فاز ۲.
- `scripts/01_fetch_seeds.py`، `02_snowball_and_gap.py`، `03_novelty_check.py` و خروجی‌های `data/` (`seeds_table.md`, `gap_matrix.md`, `novelty_report.md`).

### کاتالوگ مراجع DOIدار تأییدشده برای فاز ۲ (ورودی مستقیم `scripts/04_fetch_eq_refs.py`)
- **گروه ۱ (انتقال گرما/جرم ۱بعدی، لوئیس، هدایت محوری):**
  - Wang et al. (2019), *Energy*, `10.1016/j.energy.2019.01.099` *(مقاله مادر)*
  - Ren & Yang (2006), *IJHMT*, `10.1016/j.ijheatmasstransfer.2005.08.019`
  - Kloppers & Kröger (2005), *IJHMT*, `10.1016/j.ijheatmasstransfer.2004.09.004`
  - Cui et al. (2014), *Energy Convers. Manag.*, `10.1016/j.enconman.2014.08.056`
  - Lin et al. (2018), *Appl. Energy*, `10.1016/j.apenergy.2018.02.120`
  - Maranzana, Perry & Maillet (2004), *IJHMT*, `10.1016/j.ijheatmasstransfer.2004.04.016`
- **گروه ۲ (سایکرومتریک و خواص انتقال):**
  - Buck (1981), *J. Appl. Meteorol.*, `10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2` *(نیازمند `urllib.parse.quote`)*
  - Tsilingiris (2008), *Energy Convers. Manag.*, `10.1016/j.enconman.2007.09.015`
- **گروه ۳ (هیدرودینامیک، $f_{app}\mathrm{Re}$، $\mathrm{Nu}_x$ و $K_{turn}$):**
  - Moshari & Heidarinejad (2017), *Energy Build.*, `10.1016/j.enbuild.2017.05.080`
  - Muzychka & Yovanovich (2004), *J. Fluids Eng.*, `10.1115/1.1643091`
  - Muzychka & Yovanovich (2004), *J. Heat Transfer*, `10.1115/1.1643752`
  - Shah & Sekulić (2003), *Fundamentals of Heat Exchanger Design*, Wiley, `10.1002/9780470172605` *(تأییدشده در CrossRef برای $K_{turn}, K_c, K_e$)*
  - Ham & Jeong (2016), *Energy*, `10.1016/j.energy.2016.02.019` *(تأییدشده در OpenAlex & CrossRef)*
- **گروه ۴ (تولید آنتروپی سه‌گانه و اگزرژی هوای مرطوب):**
  - Bejan (1996), *J. Appl. Phys.*, `10.1063/1.362674`
  - Wepfer, Gaggioli & Obert (1979), *J. Energy Resour. Technol.*, `10.1115/1.3446858`
  - Chengqin, Nianping & Guangfa (2002), *Build. Environ.*, `10.1016/S0360-1323(01)00104-4`
  - Yang et al. (2024a), *ASME J. Eng. Sustain. Build. Cities*, `10.1115/1.4065740`
- **گروه ۵ (چارچوب 4E و تراز اقتصادی CEPCI):**
  - Kousar et al. (2022), *J. Build. Eng.*, `10.1016/j.jobe.2021.103466` *(تأییدشده در CrossRef)*
  - Çalışkan, Dinçer & Hepbaşlı (2012), *Energy Build.*, `10.1016/j.enbuild.2012.03.024`
  - Çalışkan, Dinçer & Hepbaşlı (2012), *Energy*, `10.1016/j.energy.2012.01.075`
  - Jamil & Zubair (2017), *Energy*, `10.1016/j.energy.2017.08.053` *(تراز هزینه با `CEPCI`)*
  - Zare et al. (2025), *Int. J. Thermofluids*, `10.1016/j.ijft.2025.101292`
- **گروه ۶ (۴ بنچمارک قفل‌شده با وضعیت دقیق $N_{sides}$):**
  1. Riangvilaikul & Kumar (2010), *Energy Build.*, `10.1016/j.enbuild.2009.10.034` — **$\mathbf{N_{sides}=1}$** ($P_w = W$)
  2. Lin et al. (2016), *Energy Convers. Manag.*, `10.1016/j.enconman.2015.11.059` & Pakari & Ghani (2019), *Int. J. Refrig.*, `10.1016/j.ijrefrig.2019.01.013` — **$\mathbf{N_{sides}=2}$** ($P_w = 2W$؛ تفکیک نمونه تک‌جفت در صورت وجود)
  3. Xu et al. (2017), *Appl. Energy*, `10.1016/j.apenergy.2017.06.095` & Moshari & Heidarinejad (2017), `10.1016/j.enbuild.2017.05.080` — **$\mathbf{N_{sides}=2}$** ($P_w = 2W$)
  4. Wang et al. (2019), *Energy*, `10.1016/j.energy.2019.01.099` — **$\mathbf{N_{sides}=2}$** ($P_w = 2W$)

---

## 5. Open Questions & Minor Items to Verify During Phase 2 Execution

1. **استخراج دقیق مقادیر عددی `K_turn`, `CEPCI` (سال پایه مرجع و `2024`) و ضرایب 4E از متن کامل مقالات:** DOIهای مرجع قفل شده‌اند؛ هنگام تدوین `PHASE2_MATHEMATICAL_MODEL.md` باید دقت شود مقادیر عددی نهایی (نرخ تنزیل، عمر مفید، قیمت برق/آب، ضریب نشر $\mathrm{CO_2}$ و مقدار دقیق $K_{turn}$) با سال و منطقه واحد و منبع دقیق ثبت شوند (اگر متادیتای چکیده عدد دقیق نداشت، از جستجوی دقیق وب یا اعلام نیاز به چک کردن PDF توسط کاربر استفاده شود، نه حدس).
2. **روش دوفایلی استاد:** اسناد `PHASE2_MATHEMATICAL_MODEL.md` و `PHASE2_KKT_DERIVATION.md` طوری با شماره‌گذاری `Eq. (1)–(N)` و ستون SI/DOI تولید شوند که کاربر بتواند آن‌ها را به‌سادگی برای تطبیق معادله‌به‌معادله به مدل دوم بیرونی نیز بدهد.
3. **خطای تقریب اونسگر و $\mathrm{Le}_f = 1$:** مقدار کمی این خطاها در `scripts/06_phase2_closure_and_kkt_spotcheck.py` محاسبه و در سند KKT گزارش شود.

---

## 6. Immediate Next Steps (Execute Phase 2 Directly from `PHASE2_PLAN.md`)

1. **ساخت و اجرای `scripts/04_fetch_eq_refs.py`** (کتابخانه استاندارد پایتون، `$OPENALEX_API_KEY`، `urllib.parse.quote(doi, safe="")` و CrossRef API fallback) ← تولید `data/phase2_eq_refs.json` و `data/phase2_eq_refs.md` با تأیید ۱۰۰٪ DOIهای ۶ گروه بخش ۴.
2. **ساخت و اجرای `scripts/05_psychrometric_linearization_audit.py`** (فقط `math`, `json`) ← تولید `data/linearization_audit.json` و `data/linearization_audit.md` برای پنجره‌های $[5, 25], [10, 30], [15, 35], [5, 45]^\circ\mathrm{C}$ و بازه تطبیقی ایمن $[T_{dp,in},\; 0.5(T_{in}+T_{wb,in})]$ روی ۴ اقلیم بنچمارک Riangvilaikul & Kumar (2010).
3. **تدوین `PHASE2_MATHEMATICAL_MODEL.md`** (دوزبانه، شماره‌گذاری `Eq. (1)–(N)`، شماتیک ۴ حجم کنترل، نقد کمّی فروض شامل $M < 0.01$، ODEهای پایه $\dot{m}_{da}$، $f_{app}\mathrm{Re}$ و $K_{turn}$، تولید آنتروپی سه‌گانه دقیق با اتحاد گیبس–دوهم و بخار نفوذی، لایه 4E همگن‌شده با `CEPCI` و اگزرژی شیمیایی آب جبرانی، جدول `Closure Audit` و جدول ۴ بنچمارک با $N_{sides}$).
4. **تدوین `PHASE2_KKT_DERIVATION.md`** (مبنای $(A_f, V_{max})$، قضیه ۱ با ۳ رژیم KKT و مقیاس‌بندی صحیح $\mathrm{NTU}$ و $\Delta P_f$، کاهش بلوک-مثلثی $\mathrm{Le}_f = 1$ با حفظ $R''_{cond}$ داخل $U_d$، حد هوپیتال $C^*=1$، تقریب اونسگر، و خروجی دو سطحی نیمه‌تحلیلی/مجانبی).
5. **ساخت و اجرای `scripts/06_phase2_closure_and_kkt_spotcheck.py`** ← تولید `data/phase2_spotcheck_report.md` و پاس‌کردن تمام آستانه‌ها (`< 1e-12` بستار انرژی/آنتروپی/گوی–استودولا، `< 1e-10` پیوستگی $C^*=1$، `< 1e-6` گرادیان تحلیلی KKT در برابر تفاضل محدود مرکزی).
6. **به‌روزرسانی `GLOSSARY.md` (جدول کامل نمادهای SI بر پایه $\dot{m}_{da}$)، `SESSION_LOG.md` (فشرده) و کامیت/پوش پایان فاز ۲** پیش از ورود به فاز ۳ (کدنویسی حلگر ۱بعدی BVP در پایتون).

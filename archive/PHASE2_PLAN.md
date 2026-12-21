# نقشه اجرایی قفل‌شده فاز ۲ (ویرایش v4 — ممیزی‌شده نهایی): تدوین معادلات حاکم با DOI، اثبات بستار مطلق، شاخص‌های 4E و استخراج تحلیلی KKT

- **وضعیت:** قفل‌شده نهایی پس از ۳ دور ممیزی ریاضی، ترمودینامیکی و استنادی (`v1 → v4`، تاریخ: `2026-12-21`)
- **وضعیت اجرا:** آماده اجرای مستقیم در سشن بعدی (اسکریپت‌های `04`–`06` و اسناد `PHASE2_MATHEMATICAL_MODEL.md` و `PHASE2_KKT_DERIVATION.md` هنوز تولید نشده‌اند)
- **مرجع بالادستی:** [AGENTS.md](AGENTS.md)، [PHASE1_TOPIC_LOCK.md](PHASE1_TOPIC_LOCK.md)، [DECISIONS.md](DECISIONS.md)، [GLOSSARY.md](GLOSSARY.md)

---

## جریان کار فاز ۲ (Phase 2 Execution Flow)

```mermaid
flowchart LR
    S1["گام ۱: شماتیک استک با سطح پیشانی A_f\nو مبنای هوای خشک ثابت m_da"] --> S2["گام ۲: اسکریپت ۰۴ (OpenAlex + CrossRef)\nتأیید ۱۰۰٪ DOI برای ۶ گروه + K_turn + CEPCI"]
    S2 --> S3["گام ۳: اسکریپت ۰۵ خطی‌سازی [5,45]°C\n+ کران امن بدون برون‌یابی فیلم آب"]
    S3 --> S4["گام ۴: PHASE2_MATHEMATICAL_MODEL.md\n+ PHASE2_KKT_DERIVATION.md (۳ رژیم KKT)"]
    S4 --> S5["گام ۵: اسکریپت تست نقطه‌ای ۰۶\n(چک عددی بستار 1e-12 + گرادیان KKT 1e-6)"]
    S5 --> S6["گام ۶: همگام‌سازی GLOSSARY/DECISIONS\n+ SESSION_LOG.md + کامیت فاز ۲"]
```

---

## مشخصات فنی و ریاضی ۶گانه قفل‌شده (Locked v4 Specifications)

### ۱. مبنای هندسی KKT، مقیاس‌بندی دقیق آرام و ۳ رژیم بهینگی
- **مبنای استاندارد مبدل فشرده (بدون محدودیت مصنوعی روی $N_{ch}$):** منطبق بر Shah & Sekulić (2003, `10.1002/9780470172605`) و Bejan (1996, `10.1063/1.362674`)، مبنای بهینه‌سازی روی **سطح پیشانی کل ثابت** $A_f = W H_{stack} = \text{const}$ و **سقف حجم هسته** $V_{core} = A_f L \le V_{max}$ (معادل $L \le L_{max} = V_{max}/A_f$) قفل می‌شود. تعداد جفت‌کانال‌ها به‌صورت خودکار و پیوسته با $H$ تنظیم می‌شود:
  $$N_{ch}(H) = \frac{H_{stack}}{2(H + t_w)}, \qquad \sigma(H) = \frac{H}{H + t_w}, \qquad A_{c,d}(H) = \frac{A_f}{2}\sigma(H), \qquad A_s(H, L) = \frac{A_f L}{H + t_w}$$
- **تصحیح دقیق توان‌های مقیاس‌بندی (با سرعت پیشانی $u_f \equiv \frac{\dot{m}_{da,in}}{\rho_{da} A_f} = \frac{1}{2}\sigma(H) u_{in}$):**
  - عدد واحدهای انتقال (با $h \propto H^{-1}$):
    $$\mathrm{NTU} = \frac{h A_s}{\dot{m}_{da,in} c_{p,ma}} \propto \frac{H^{-1} \cdot \left(\frac{A_f L}{H + t_w}\right)}{A_f u_f} = \frac{L}{u_f H (H + t_w)} \xrightarrow{t_w \ll H} \propto \frac{L}{u_f H^2}$$
    *(توان $-3$ مربوط به افت فشار است، نه $\mathrm{NTU}$.)*
  - افت فشار اصطکاکی آرام توسعه‌یافته (با $u_{in} = \frac{2 u_f (H + t_w)}{H}$):
    $$\Delta P_f \propto \frac{\mu u_{in} L}{H^2} \propto \frac{\mu u_f L (H + t_w)}{H^3}$$
  - عدد رینولدز هیدرولیکی ($D_h = 2H$):
    $$\mathrm{Re}_{D_h} = \frac{2\rho u_{in} H}{\mu} = \frac{4\rho u_f (H + t_w)}{\mu} \le 2300$$
  - قید بار سرمایشی $\dot{Q}_{cool} = (1-r)\rho_{da} A_f u_f c_{p,ma} \Delta T_{dp} \varepsilon_{dp} \ge \dot{Q}_{req}$ کران پایین اکیداً مثبت روی $u_f > 0$ (و لذا $u_{in} > 0$) می‌گذارد و تکینگی $(L \to 0, u_{in} \to 0)$ را کاملاً حذف می‌کند.
- **دسته‌بندی کامل ۳ رژیم بهینگی KKT (در قضیه ۱):**
  1. **رژیم داخلی آزاد ($\mu_P = 0, \mu_{\mathrm{Re}} = 0$):** جواب داخلی یکتا از موازنه مشتقات انتقال و اصطکاک.
  2. **رژیم محدود به سقف افت فشار فن ($\mu_P > 0, \mu_{\mathrm{Re}} = 0$):** فعال‌شدن مرز $\Delta P_{tot} = \Delta P_{max}$.
  3. **رژیم محدود به گذار آرام ($\mu_{\mathrm{Re}} > 0$):** فعال‌شدن مرز $\mathrm{Re}_{D_h} = 2300$.

### ۲. ساختار تحلیلی مدل خطی‌شده KKT و خروجی دو سطحی
- **کاهش بلوک-مثلثی بدون معادله مشخصه درجه سوم:** با تقریب لوئیس واحد ($\mathrm{Le}_f = 1$) و خطی‌سازی مستقیم $\omega_{sat}(T_{film}) = \alpha_\omega + \beta_\omega T_{film}$، دستگاه ۳ معادله ODE در پایه $(T_d(x), i_{wet}(x), T_{wet}(x))$ که $i_{wet} = c_{p,ma} T_{wet} + h_{fg,0}\omega_{wet}$ است به صورت **بلوک-مثلثی** درمی‌آید (یک مقدار ویژه صفر $\lambda_0 = 0$، مقدار ویژه گویای $\lambda_1 = \frac{\mathrm{NTU}^*}{L}(1-C^*)$، و معادله اسکالر مرتبه اول برای $T_{wet}$ با $\lambda_2 = \frac{\mathrm{NTU}_{wet}}{L}$).
- **حفظ مقاومت رسانشی دیواره و فیلم:** $R''_{cond} = \frac{t_w}{k_w} + \frac{\delta_f}{k_l}$ مستقیماً داخل ضریب انتقال حرارت کلی سمت خشک $U_d = \left(\frac{1}{h_d} + R''_{cond}\right)^{-1}$ حفظ می‌شود بدون شکستن ساختار بلوک-مثلثی.
- **رفع تکینگی برداشتنی در $C^* = 1$:** اعمال فرم حدّی هوپیتال $\lim_{C^* \to 1} \varepsilon(C^*, \mathrm{NTU}^*) = \frac{\mathrm{NTU}^*}{1 + \mathrm{NTU}^*}$ و بسط تیلور مرتبه دوم در ناحیه $|1 - C^*| < 10^{-4}$ تا مشتقات KKT کاملاً پیوسته بمانند.
- **تقریب خطی-درجه دوم اونسگر برای انتگرال بسته آنتروپی:** چون انتگرال دقیق $\ln(p_{v,sat}/p_{v,wet})$ روی پروفیل‌های نمایی فرم بسته ندارد، در مدل KKT از تقریب استاندارد اونسگر/بیژن (`10.1063/1.362674`) استفاده می‌شود:
  $$\dot{S}'_{gen,\Delta T}(x) \approx \frac{\dot{q}'_d(T_d - T_{film}) + \dot{q}'_{sens,w}(T_{film} - T_{wet})}{T_{ref}^2}, \qquad \dot{S}'_{gen,\Delta \omega}(x) \approx \frac{\dot{m}'_{evap} R_v}{\bar{\omega}_{ref}}\,(\omega_{sat}(T_{film}) - \omega_{wet})$$
  و خطای نسبی این تقریب در برابر عبارت لگاریتمی دقیق در اسکریپت `06` کمّی‌سازی می‌شود.
- **تفکیک صادقانه ۲ سطح خروجی KKT:**
  - **سطح ۱ (`Exact Semi-Analytical Transcendental KKT System`):** مشتقات دقیق عبارات نمایی و دستگاه غیرجبری شرایط مرتبه اول KKT.
  - **سطح ۲ (`Asymptotic Closed-Form Scaling Laws`):** قوانین مقیاس‌بندی جبری فرم بسته برای $H^*$، $\mathrm{Be}_{th}^*$ و $\phi_m^*$ در رژیم عملکردی مبدل.

### ۳. بستار دقیق ترمودینامیکی، اتحاد گیبس–دوهم و هیدرودینامیک
- **مبنای دبی جرمی هوای خشک ثابت ($\dot{m}_{da}$):** کلیه معادلات جرم، آنتالپی و آنتروپی بر واحد جرم هوای خشک ($\mathrm{kg_{da}}$) نوشته می‌شوند؛ $\dot{m}_{da,w} = r \dot{m}_{da,in}$ اکیداً ثابت است.
- **تفکیک خواص ترمودینامیکی ثابت از خواص انتقال متغیر:** برای صدق دقیق اتحاد گیبس–دوهم تا دقت ماشین (`< 1e-12` و در حدود `1e-15`)، ظرفیت‌های گرمایی مرجع $(c_{p,a}, c_{p,v}, c_{p,l})$ و $h_{fg,0}$ در تعاریف $(h, s)$ ثابت نگه داشته می‌شوند؛ روابط وابسته به دما و رطوبت Tsilingiris (2008, `10.1016/j.enconman.2007.09.015`) منحصراً برای خواص انتقال $(\mu, k, D_{va}, \rho)$ استفاده می‌شوند.
- **آنتروپی محسوس بخار نفوذی:** جمله نامنفی (به حکم نامساوی جنسن $\ln z + z^{-1} - 1 \ge 0$):
  $$\dot{m}'_{evap} c_{p,v}\left[\ln\!\left(\frac{T_{wet}}{T_{film}}\right) + \frac{T_{film} - T_{wet}}{T_{wet}}\right] \ge 0$$
  به‌صورت صریح در $\dot{S}'_{gen,\Delta T}(x)$ وارد می‌شود.
- **دما و فشار موضعی در ترم اصطکاکی:** در مدل کامل غیرخطی، $\dot{S}'_{gen,\Delta P,k}(x) = \frac{\dot{m}_{da,k} R_{ma,k}(x)}{P_k(x)}\left|\frac{dP_k}{dx}\right| = \frac{\dot{V}_k(x)}{T_k(x)}\left|\frac{dP_k}{dx}\right|$ با محاسبه آنتروپی خروجی‌ها در فشار واقعی $(P_{sup}, P_{exh})$ انتگرال‌گیری می‌شود ($T_{ref}$ ثابت فقط تقریب خطی KKT با خطای $\mathcal{O}(\Delta T/T_0) \lesssim 4\%$ است).
- **تفکیک $f_{app}\mathrm{Re}$ از $(1+r^3)$ و DOI قطعی افت موضعی:** مدل غیرخطی از $f_{app}\mathrm{Re}$ (Muzychka & Yovanovich 2004, `10.1115/1.1643091`) به‌صورت مجزا در کانال خشک و مرطوب استفاده می‌کند؛ ضریب $(1+r^3)$ منحصراً حد مجانبی جریان کاملاً توسعه‌یافته در بخش KKT است. ضرایب افت موضعی دوربرگردان ۱۸۰ درجه ($K_{turn}$) و انقباض/انبساط ($K_c, K_e$) به **Shah & Sekulić (2003, `10.1002/9780470172605`)**، **Moshari & Heidarinejad (2017, `10.1016/j.enbuild.2017.05.080`)** و **Ham & Jeong (2016, `10.1016/j.energy.2016.02.019`)** ارجاع داده می‌شوند.
- **آب جبرانی و قضیه گوی–استودولا:** آنتالپی آب مایع جبرانی $h_l(T_{makeup})$ در موازنه انرژی فصل مشترک فیلم آب، و اگزرژی شیمیایی آن $-R_v T_0 \ln(\mathrm{RH}_0)$ در لایه اگزرژی 4E وارد می‌شوند (`Wepfer et al., 1979, 10.1115/1.3446858`).
- **معیار کمی هدایت محوری دیواره:** $M = \frac{k_w t_w}{\rho_{in} c_{p,a} H u_{in} L} < 10^{-2}$ (Maranzana et al. 2004, `10.1016/j.ijheatmasstransfer.2004.04.016`).
- **تفکیک توان هیدرولیکی و الکتریکی:** $\dot{W}_{hyd}$ داخل لایه ۱ (فیزیک ناب) و $\dot{W}_{fan,elec} = \dot{W}_{hyd}/(\eta_{fan}\eta_{motor})$ داخل لایه ۲ (ارزیابی 4E).

### ۴. ممیزی خطی‌سازی منحنی اشباع بدون برون‌یابی (`scripts/05_psychrometric_linearization_audit.py`)
- کتابخانه استاندارد پایتون (`math`, `json`)؛ معادله غیرخطی Buck (1981, `10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2`) در $P = 101325\,\mathrm{Pa}$.
- بازه‌های بررسی:
  1. پنجره‌های دمایی ثابت تا پوشش کامل اقلیمی $[5^\circ\mathrm{C}, 45^\circ\mathrm{C}]$ (شامل $[5, 25]$, $[10, 30]$, $[15, 35]$, $[5, 45]^\circ\mathrm{C}$).
  2. بازه تطبیقی امن و بدون برون‌یابی فیلم آب روی ۴ اقلیم بنچمارک Riangvilaikul & Kumar (2010): $[T_{dp,in},\; 0.5(T_{in} + T_{wb,in})]$ (و مقایسه با $[T_{dp,in},\; T_{wb,in} + 10\,\mathrm{K}]$).
- تصریح رسمی اینکه ضرایب $(\alpha_\omega, \beta_\omega)$ تابعی از اقلیم $(T_{in}, \mathrm{RH}_{in})$ هستند و تنها نسبت به متغیرهای تصمیم $(H, L, r, u_{in})$ ثابت‌اند.

### ۵. پوشش ۱۰۰٪ DOI برای ۶ گروه معادله، CEPCI و ۴ بنچمارک قفل‌شده (`scripts/04_fetch_eq_refs.py`)
- کتابخانه استاندارد پایتون، کلید `$OPENALEX_API_KEY`، کدگذاری ایمن `urllib.parse.quote(doi, safe="")` برای DOIهای دارای کاراکتر خاص (مانند Buck 1981)، و مسیر جایگزین دوگانه **`OpenAlex → CrossRef API fallback`**.
- **۴ بنچمارک قفل‌شده با وضعیت دقیق تقارن دیواره ($N_{sides}$):**
  - **Benchmark 1:** Riangvilaikul & Kumar (2010, *Energy Build.*, `10.1016/j.enbuild.2009.10.034`) — **$\mathbf{N_{sides}=1}$** ($P_w = W$، سلول تک‌جفت عایق از بیرون).
  - **Benchmark 2:** Lin et al. (2016, *Energy Convers. Manag.*, `10.1016/j.enconman.2015.11.059`) & Pakari & Ghani (2019, *Int. J. Refrig.*, `10.1016/j.ijrefrig.2019.01.013`) — **$\mathbf{N_{sides}=2}$** ($P_w = 2W$؛ تفکیک نمونه تک‌جفت آزمایشگاهی در صورت وجود).
  - **Benchmark 3:** Xu et al. (2017, *Appl. Energy*, `10.1016/j.apenergy.2017.06.095`) & Moshari & Heidarinejad (2017, *Energy Build.*, `10.1016/j.enbuild.2017.05.080`) — **$\mathbf{N_{sides}=2}$** ($P_w = 2W$).
  - **Benchmark 4:** Wang et al. (2019, *Energy*, `10.1016/j.energy.2019.01.099`) — **$\mathbf{N_{sides}=2}$** ($P_w = 2W$، مقایسه مستقیم قانون دوم بدون اصطکاک).
- **مراجع قطعی 4E و تراز اقتصادی (`2024 USD` با CEPCI):**
  - Kousar et al. (2022, *J. Build. Eng.*, `10.1016/j.jobe.2021.103466`)
  - Çalışkan, Dinçer & Hepbaşlı (2012, *Energy Build.*, `10.1016/j.enbuild.2012.03.024` و *Energy*, `10.1016/j.energy.2012.01.075`)
  - Jamil & Zubair (2017, *Energy*, `10.1016/j.energy.2017.08.053`) — فرمول تراز شاخص هزینه $\mathrm{CEPCI}$
  - Zare et al. (2025, *Int. J. Thermofluids*, `10.1016/j.ijft.2025.101292`)

### ۶. اسکریپت تست نقطه‌ای بستار و گرادیان KKT در فاز ۲ (`scripts/06_phase2_closure_and_kkt_spotcheck.py`)
- صرفاً کتابخانه استاندارد پایتون (`math`)، بدون کد حلگر BVP فاز ۳.
- معیارهای قبولی اجباری:
  - `Energy & Entropy Gibbs–Duhem Residual < 1e-12`
  - `Gouy–Stodola Exergy Closure Residual < 1e-12`
  - `L'Hopital C* = 1 Continuity Error < 1e-10`
  - `Analytical KKT Gradient vs Central Finite Difference < 1e-6`
  - گزارش درصد خطای تقریب درجه دوم اونسگر $\dot{S}_{gen,\Delta \omega}^*$ نسبت به لگاریتم دقیق.

---

## فهرست فایل‌های تولیدی در اجرای فاز ۲

1. `scripts/04_fetch_eq_refs.py` → `data/phase2_eq_refs.json` و `data/phase2_eq_refs.md`
2. `scripts/05_psychrometric_linearization_audit.py` → `data/linearization_audit.json` و `data/linearization_audit.md`
3. `PHASE2_MATHEMATICAL_MODEL.md` (معادلات شماره‌گذاری‌شده `Eq. (1)–(N)` با واحد SI، لینک DOI، جدول `Closure Audit`، جدول بنچمارک‌ها و لایه 4E)
4. `PHASE2_KKT_DERIVATION.md` (فرمولاسیون $(A_f, V_{max})$، قضیه ۱ با ۳ رژیم KKT، قطری‌سازی $\mathrm{Le}_f=1$، حد هوپیتال $C^*=1$، تقریب اونسگر، و ۲ سطح KKT)
5. `scripts/06_phase2_closure_and_kkt_spotcheck.py` → `data/phase2_spotcheck_report.md`
6. به‌روزرسانی `GLOSSARY.md` (نمادهای SI بر مبنای $\dot{m}_{da}$)، `DECISIONS.md` و `SESSION_LOG.md`.

# مشخصات ریاضی، ترمودینامیکی، هیدرودینامیکی و چارچوب دولایه 4E (فاز ۲ — نسخه قفل‌شده)
# Q1-Journal / PhD-Thesis Mathematical, Thermodynamic, Hydrodynamic & Two-Tier 4E Model Specification

> **عنوان رسمی قفل‌شده (EN):** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
> **عنوان رسمی قفل‌شده (FA):** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
>
> **مرجعیت داده‌ها:** تمامی ۲۷ لینک DOI این سند به‌صورت قطعی در [`data/phase2_eq_refs.md`](data/phase2_eq_refs.md) و [`data/phase2_eq_refs.json`](data/phase2_eq_refs.json) راستی‌آزمایی شده‌اند (`27/27 resolved`, `27/27 author-verified`). مرجع تاریخی Wepfer et al. (1979) فاقد DOI ثبت‌شده در OpenAlex/CrossRef بوده و به‌صورت صریح `[No DOI]` علامت‌گذاری شده است.

---

## ۱. تمایز صریح از مقاله مادر Wang et al. (2019) — خط قرمز شماره ۱
## 1. Explicit Differentiation from Wang et al. (2019) — Red Line #1

| مؤلفه / ویژگی (Feature) | مقاله مادر: Wang et al. (2019, *Energy*) [`10.1016/j.energy.2019.01.099`](https://doi.org/10.1016/j.energy.2019.01.099) | پژوهش حاضر (Present Study — Phase 2 & 3) |
| :--- | :--- | :--- |
| **مؤلفه آنتروپی اصطکاکی ($\dot{S}_{gen,\Delta P}$)** | در شاخص ترکیبی به افت فشار اشاره شده است. سهم دقیق اصطکاک تأیید نشده است. | مدلسازی دقیق موضعی با $(T(x), P(x))$ در هر دو کانال خشک و مرطوب، با $f_{app}\mathrm{Re}$ و گزینهٔ افت‌های موضعی ($K_{turn}, K_c, K_e$). مقایسهٔ پایه فقط افت هستهٔ مستقیم را دارد. |
| **بهینه‌سازی تحلیلی** | جستجوی پارامتری / عددی | استخراج شرایط تحلیلی KKT (با LICQ/SOSC) با ۶ مجموعهٔ فعال نمونه، حد درونی با قید بار غیرفعال ($\mathrm{Be}_{th}^*=0.50$) و جست‌وجوی پارتوی غیرخطی |
| **امضای بی‌بعد قانون دوم** | صورت‌بندی دقیق شاخص‌ها تأیید نشده است | ماتریس بی‌بعد $(\mathrm{Be}_{th}, \phi_m, N_s, N_{s,Q})$ |
| **بستار گیبس–دوهم و آب جبرانی** | جزئیات بستار از پیش‌نمایش قابل تأیید نیست | مبنای $\dot{m}_{da}$ ثابت + $(c_{p,a}, c_{p,v}, c_{p,l}, h_{fg,0})$ ثابت در $(h,s)$ + جمله جنسن بخار نفوذی + اگزرژی شیمیایی آب جبرانی $-R_v T_0 \ln\mathrm{RH}_0$ |
| **چارچوب ارزیابی 4E** | در پیش‌نمایش تأیید نشده است | معماری دولایه: لایه ۱ ترموهیدرولیک ناب ($\dot{W}_{hyd}$)، لایه ۲ ارزیابی پسا-بهینگی Energy/Exergy/CO₂/Economic با تراز `CEPCI` (`2024 USD`) |

---

## ۲. هندسه استک و ۴ حجم کنترل (System Geometry & Four Control Volumes)

```mermaid
flowchart LR
    subgraph CV4["CV-4: Total Stack (A_f = W * H_stack, V_core = A_f * L <= V_max)"]
        CV1["CV-1: Dry Channel (x: 0 -> L)\nT_d(x), omega_d = omega_in, P_d(x)\nm_da,in = const"]
        CV2["CV-2: Wall + Stagnant Water Film\nR''_cond = t_w/k_w + delta_f/k_l\nMakeup Water: m'_evap, h_l(T_makeup)"]
        CV3["CV-3: Wet Channel (x: L -> 0)\nT_w(x), omega_w(x), P_w(x)\nm_da,w = r * m_da,in = const"]
        CV1 -- "q'_d(x)" --> CV2
        CV2 -- "q'_sens,w(x) + m'_evap*h_v(T_film)" --> CV3
    end
```

قرارداد مختصات: $x = 0$ ورودی هوای خشک (و خروجی هوای تخلیه مرطوب)؛ $x = L$ انتهای کانال خشک (محل انشعاب کسر $r$ به کانال مرطوب و خروجی هوای تأمین با کسر $1-r$).

- **تعداد جفت‌کانال‌ها (تطبیقی پیوسته روی سطح پیشانی کل ثابت $A_f = W H_{stack}$)** ([Shah & Sekulić, 2003](https://doi.org/10.1002/9780470172605); [Bejan, 1996](https://doi.org/10.1063/1.362674)):
  $$\text{Eq. (1)}: \quad N_{ch}(H) = \frac{H_{stack}}{2(H + t_w)}, \qquad \sigma(H) = \frac{H}{H + t_w} \qquad [\mathrm{-,\;-}]$$
- **مساحت مقطع خشک، قطر هیدرولیکی و محیط خیس‌خورده ($N_{sides} \in \{1,2\}$ عامل تقارن دیواره):**
  $$\text{Eq. (2)}: \quad A_{c,d}(H) = \frac{A_f}{2}\sigma(H), \qquad D_h = 2H, \qquad P_w = N_{sides} W \qquad [\mathrm{m^2,\;m,\;m}]$$
- **مساحت کل انتقال حرارت در استک متقارن ($N_{sides} = 2$) و سرعت پیشانی:**
  $$\text{Eq. (3)}: \quad A_s(H, L) = 2 N_{ch}(H) W L = \frac{A_f L}{H + t_w}, \qquad u_f = \frac{\dot{m}_{da,in}}{\rho_{da,in} A_f} = \frac{1}{2}\sigma(H) u_{in} \qquad [\mathrm{m^2,\;m/s}]$$

---

## ۳. جدول ممیزی فروض (Quantitative Assumptions Audit Table)

| فرض (Assumption) | معیار / بیان کمی (Criterion / Bound) | منبع دارای DOI |
| :--- | :--- | :--- |
| حالت ماندگار و یک‌بعدی | $\partial/\partial t = 0$؛ متغیرهای Bulk در طول $x$ | [Ren & Yang (2006)](https://doi.org/10.1016/j.ijheatmasstransfer.2005.08.019) |
| جریان آرام | $\mathrm{Re}_{D_h} = \frac{\rho u D_h}{\mu} \le 2300$ در هر دو کانال | [Muzychka & Yovanovich (2009)](https://doi.org/10.1115/1.4000377) |
| فیلم آب نازک، راکد و یکنواخت | $\delta_f \ll H$؛ پوشش کامل دیواره؛ تبخیر با آب جبرانی در $T_{makeup}$ | [Riangvilaikul & Kumar (2010)](https://doi.org/10.1016/j.enbuild.2009.10.034) |
| دیواره‌های خارجی عایق | $\dot{q}_{ext} = 0$؛ دمای سطح خارجی متقارن برای $N_{sides}=2$ | [Wang et al. (2019)](https://doi.org/10.1016/j.energy.2019.01.099) |
| هدایت محوری ناچیز دیواره | $M = \frac{k_w t_w}{\rho_{in} c_{p,a} H u_{in} L} < 10^{-2}$ | [Maranzana et al. (2004)](https://doi.org/10.1016/j.ijheatmasstransfer.2004.04.016) |
| مخلوط گاز ایده‌آل هوا–بخار | $P = p_a + p_v$، $R_a = 287.058$, $R_v = 461.5\,\mathrm{J/(kg\cdot K)}$ | [Buck (1981)](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2) |
| نفوذ محوری ناچیز در هوا | $\mathrm{Pe} = \mathrm{Re}\cdot\mathrm{Pr} \gg 1$ در طول کانال | [Cui et al. (2014)](https://doi.org/10.1016/j.enconman.2014.08.056) |

---

## ۴. تفکیک خواص ترمودینامیکی و اتحاد دقیق گیبس–دوهم
## 4. Thermodynamic Property Separation & Exact Gibbs–Duhem Closure

> [!IMPORTANT]
> **قاعده طلایی بستار (`< 1e-12`):** ظرفیت‌های گرمایی مرجع $(c_{p,a}, c_{p,v}, c_{p,l})$ و آنتالپی تبخیر مرجع $h_{fg,0}$ در تعاریف $(h, s)$ **اکیداً ثابت** نگه داشته می‌شوند تا مشتق کلی آنتروپی در ODEها دقیقاً برابر تفاضل ورودی–خروجی حجم کنترل شود. روابط وابسته به دما و رطوبت **Tsilingiris (2008, [`10.1016/j.enconman.2007.09.015`](https://doi.org/10.1016/j.enconman.2007.09.015))** **منحصراً برای خواص انتقال** $(\mu, k, D_{va}, \rho)$ استفاده می‌شوند.

- **دبی جرمی هوای خشک ثابت (بر واحد کل استک یا یک جفت‌کانال):**
  $$\text{Eq. (4)}: \quad \dot{m}_{da,d} = \dot{m}_{da,in} = \text{const}, \qquad \dot{m}_{da,sup} = (1-r)\dot{m}_{da,in}, \qquad \dot{m}_{da,w} = r\,\dot{m}_{da,in} \qquad [\mathrm{kg_{da}/s}]$$
- **ثوابت ترمودینامیکی مرجع (دمای مرجع $T_{ref,0} = 273.15\,\mathrm{K}$ و فشار مرجع $P_{ref,0} = 101325\,\mathrm{Pa}$):**
  $$\text{Eq. (5)}: \quad c_{p,a} = 1006,\quad c_{p,v} = 1860,\quad c_{p,l} = 4186\;[\mathrm{J/(kg\cdot K)}],\quad h_{fg,0} = 2501000\;[\mathrm{J/kg}],\quad \frac{M_v}{M_a} = 0.621945$$
- **آنتالپی و آنتروپی هوای مرطوب بر واحد جرم هوای خشک** ([Qureshi & Zubair, 2003](https://doi.org/10.1002/er.933); [Chengqin et al., 2002](https://doi.org/10.1016/S0360-1323%2801%2900104-4); Wepfer et al., 1979 [ASHRAE Trans., no DOI]):
  $$\text{Eq. (6)}: \quad h(T,\omega) = c_{p,a}(T - T_{ref,0}) + \omega\big[h_{fg,0} + c_{p,v}(T - T_{ref,0})\big] \qquad [\mathrm{J/kg_{da}}]$$
  $$\text{Eq. (7)}: \quad s(T,\omega,P) = \left(c_{p,a} + \omega c_{p,v}\right)\ln\!\left(\frac{T}{T_{ref,0}}\right) - R_a \ln\!\left(\frac{p_a}{P_{ref,0}}\right) - \omega R_v \ln\!\left(\frac{p_v}{P_{ref,0}}\right) + \omega s_{fg,0} \qquad [\mathrm{J/(kg_{da}\cdot K)}]$$
  که در آن $p_v = \frac{\omega P}{0.621945 + \omega}$، $p_a = P - p_v$، و $s_{fg,0} = s_{v,0}(T_{ref,0}, P_{ref,0}) - s_{l,0}(T_{ref,0}) = h_{fg,0}/T_{ref,0}$ (بسته به مرجع آب مایع در $T_{ref,0}$، به طوری که $s_l(T) = c_{p,l}\ln(T/T_{ref,0})$ و $h_l(T) = c_{p,l}(T - T_{ref,0})$).
  *(یادداشت بستار: برای آنکه اختلاف آنتروپی تبخیر در دمای $T_{film}$ دقیقاً با $h_v(T_{film}) - h_l(T_{film}) = h_{fg,0} + (c_{p,v}-c_{p,l})(T_{film}-T_{ref,0})$ سازگار باشد، مقدار مرجع $s_{fg,0} \equiv h_{fg,0}/T_{ref,0}$ به‌همراه مرجع بخار $p_{v,ref} = p_{v,sat}(T_{ref,0})$ انتخاب می‌شود تا $s_v(T_{film}, p_{v,sat}) - s_l(T_{film}) = \frac{h_{fg,0}}{T_{ref,0}} + (c_{p,v}-c_{p,l})\ln(T_{film}/T_{ref,0}) - R_v\ln(p_{v,sat}(T_{film})/p_{v,ref})$ دقیقاً با اتحاد کلازیوس–کلاپیرون/گیبس–دوهم هم‌تراز بماند.)*
- **فشار بخار اشباع و نسبت رطوبت اشباع (Buck 1981)** ([`10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2`](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2)):
  $$\text{Eq. (8)}: \quad p_{v,sat}(T_C) = 611.21 \exp\!\left[\left(18.678 - \frac{T_C}{234.5}\right)\frac{T_C}{257.14 + T_C}\right] \; [\mathrm{Pa}], \qquad \omega_{sat}(T,P) = 0.621945\,\frac{p_{v,sat}(T_C)}{P - p_{v,sat}(T_C)} \; [\mathrm{kg_v/kg_{da}}]$$
- **خواص انتقال (ممنوع در $h, s$):**
  $$\text{Eq. (9)}: \quad \mu(T,\omega),\; k(T,\omega),\; D_{va}(T,P),\; \rho(T,\omega,P) = f_{\text{Tsilingiris}}(T,\omega,P) \qquad \text{([Tsilingiris, 2008](https://doi.org/10.1016/j.enconman.2007.09.015))}$$

---

## ۵. معادلات دیفرانسیل پایستگی ۱بعدی و شرایط مرزی دوسویه
## 5. 1D Conservation ODEs & Two-Point Boundary Conditions

با مختصات $x \in [0, L]$ هم‌جهت با هوای خشک (و خلاف جهت حرکت هوای مرطوب که از $x=L$ به $x=0$ جریان دارد):

- **کانال خشک (CV-1، روی یک جفت‌کانال با محیط انتقال $P_w = N_{sides} W$):** ([Ren & Yang, 2006](https://doi.org/10.1016/j.ijheatmasstransfer.2005.08.019); [Lin et al., 2018](https://doi.org/10.1016/j.apenergy.2018.02.120)):
  $$\text{Eq. (10)}: \quad \dot{q}'_d(x) = U_d P_w (T_d - T_{film}), \qquad U_d = \left(\frac{1}{h_d} + R''_{cond}\right)^{-1}, \qquad R''_{cond} = \frac{t_w}{k_w} + \frac{\delta_f}{k_l} \qquad [\mathrm{W/m}]$$
  $$\text{Eq. (11)}: \quad \frac{dT_d}{dx} = -\frac{\dot{q}'_d(x)}{\dot{m}_{da,d}\, c_{p,ma}(\omega_{in})}, \qquad \frac{d\omega_d}{dx} = 0, \qquad c_{p,ma}(\omega) \equiv c_{p,a} + \omega c_{p,v}$$
- **موازنه انرژی فصل مشترک دیواره–فیلم آب (CV-2، معادله جبری برای $T_{film}(x)$ با آب جبرانی):**
  $$\text{Eq. (12)}: \quad \dot{m}'_{evap}(x) = h_m P_w \big[\omega_{sat}(T_{film}, P_w) - \omega_w\big], \qquad h_m = \frac{h_w}{\mathrm{Le}_f\, c_{p,ma}(\omega_w)} \qquad [\mathrm{kg_v/(m\cdot s)}]$$
  $$\text{Eq. (13)}: \quad \dot{q}'_d(x) + \dot{m}'_{evap}(x)\, h_l(T_{makeup}) = \dot{q}'_{sens,w}(x) + \dot{m}'_{evap}(x)\, h_v(T_{film})$$
  که در آن $\dot{q}'_{sens,w}(x) = h_w P_w (T_{film} - T_w)$ و ضریب لوئیس $\mathrm{Le}_f$ مطابق [Kloppers & Kröger (2005)](https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004) تعریف می‌شود:
  $$\text{Eq. (14)}: \quad \mathrm{Le}_f = 0.865^{2/3}\,\frac{\left(\frac{\omega_{sat,film}+0.622}{\omega_w+0.622} - 1\right)}{\ln\!\left(\frac{\omega_{sat,film}+0.622}{\omega_w+0.622}\right)} \qquad (\mathrm{Le}_f = 1 \text{ در مدل خطی KKT})$$
- **کانال مرطوب (CV-3، جهت حرکت هوای مرطوب از $x=L$ به $x=0$؛ لذا علامت منفی روی مشتق $x$):**
  $$\text{Eq. (15)}: \quad -\dot{m}_{da,w}\frac{d\omega_w}{dx} = \dot{m}'_{evap}(x) \implies \frac{d\omega_w}{dx} = -\frac{\dot{m}'_{evap}(x)}{\dot{m}_{da,w}}$$
  $$\text{Eq. (16)}: \quad -\dot{m}_{da,w}\frac{dh_w}{dx} = \dot{q}'_{sens,w}(x) + \dot{m}'_{evap}(x)\,h_v(T_{film}) \implies \frac{dT_w}{dx} = -\frac{\dot{q}'_{sens,w}(x) + \dot{m}'_{evap}(x)\,c_{p,v}(T_{film} - T_w)}{\dot{m}_{da,w}\,c_{p,ma}(\omega_w)}$$
  *(بررسی جمع CV-1+CV-2+CV-3: $\dot{m}_{da,d}\frac{dh_d}{dx} - \dot{m}_{da,w}\frac{dh_w}{dx} = \dot{m}'_{evap} h_l(T_{makeup})$ دقیقاً با موازنه آنتالپی کل حجم کنترل برابر است!)*
- **شرایط مرزی دوسویه (Two-Point BCs در $x=0$ و $x=L$):**
  $$\text{Eq. (17)}: \quad T_d(0) = T_{in}, \qquad \omega_d(0) = \omega_{in}, \qquad P_d(0) = P_{in}$$
  $$\text{Eq. (18)}: \quad T_w(L) = T_d(L), \qquad \omega_w(L) = \omega_{in}, \qquad P_w(L) = P_d(L) - \Delta P_{turn}$$

---

## ۶. هیدرودینامیک، $f_{app}\mathrm{Re}$ و افت‌های موضعی
## 6. Hydrodynamics, Apparent Friction Factor & Minor Losses

- **مدل ترکیبی جریان در حال توسعه (Muzychka & Yovanovich, 2009, [`10.1115/1.4000377`](https://doi.org/10.1115/1.4000377); 2004, [`10.1115/1.1643752`](https://doi.org/10.1115/1.1643752)):**
  $$\text{Eq. (19)}: \quad f_{app}\mathrm{Re}_{D_h}(z^+) = \left[\left(\frac{3.44}{\sqrt{z^+}}\right)^2 + (f\mathrm{Re})_{fd}^2\right]^{1/2}, \qquad z^+ = \frac{z}{D_h \mathrm{Re}_{D_h}}, \qquad (f\mathrm{Re})_{fd} = 24 \quad (\text{کانال صفحه‌ای موازی})$$
  $$\text{Eq. (20)}: \quad \mathrm{Nu}_z(z^*) = \left[\left(C_4\,\frac{f_{app}\mathrm{Re}_{D_h}}{\sqrt{z^*}}\right)^m + \mathrm{Nu}_{fd}^m\right]^{1/m}, \qquad z^* = \frac{z}{D_h \mathrm{Re}_{D_h} \mathrm{Pr}}, \qquad \mathrm{Nu}_{fd} = 7.54\;(\text{دمای ثابت}) / 8.235\;(\text{شار ثابت})$$
  *(مقادیر دقیق ثابت‌های تجربی $C_4, m$ در مرجع `10.1115/1.1643752` برای مدل عددی فاز ۳ ثبت خواهند شد؛ در مدل خطی KKT صرفاً حد توسعه‌یافته با ضریب $(1+r)$ برای افت فشار شاخه $\Delta P_{branch,w}$ و ضریب $(1+r^2)$ برای توان هیدرولیکی اصطکاکی $\dot{W}_{hyd,fric}$ استفاده می‌شود.)*
- **ODEهای افت فشار در هر دو کانال ($z_d = x$ و $z_w = L - x$):**
  $$\text{Eq. (21)}: \quad \frac{dP_d}{dx} = -\frac{2\,(f_{app,d}\mathrm{Re}_d)\,\mu_d u_d}{D_h^2}, \qquad \frac{dP_w}{dx} = +\frac{2\,(f_{app,w}\mathrm{Re}_w)\,\mu_w u_w}{D_h^2} \qquad [\mathrm{Pa/m}]$$
- **افت‌های موضعی دوربرگردان ۱۸۰ درجه، انقباض و انبساط:**
  $$\text{Eq. (22)}: \quad \Delta P_{minor} = K_c \frac{\rho_{in} u_{in}^2}{2} + K_{turn} \frac{\rho(L) u_w(L)^2}{2} + K_e \frac{\rho_{exh} u_w(0)^2}{2} \qquad [\mathrm{Pa}]$$
  > [!NOTE]
  > **ردیابی DOI افت موضعی (`[PDF Verification Required]`):** منابع رسمی عبارت‌اند از [Shah & Sekulić (2003)](https://doi.org/10.1002/9780470172605)، [Moshari & Heidarinejad (2017)](https://doi.org/10.1016/j.enbuild.2017.05.080) و [Ham & Jeong (2016)](https://doi.org/10.1016/j.energy.2016.02.019). به دلیل عدم درج مقادیر عددی $K_{turn}, K_c, K_e$ در چکیده مقالات (طبق اسکن `04_fetch_eq_refs.py`)، هیچ مقدار حدسی ثبت نمی‌شود و مقادیر نهایی در فاز ۳ مستقیماً از متن کامل/PDF قفل خواهند شد.

---

## ۷. تولید آنتروپی سه‌گانه دقیق، اتحاد گوی–استودولا و شاخص‌های بی‌بعد
## 7. Exact Three-Component Entropy Generation, Gouy–Stodola Closure & Second-Law Metrics

با مراجع [Bejan (1996)](https://doi.org/10.1063/1.362674)، [Yang et al. (2024a)](https://doi.org/10.1115/1.4065740)، [Qureshi & Zubair (2003)](https://doi.org/10.1002/er.933)، [Chengqin et al. (2002)](https://doi.org/10.1016/S0360-1323%2801%2900104-4)، و Wepfer, Gaggioli & Obert (1979, *ASHRAE Trans.*, 85(1), 214–230 `[No DOI registered]`):

- **مؤلفه اول — تولید آنتروپی حرارتی (شامل جمله نامنفی جنسن برای بخار نفوذی):**
  $$\text{Eq. (23)}: \quad \dot{S}'_{gen,\Delta T}(x) = \dot{q}'_d\left(\frac{1}{T_{film}} - \frac{1}{T_d}\right) + \dot{q}'_{sens,w}\left(\frac{1}{T_w} - \frac{1}{T_{film}}\right) + \dot{m}'_{evap}\,c_{p,v}\left[\ln\!\left(\frac{T_w}{T_{film}}\right) + \frac{T_{film} - T_w}{T_w}\right] \ge 0 \qquad [\mathrm{W/(m\cdot K)}]$$
  *(توجه: نامساوی جنسن $\ln z + z^{-1} - 1 \ge 0$ به ازای $z = T_w/T_{film} > 0$ نامنفی‌بودن جمله بخار نفوذی را اثبات می‌کند.)*
- **مؤلفه دوم — تولید آنتروپی نفوذ جرم (گرادیان پتانسیل شیمیایی بخار آب):**
  $$\text{Eq. (24)}: \quad \dot{S}'_{gen,\Delta \omega}(x) = \dot{m}'_{evap}\,R_v\,\ln\!\left(\frac{p_{v,sat}(T_{film})}{p_{v,w}(x)}\right) \ge 0 \qquad [\mathrm{W/(m\cdot K)}]$$
- **مؤلفه سوم — تولید آنتروپی اصطکاکی با دما و فشار موضعی $(T_k(x), P_k(x))$:**
  $$\text{Eq. (25)}: \quad \dot{S}'_{gen,\Delta P}(x) = \sum_{k \in \{d,w\}} \frac{\dot{m}_{da,k} R_{ma,k}(x)}{P_k(x)}\left|\frac{dP_k}{dx}\right| = \sum_{k \in \{d,w\}} \frac{\dot{V}_k(x)}{T_k(x)}\left|\frac{dP_k}{dx}\right| \ge 0 \qquad [\mathrm{W/(m\cdot K)}]$$
  که در آن $R_{ma,k} = R_a + \omega_k R_v$ است.
- **موازنه آنتروپی سراسری و اتحاد دقیق گوی–استودولا روی هسته مبدل (`CV-Core / CV-4`، شامل اگزرژی شیمیایی و حرارتی آب جبرانی در $T_{makeup}$):**
  $$\text{Eq. (26)}: \quad \dot{S}_{gen,total} = \dot{m}_{da,sup}\,s_{sup} + \dot{m}_{da,w}\,s_{exh} - \dot{m}_{da,in}\,s_{in} - \dot{m}_{makeup}\,s_l(T_{makeup}) = \int_0^L \left(\dot{S}'_{gen,\Delta T} + \dot{S}'_{gen,\Delta \omega} + \dot{S}'_{gen,\Delta P}\right) dx + \dot{S}_{gen,turn}$$
  $$\text{Eq. (27)}: \quad ex_{ch,l} = -R_v T_0 \ln(\mathrm{RH}_0) \quad [\mathrm{J/kg}], \qquad \dot{E}x_{dest,core} = T_0 \dot{S}_{gen,total} = \dot{E}x_{in} + \dot{E}x_{makeup}(T_{makeup}) - \dot{E}x_{sup}(P_{sup}) - \dot{E}x_{exh}(P_{exh}) \quad [\mathrm{W}]$$
  *(یادداشت ممیزی دوحجمی — بدون $\dot{W}_{hyd}$ در `CV-Core`: چون هیچ کار محوری از دیواره هسته مبدل `CV-4` عبور نمی‌کند و اگزرژی ویژه جریان هوای مرطوب $ex(T,\omega,P) = ex(T,\omega,P_0) + R_{ma}(\omega) T_0 \ln(P/P_0)$ از پیش شامل افت اگزرژی مکانیکی فشار است، افزودن $+\dot{W}_{hyd}$ در کنار اگزرژی‌های وابسته به فشار خروجی $(\dot{E}x_{sup}(P_{sup}), \dot{E}x_{exh}(P_{exh}))$ باعث دوبارشماری جمله $\int_0^L \sum_k \dot{V}_k |dP_k/dx|\,(T_0/T_k)\,dx = T_0\dot{S}_{gen,\Delta P}$ می‌شود. بنابراین تفکیک دقیق برابر است با: $\dot{E}x_{in}(P_{in}) - \dot{E}x_{sup}(P_{sup}) - \dot{E}x_{exh}(P_{exh}) = [\dot{E}x_{in}(P_0) - \dot{E}x_{sup}(P_0) - \dot{E}x_{exh}(P_0)] + T_0\dot{S}_{gen,\Delta P,core}$ و بستار در فشارهای واقعی خروجی تا `< 1e-12` برقرار است.)*
- **امضای بی‌بعد قانون دوم:**
  $$\text{Eq. (28)}: \quad \mathrm{Be}_{th} = \frac{\dot{S}_{gen,\Delta T} + \dot{S}_{gen,\Delta \omega}}{\dot{S}_{gen,total}}, \qquad \phi_m = \frac{\dot{S}_{gen,\Delta \omega}}{\dot{S}_{gen,\Delta T} + \dot{S}_{gen,\Delta \omega}}, \qquad N_s = \frac{\dot{S}_{gen,total}}{\dot{m}_{da,in} c_{p,a}}, \qquad N_{s,Q} = \frac{T_0 \dot{S}_{gen,total}}{\dot{Q}_{cool}}$$

---

## ۸. معماری ارزیابی دولایه 4E (Two-Tier 4E Assessment Framework)

- **لایه ۱ (`CV-Core / CV-4` — فیزیک ناب درون بهینه‌سازی KKT/پارتو):** بدون هیچ وزن قیمتی سلیقه‌ای و بدون کار محوری خارجی؛ فقط $\dot{S}_{gen,total}$ هسته (مستقل از $T_0$) و توان هیدرولیکی اصطکاکی/موضعی لازم $\dot{W}_{hyd} = \int_0^L \sum_k \dot{V}_k |dP_k/dx|\,dx + \dot{W}_{hyd,minor}$ (فن بیرون از مرز `CV-Core` قرار دارد و افت فشار در فشار واقعی پورت‌های خروجی $(P_{sup}, P_{exh})$ لحاظ می‌شود).
- **لایه ۲ (`CV-System` — مرز توسعه‌یافته شامل فن و الکتروموتور در ارزیابی پسا-بهینگی 4E):**
  - **توان الکتریکی فن و تلفات الکترومکانیکی:** $\dot{W}_{fan,elec} = \dot{W}_{hyd} / (\eta_{fan}\,\eta_{motor}) = \dot{W}_{hyd} + \dot{W}_{fan,loss}$، که در آن $\dot{W}_{hyd}$ صرف جبران افت فشار هسته (یا بازگرداندن پورت‌ها به فشار محیط $P_{amb}$) و $\dot{W}_{fan,loss} = \dot{W}_{fan,elec} - \dot{W}_{hyd}$ به‌صورت گرمای اتلافی در $T_0 = T_{in}$ دفع می‌شود (ورود صرفاً در لایه ۲ و در $\mathrm{COP}_e$، $\eta_{ex}$، $\mathrm{CO_2}$ و $\mathrm{UCC}$).
  - **Energy:** $\varepsilon_{wb} = \frac{T_{in} - T_{sup}}{T_{in} - T_{wb,in}}$، $\varepsilon_{dp} = \frac{T_{in} - T_{sup}}{T_{in} - T_{dp,in}}$، $\dot{Q}_{cool} = \dot{m}_{da,sup} c_{p,ma}(T_{in} - T_{sup})$، $\mathrm{COP}_e = \frac{\dot{Q}_{cool}}{\dot{W}_{fan,elec}}$، و نرخ مصرف آب $\mathrm{WUR} = \frac{\dot{m}_{makeup}}{\dot{Q}_{cool}}$ ([Kousar et al., 2022](https://doi.org/10.1016/j.jobe.2021.103466); [Zare et al., 2025](https://doi.org/10.1016/j.ijft.2025.101292)).
  - **Exergy (`CV-System` با حالت مرده محیط ورودی $(T_{in}, P_{in}, \mathrm{RH}_{in})$ و آب جبرانی در $T_{makeup}$):**
    - **بازده اگزرژی عملکردی (Functional Exergy Efficiency):** جریان تخلیه $\dot{E}x_{exh}$ به‌عنوان پساب خروجی (effluent loss) در صورت مخرج/محصول به حساب نمی‌آید:
      $$\eta_{ex} = \frac{\dot{E}x_{product}}{\dot{E}x_{fuel}} = \frac{\max\!\big(0,\; \dot{E}x_{sup} - \dot{E}x_{in,sup}\big)}{\dot{E}x_{in,w} + \dot{E}x_{makeup}(T_{makeup}) + \dot{W}_{fan,elec}}$$
      ([Çalışkan et al., 2011](https://doi.org/10.1016/j.ijrefrig.2011.02.001); [Farmahini Farahani et al., 2012](https://doi.org/10.1016/j.energy.2012.01.075))
    - **تراز دقیق قانون دوم روی کل `CV-System`:** در صورت تفکیک پورت‌های هسته در $(P_{sup}, P_{exh})$، تراز گوی–استودولا برای ترکیب هسته + فن + موتور برابر است با:
      $$\dot{E}x_{in} + \dot{E}x_{makeup}(T_{makeup}) + \dot{W}_{fan,elec} - \dot{W}_{hyd} = \dot{E}x_{sup}(P_{sup}) + \dot{E}x_{exh}(P_{exh}) + \dot{E}x_{dest,core,amb} + \dot{W}_{fan,loss}$$
      که در آن $\dot{E}x_{dest,sys} = \dot{E}x_{dest,core,amb} + \dot{W}_{fan,loss} = T_{in}\dot{S}_{gen,total} + (\dot{W}_{fan,elec} - \dot{W}_{hyd})$ و معادل $\dot{E}x_{fuel} = \dot{E}x_{sup} + \dot{E}x_{exh,loss} + \dot{E}x_{dest,sys} + \dot{W}_{hyd}$ (یا پس از بازگرداندن فشار خروجی‌ها به $P_{amb}$، $\dot{E}x_{fuel} = \dot{E}x_{product}(P_{amb}) + \dot{E}x_{exh}(P_{amb}) + \dot{E}x_{dest,sys}$ با دقت ماشین) برقرار است.
  - **Environmental ($\mathrm{CO_2}$):** کاهش نشر سالانه نسبت به چیلر تراکمی مرجع با $\mathrm{COP}_{vc}$:
    $$\text{Eq. (29)}: \quad \Delta \dot{m}_{\mathrm{CO_2},ann} = \tau_{op}\left(\frac{\dot{Q}_{cool}}{\mathrm{COP}_{vc}} - \dot{W}_{fan,elec}\right)\mathrm{EF}_{\mathrm{CO_2}} \qquad [\mathrm{kg_{CO_2}/yr}]$$
    ([Çalışkan et al., 2012](https://doi.org/10.1016/j.enbuild.2012.03.024))
  - **Economic (UCC همگن‌شده به `2024 USD` با `CEPCI`):**
    $$\text{Eq. (30)}: \quad \mathrm{CRF} = \frac{i(1+i)^n}{(1+i)^n - 1}, \qquad C_{inv,2024} = C_{inv,base}\frac{\mathrm{CEPCI}_{2024}}{\mathrm{CEPCI}_{base}}, \qquad \mathrm{UCC} = \frac{\mathrm{CRF}\,C_{inv,2024} + C_{O\&M} + C_{elec} + C_{water}}{\tau_{op}\,\dot{Q}_{cool}/1000} \; [\mathrm{USD/kWh}]$$
    ([Jamil & Zubair, 2017](https://doi.org/10.1016/j.energy.2017.08.053))
    > [!NOTE]
    > **پرچم راستی‌آزمایی عددی (`[PDF/Region Verification Required]`):** مقادیر عددی وابسته به سال و منطقه ($i, n, \tau_{op}, \mathrm{CEPCI}_{base}, \mathrm{CEPCI}_{2024}$, تعرفه برق/آب، $\mathrm{EF}_{\mathrm{CO_2}}$) در فاز ۳ پس از تطبیق با منابع کامل PDF/گزارش رسمی ثبت و تحلیل حساسیت می‌شوند.

---

## ۹. جدول ممیزی بستار ریاضی و فیزیکی (Closure Audit Table — Red Line #3)

| دسته (Category) | فهرست متغیرها / معادلات | تعداد |
| :--- | :--- | :---: |
| **متغیرهای دیفرانسیلی حالت** | $T_d(x),\; \omega_d(x),\; P_d(x),\; T_w(x),\; \omega_w(x),\; P_w(x)$ | ۶ |
| **متغیرهای جبری موضعی** | $T_{film}(x),\; \omega_{sat}(T_{film}),\; \dot{m}'_{evap}(x),\; \dot{q}'_d(x),\; \dot{q}'_{sens,w}(x)$ | ۵ |
| **معادلات دیفرانسیل مستقل (ODE)** | Eq. (11) (۲ عدد)، Eq. (15)، Eq. (16)، Eq. (21) (۲ عدد) | ۶ |
| **معادلات جبری مستقل** | Eq. (8)، Eq. (10)، Eq. (12) (۲ عدد با تعریف شار تبخیر و $h_m$)، Eq. (13) | ۵ |
| **شرایط مرزی دوسویه ($x=0, L$)** | Eq. (17) در $x=0$ (۳ عدد) + Eq. (18) در $x=L$ (۳ عدد) | ۶ |
| **درجه آزادی سیستم (DOF)** | $(6 + 5) - (6 + 5) = 0$ و ۶ شرط مرزی برای ۶ ODE مرتبه اول | **$\mathbf{0}$ (بستار کامل)** |

---

## ۱۰. جدول ۴ بنچمارک اعتبارسنجی قفل‌شده با ضریب تقارن دیواره ($N_{sides}$)

| بنچمارک | مرجع دارای DOI | $\mathbf{N_{sides}}$ | محیط انتقال $P_w$ | کاربرد اعتبارسنجی |
| :--- | :--- | :---: | :---: | :--- |
| **1** | [Riangvilaikul & Kumar (2010)](https://doi.org/10.1016/j.enbuild.2009.10.034) | **1** | $W$ | سلول آزمایشگاهی تک‌جفت عایق (۴ اقلیم مرجع) |
| **2** | [Lin et al. (2016)](https://doi.org/10.1016/j.enconman.2015.11.059) & [Pakari & Ghani (2019)](https://doi.org/10.1016/j.ijrefrig.2019.01.013) | **2** | $2W$ | استک چندکاناله و اعتبارسنجی پروفیل 1D در برابر 3D |
| **3** | [Xu et al. (2017)](https://doi.org/10.1016/j.apenergy.2017.06.095) & [Moshari & Heidarinejad (2017)](https://doi.org/10.1016/j.enbuild.2017.05.080) | **2** | $2W$ | عملکرد بالا و افت فشار کانال‌های مبدل |
| **4** | [Wang et al. (2019)](https://doi.org/10.1016/j.energy.2019.01.099) | **2** | $2W$ | مقایسهٔ قانون دوم پس از دسترسی به معادلات کامل |

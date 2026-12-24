# استخراج تحلیلی شرایط بهینگی کاروش–کون–تاکر (KKT) و قوانین مقیاس‌بندی مجانبی (فاز ۲ — نسخه ممیزی و اصلاح‌شده `v2.1`)
# Analytical Karush–Kuhn–Tucker (KKT) Optimality Conditions & Asymptotic Scaling Laws (Audited `v2.1`)

> **پیوند بالادستی:** [`archive/PHASE2_PLAN.md`](archive/PHASE2_PLAN.md) (`v4`)، [`PHASE2_MATHEMATICAL_MODEL.md`](PHASE2_MATHEMATICAL_MODEL.md)، [`data/phase2_eq_refs.md`](data/phase2_eq_refs.md)، و [`data/linearization_audit.md`](data/linearization_audit.md).
> **هدف:** استخراج دقیق و شفاف شرایط بهینگی KKT روی مدل خطی‌شده بلوک-مثلثی بدون معادله مشخصه درجه سوم، تعریف صریح اثربخشی نقطه شبنم بازیافتی $\varepsilon_{dp}(C^*, N)$، رفع تکینگی برداشتنی در $C^* = 1$، انتگرال دقیق اونسگر–بیژن، طبقه‌بندی کامل ۶ رژیم فعال KKT همراه با LICQ/SOSC، و تفکیک صادقانه **سطح ۱ (KKT نیمه‌تحلیلی دقیق)** از **سطح ۲ (قوانین مقیاس‌بندی مجانبی فرم بسته با $\mathrm{Be}_{th}^* = 1/2$)**.

---

## ۱. بسته‌بندی مبدل فشرده و مقیاس‌بندی صحیح آرام (Compact Heat Exchanger Packaging & Scaling)

برای مقایسهٔ جدید، چگالی هوای خشک در دمای واقعی ورودی برای دبی جرمی و تمام جمله‌های وابسته به آن استفاده می‌شود. چگالی هوای مرطوب و گرانروی در ورودی برای قید رینولدز و خواص انتقال در دمای مرجع برای رسانش و افت فشار مدل ساده به کار می‌روند. رکوردهای بایگانی‌شده قرارداد قبلی دمای مرجع را دارند.

مطابق [Shah & Sekulić (2003)](https://doi.org/10.1002/9780470172605) و [Bejan (1996)](https://doi.org/10.1063/1.362674)، بهینه‌سازی روی **سطح پیشانی کل ثابت** $A_f = W H_{stack} = \text{const}$ و **سقف حجم هسته** $V_{core} = A_f L \le V_{max}$ (معادل $L \le L_{max} = V_{max}/A_f$) قفل می‌شود. متغیرهای تصمیم عبارت‌اند از $\mathbf{x} = (H, L, r, u_f)$:

$$\text{Eq. (K1)}: \quad N_{ch}(H) = \frac{H_{stack}}{2(H + t_w)}, \qquad \sigma(H) = \frac{H}{H + t_w}, \qquad A_{c,d}(H) = \frac{A_f}{2}\sigma(H), \qquad A_s(H, L) = \frac{A_f L}{H + t_w}$$
$$\text{Eq. (K2)}: \quad u_f \equiv \frac{\dot{m}_{da,in}}{\rho_{da} A_f} = \frac{1}{2}\sigma(H) u_{in} \implies u_{in} = \frac{2 u_f (H + t_w)}{H} \qquad [\mathrm{m/s}]$$

### توان‌های مقیاس‌بندی دقیق در جریان آرام توسعه‌یافته ($D_h = 2H$، ضریب اصطکاک فانینگ $f_F\mathrm{Re} = 24$ معادل دارسی $f_D\mathrm{Re} = 96$):
با [Muzychka & Yovanovich (2009)](https://doi.org/10.1115/1.4000377) و [(2004)](https://doi.org/10.1115/1.1643752)، ضریب انتقال حرارت $h_d = \frac{\mathrm{Nu}_{fd} k_{air}}{2H} \propto H^{-1}$ و مقاومت کلی $U_d = \left(\frac{1}{h_d} + R''_{cond}\right)^{-1}$ است:

$$\text{Eq. (K3)}: \quad \mathrm{NTU}_d(H, L, u_f) = \frac{U_d A_s}{\dot{m}_{da,in} c_{p,ma}} = \frac{U_d(H)\, L}{\rho_{da} c_{p,ma}\, u_f (H + t_w)} \xrightarrow{R''_{cond}\ll h_d^{-1},\; t_w\ll H} \frac{\mathrm{Nu}_{fd} k_{air}}{2\rho_{da} c_{p,ma}}\cdot \frac{L}{u_f H^2}$$

در جریان پوازوی آرام بین صفحات موازی ($D_h = 2H$ و $(f_F\mathrm{Re})_{fd} = 24$ منطبق بر `Eq. (21)` در [`PHASE2_MATHEMATICAL_MODEL.md`](PHASE2_MATHEMATICAL_MODEL.md))، افت فشار کانال خشک برابر است با:

$$\Delta P_d = \frac{2\,(f_F\mathrm{Re})\,\mu L}{D_h^2}\,u_{in} = \frac{12\,\mu L}{H^2}\,u_{in} = \frac{24\,\mu u_f L (H + t_w)}{H^3} \qquad [\mathrm{Pa}]$$

برای کانال‌های خشک و مرطوب هم‌هندسه با خواص ثابت، $u_w = r\,u_{in}$ و در جریان آرام $\Delta P_w = r\,\Delta P_d$ است. بنابراین **باید افت فشار شاخه بحرانی (قید فن)** از **توان هیدرولیکی وزندار دبی (تلفات اصطکاکی)** تفکیک شود:

$$\text{Eq. (K4a)}: \quad \Delta P_{branch,w}(H, L, r, u_f) = \Delta P_d + \Delta P_w = \frac{24\,\mu u_f L (H + t_w)}{H^3}\,(1 + r) \xrightarrow{t_w \ll H} \frac{24\,\mu u_f L}{H^2}\,(1 + r) \qquad [\mathrm{Pa}]$$

$$\text{Eq. (K4b)}: \quad \dot{W}_{hyd,fric}(H, L, r, u_f) = \dot{V}_d \Delta P_d + \dot{V}_w \Delta P_w = \dot{V}_d \Delta P_d\,(1 + r^2) = \frac{24\,\mu A_f u_f^2 L (H + t_w)}{H^3}\,(1 + r^2) \xrightarrow{t_w \ll H} \frac{24\,\mu A_f u_f^2 L}{H^2}\,(1 + r^2) \qquad [\mathrm{W}]$$

> *(تأکید کلیدی ممیزی `v2.1`: در بسته‌بندی سطح پیشانی ثابت $A_f$ و سرعت پیشانی ثابت $u_f$، سرعت کانال در حد $t_w \ll H$ برابر $u_{in} \to 2 u_f$ و مستقل از $H$ است؛ بنابراین هم $\Delta P_{branch,w}$ و هم $\dot{W}_{hyd,fric}$ (و در نتیجه $\dot{S}_{gen,\Delta P}^*$) در حد دیواره نازک با توان **$H^{-2}$** مقیاس می‌شوند، نه $H^{-3}$. همچنین در جریان آرام، عامل نسبت انشعاب در افت فشار شاخه $(1+r)$ و در توان هیدرولیکی $(1+r^2)$ است. در حلگر غیرخطی فاز ۳، $f_{app}\mathrm{Re}$ و افت‌های موضعی مجزا برای هر کانال محاسبه می‌شوند.)*

$$\text{Eq. (K5)}: \quad \mathrm{Re}_{D_h}(H, u_f) = \frac{\rho_{in} u_{in} (2H)}{\mu_{in}} = \frac{4\rho_{in} u_f (H + t_w)}{\mu_{in}} \le 2300 \qquad [\mathrm{-}]$$
$$\text{Eq. (K6)}: \quad \dot{Q}_{cool}(H, L, r, u_f) = (1 - r)\rho_{da} A_f u_f c_{p,ma} \Delta T_{dp}\,\varepsilon_{dp}(C^*, N) \ge \dot{Q}_{req} \qquad [\mathrm{W}]$$

**چرا ۳ بسته‌بندی دیگر رد شدند؟** (۱) *تک‌کانال با دبی متغیر*: کاهش دبی به‌جای بهبود هندسه قید را ارضا می‌کند. (۲) *$N_{ch}$ آزاد بدون $V_{max}$*: تکینگی منحط $(L\to 0, u_{in}\to 0, N_{ch}\to\infty)$ با $\dot{S}_{gen,\Delta P}\to 0$. (۳) *$B_{eff} = N_{ch}W$ ثابت مصنوعی*: ارتفاع کل استک با $H$ تغییر می‌کند.

---

## ۲. خطی‌سازی اشباع، کاهش بلوک-مثلثی و اثربخشی بازیافتی $\varepsilon_{dp}$ ($\mathrm{Le}_f = 1$)
## 2. Linearization, Block-Triangular ODE Reduction & Regenerative Dew-Point Effectiveness

### ۲.۱. خلاصه عددی ممیزی خطی‌سازی ([`data/linearization_audit.md`](data/linearization_audit.md) — Buck 1981 [`10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2`](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2))

$$\text{Eq. (K7)}: \quad \omega_{sat}(T_{film}) \approx \alpha_\omega + \beta_\omega T_{film}, \qquad T_{dp,lin} \equiv \frac{\omega_{in} - \alpha_\omega}{\beta_\omega}, \qquad \Delta T_{dp} \equiv T_{in} - T_{dp,lin}$$

| اقلیم / پنجره | بازه $[T_{min}, T_{max}]\;({}^\circ\mathrm{C})$ | $R^2$ | Max Abs Error $(\mathrm{g/kg})$ | وضعیت ایمنی برون‌یابی |
| :--- | :---: | :---: | :---: | :--- |
| پنجره ثابت `[5, 25]` / `[10, 30]` / `[15, 35]` | — | `0.9778–0.9797` | `1.54–2.60` | از دست رفتن بخشی از اقلیم گرم و خشک |
| پنجره ثابت عریض `[5, 45]` | `[5.0, 45.0]` | `0.9257` | `12.34` | خطای نسبی ۱۵۱٪ (غیرقابل‌قبول برای KKT) |
| **Hot-Dry** ($45^\circ\mathrm{C}, 6.9\,\mathrm{g/kg}$) | `[8.5, 33.4]` | **`0.9681`** | `3.39` | تطبیقی ایمن (*خطای بهینه‌سازی در فاز ۳ با BVP غیرخطی سنجیده می‌شود*) |
| **Moderate-Dry** ($35^\circ\mathrm{C}, 11.2\,\mathrm{g/kg}$) | `[15.8, 28.5]` | **`0.9915`** | `0.86` | تطبیقی ایمن |
| **Humid** ($34^\circ\mathrm{C}, 19.0\,\mathrm{g/kg}$) | `[24.1, 30.3]` | **`0.9980`** | `0.26` | تطبیقی ایمن (*`T_wb+10 = 36.6 > T_in` ناایمن!*) |
| **Cool-Dry** ($25^\circ\mathrm{C}, 6.9\,\mathrm{g/kg}$) | `[8.5, 20.2]` | **`0.9922`** | `0.48` | تطبیقی ایمن (*`T_wb+10 = 25.3 > T_in` ناایمن!*) |

*(ضرایب $(\alpha_\omega, \beta_\omega)$ اکیداً تابعی از اقلیم ورودی $(T_{in}, \mathrm{RH}_{in})$ هستند و نسبت به متغیرهای تصمیم $(H, L, r, u_f)$ ثابت‌اند.)*

### ۲.۲. تبدیل متغیر، ساختار بلوک-مثلثی و شرط مرزی بازیافتی
با تقریب $\mathrm{Le}_f = \frac{h_w}{c_{p,ma} h_m} = 1$ ([Kloppers & Kröger, 2005](https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004)) و تعریف آنتالپی خطی‌شده کانال مرطوب $i_w = c_{p,ma} T_w + h_{fg,0}\omega_w$، آنتالپی اشباع فیلم $i_{sat}(T_{film}) = i_0 + c_{sat} T_{film}$ با $i_0 = h_{fg,0}\alpha_\omega$ و $c_{sat} \equiv c_{p,ma} + h_{fg,0}\beta_\omega$، ضرایب اقلیمی $\psi_{sens} \equiv c_{p,ma}/c_{sat}$ و $\psi_{diff} \equiv 1 - \psi_{sens} = h_{fg,0}\beta_\omega / c_{sat}$، و دمای معادل اشباع جریان مرطوب $\theta_w(x) \equiv (i_w(x) - i_0)/c_{sat} = \psi_{sens} T_w(x) + \psi_{diff} T_{dp,w}(x)$:

با حفظ کامل مقاومت رسانشی $R''_{cond} = \frac{t_w}{k_w} + \frac{\delta_f}{k_l}$ داخل $U_d = (1/h_d + R''_{cond})^{-1}$ و حذف جبری $T_{film}$ از موازنه انرژی فصل مشترک، دستگاه ۳ معادله ODE در پایه $(T_d, \theta_w, T_w)$ به شکل **بلوک-مثلثی** زیر کاهش می‌یابد:

$$\text{Eq. (K8)}: \quad \frac{d}{dx}\begin{bmatrix} T_d \\ \theta_w \\ T_w \end{bmatrix} = \begin{bmatrix} -\frac{C^* N}{L} & \frac{C^* N}{L} & 0 \\ -\frac{N}{L} & \frac{N}{L} & 0 \\ a_{31} & a_{32} & a_{33} \end{bmatrix}\begin{bmatrix} T_d \\ \theta_w \\ T_w \end{bmatrix} + \begin{bmatrix} 0 \\ 0 \\ b_3 \end{bmatrix}$$

که در آن بلوک ۲×۲ بالا $(T_d, \theta_w)$ کاملاً از $T_w$ جدا (decoupled) است و دارای ضریب انتقال مؤثر $U_{eff} = \left(\frac{1}{U_d} + \frac{c_{p,ma}}{h_w c_{sat}}\right)^{-1}$ و سه مقدار ویژه زیر است:

$$\text{Eq. (K9)}: \quad \lambda_0 = 0, \qquad \lambda_1 = \frac{N}{L}(1 - C^*), \qquad \lambda_2 = a_{33} = \frac{\mathrm{NTU}_{wet}}{L}$$

که در آن **عدد واحدهای انتقال مؤثر (مرجع‌گذاری‌شده روی کانال مرطوب $C_w^* = \dot{m}_{da,w} c_{sat}$)** و **نسبت ظرفیت گرمایی مؤثر** عبارت‌اند از:

$$\text{Eq. (K10)}: \quad N \equiv \mathrm{NTU}^* = \frac{U_{eff}(H)\, A_s(H, L)}{\dot{m}_{da,w}\, c_{sat}} = \frac{U_{eff}(H)\, L}{r\,\rho_{da} c_{sat}\, u_f (H + t_w)}, \qquad C^* = \frac{\dot{m}_{da,w}\, c_{sat}}{\dot{m}_{da,in}\, c_{p,ma}} = r\,\frac{c_{sat}}{c_{p,ma}}$$

**اثربخشی مرجع‌گذاری‌شده روی جریان مرطوب** (Wet-Stream-Referenced Counterflow Effectiveness — نه اثربخشی مرسوم $C_{min}$):

$$\text{Eq. (K11a)}: \quad \varepsilon(C^*, N) \equiv \frac{\theta_w(0) - \theta_w(L)}{T_d(0) - \theta_w(L)} = \frac{1 - e^{-(1-C^*)N}}{1 - C^* e^{-(1-C^*)N}} = \begin{cases} \frac{1 - e^{-(1-C^*)N}}{1 - C^* e^{-(1-C^*)N}} & C^* < 1 \\[4pt] \frac{N}{1+N} & C^* = 1 \\[4pt] \frac{1 - e^{-(C^*-1)N}}{C^* - e^{-(C^*-1)N}} & C^* > 1 \end{cases}$$

*(فرم سوم برای $C^* > 1$ از سرریز نمایی در $N$های بزرگ جلوگیری می‌کند و از نظر جبری با فرم اول هم‌ارز است؛ در تمام دامنه $C^* > 0$ پیوسته و تحلیلی بوده و در $C^* > 1$ به $1/C^*$ میل می‌کند.)*

**اعمال صریح شرط مرزی بازیافتی چرخه M-Cycle در $x = L$:**
چون در $x=L$ داریم $T_w(L) = T_d(L)$ و $\omega_w(L) = \omega_{in}$، لذا $\theta_w(L) = \psi_{sens} T_d(L) + \psi_{diff} T_{dp,lin}$ و اختلاف پتانسیل محرک در انتهای بازیافتی برابر $\Delta(L) \equiv T_d(L) - \theta_w(L) = \psi_{diff}\big(T_d(L) - T_{dp,lin}\big)$ می‌شود. از انتگرال‌گیری بلوک ۲×۲ داریم $T_{in} - T_d(L) = \frac{C^*\varepsilon}{1 - C^*\varepsilon}\Delta(L)$؛ با حل برای **اثربخشی نقطه شبنم بازیافتی** $\varepsilon_{dp}$:

$$\text{Eq. (K11b)}: \quad \varepsilon_{dp}(C^*, N) \equiv \frac{T_{in} - T_d(L)}{T_{in} - T_{dp,lin}} = \frac{\psi_{diff}\, C^*\,\varepsilon(C^*, N)}{1 - \psi_{sens}\, C^*\,\varepsilon(C^*, N)} \in [0, 1]$$

- **بررسی حدود فیزیکی `Eq. (K11b)`:** (۱) در $N\to 0$: $\varepsilon_{dp} \to 0$. (۲) در $C^* = 1$: $\varepsilon_{dp}(1, N) = \frac{\psi_{diff} N}{1 + \psi_{diff} N} \xrightarrow{N\to\infty} 1$. (۳) در $C^* > 1$ و $N\to\infty$: $C^*\varepsilon \to 1 \implies \varepsilon_{dp} \to \frac{\psi_{diff}}{1-\psi_{sens}} = 1$. (۴) در $C^* < 1$ و $N\to\infty$: $\varepsilon \to 1 \implies \varepsilon_{dp} \to \frac{\psi_{diff} C^*}{1 - \psi_{sens} C^*} < 1$ (سقف ترمودینامیکی ناشی از کمبود دبی کانال مرطوب).

---

## ۳. رفع تکینگی برداشتنی در $C^* = 1$ (حد هوپیتال و بسط تیلور مرتبه سوم)
## 3. Removable Singularity Handling at $C^* = 1$

با تعریف $\delta \equiv 1 - C^*$ و $N \equiv \mathrm{NTU}^*$:

$$\text{Eq. (K12)}: \quad \lim_{\delta \to 0} \varepsilon(1 - \delta, N) = \frac{N}{1 + N}, \qquad \lim_{\delta \to 0} \varepsilon_{dp}(1 - \delta, N) = \frac{\psi_{diff} N}{1 + \psi_{diff} N}$$

برای تضمین پیوستگی $C^1$ و خطای `< 1e-10` در هر سه کمیت $(\varepsilon, \partial\varepsilon/\partial N, \partial\varepsilon/\partial C^*)$ (و به‌تبع آن روی $\varepsilon_{dp}$ و مشتقاتش) در ناحیه $|\delta| < 5\times 10^{-4}$، بسط تیلور مرتبه سوم دقیق حول $\delta = 0$ به کار می‌رود:

$$\text{Eq. (K13)}: \quad \varepsilon(1-\delta, N) = \frac{N}{1+N} + \frac{N^2}{2(1+N)^2}\,\delta + \frac{N^3(2-N)}{12(1+N)^3}\,\delta^2 - \frac{N^4(2N-1)}{24(1+N)^4}\,\delta^3 + \mathcal{O}(\delta^4)$$
$$\text{Eq. (K14)}: \quad \frac{\partial \varepsilon}{\partial N} = \frac{1}{(1+N)^2} + \frac{N}{(1+N)^3}\,\delta + \frac{N^2(6 - 4N - N^2)}{12(1+N)^4}\,\delta^2 - \frac{N^3(N^2 + 5N - 2)}{12(1+N)^5}\,\delta^3 + \mathcal{O}(\delta^4)$$
$$\text{Eq. (K15)}: \quad \frac{\partial \varepsilon}{\partial C^*} = -\frac{N^2}{2(1+N)^2} - \frac{N^3(2-N)}{6(1+N)^3}\,\delta + \frac{N^4(2N-1)}{8(1+N)^4}\,\delta^2 + \mathcal{O}(\delta^3)$$

مشتقات $\varepsilon_{dp}$ نیز از قاعده زنجیره‌ای روی $u \equiv C^*\varepsilon$ به‌دست می‌آیند:
$$\frac{\partial \varepsilon_{dp}}{\partial u} = \frac{\psi_{diff}}{(1 - \psi_{sens} u)^2}, \qquad \frac{\partial \varepsilon_{dp}}{\partial N} = \frac{\psi_{diff} C^*}{(1 - \psi_{sens} C^*\varepsilon)^2}\frac{\partial \varepsilon}{\partial N}, \qquad \frac{\partial \varepsilon_{dp}}{\partial C^*} = \frac{\psi_{diff}}{(1 - \psi_{sens} C^*\varepsilon)^2}\left(\varepsilon + C^*\frac{\partial \varepsilon}{\partial C^*}\right)$$

---

## ۴. انتگرال بسته دقیق اونسگر–بیژن و گرادیان‌های تحلیلی
## 4. Exact Closed-Form Onsager–Bejan Entropy Integral & Analytical Gradients

مطابق [Bejan (1996)](https://doi.org/10.1063/1.362674)، در تقریب اونسگر–بیژن حول $(T_{ref}, \bar{\omega}_{ref})$ با اتحاد کلازیوس–کلاپیرون $\frac{R_v}{\bar{\omega}_{ref}} \approx \frac{h_{fg,0}}{\beta_\omega T_{ref}^2}$ و اتحاد جبری مجموع مربعات وزندار روی $\theta_w = \psi_{sens} T_w + \psi_{diff} T_{dp,w}$:

$$\text{Eq. (K16a)}: \quad \dot{S}'_{gen,\Delta T}(x) + \dot{S}'_{gen,\Delta \omega}(x) \approx \underbrace{\frac{U_{eff} P_w}{T_{ref}^2}\,\Delta(x)^2}_{\text{انتقال جفت‌شده خشک–مرطوب روی بلوک }(T_d,\theta_w)} + \underbrace{\frac{h_w P_w c_{sat}}{c_{p,ma} T_{ref}^2}\,\psi_{sens}\psi_{diff}\big(T_w(x) - T_{dp,w}(x)\big)^2}_{\text{مد فرعی آرامش زیر-اشباع کانال مرطوب }(\lambda_2)}$$

که در آن $\Delta(x) = T_d(x) - \theta_w(x) = \Delta(L)\,e^{-\frac{(1-C^*)N}{L}(L-x)}$ و $\Delta(L) = \psi_{diff}(1 - \varepsilon_{dp})\Delta T_{dp} = \frac{\psi_{diff}(1 - C^*\varepsilon)}{1 - \psi_{sens} C^*\varepsilon}\Delta T_{dp}$ است. با انتگرال‌گیری تحلیلی دقیق جمله اصلی انتقال روی $[0, L]$ (در بلوک $(T_d, \theta_w)$؛ مد فرعی $\lambda_2$ در $N\gg 1$ با آهنگ $\mathcal{O}(1/N^2)$ محو می‌شود):

$$\text{Eq. (K17)}: \quad \dot{S}_{gen,trans}^*(\mathbf{x}) = \int_0^L \frac{U_{eff} P_w}{T_{ref}^2}\,\Delta(x)^2\,dx = \dot{m}_{da,in} c_{p,ma}\left(\frac{\Delta T_{dp}}{T_{ref}}\right)^2 \cdot \underbrace{\frac{\psi_{diff}^2\, C^*\,\varepsilon\big[2 - (1 + C^*)\varepsilon\big]}{2\big(1 - \psi_{sens}\, C^*\,\varepsilon\big)^2}}_{\Phi_{tr}(C^*,\, N)}$$

و تولید آنتروپی اصطکاکی مستقیماً از توان هیدرولیکی `Eq. (K4b)` به‌دست می‌آید:

$$\text{Eq. (K16b)}: \quad \dot{S}_{gen,\Delta P}^*(\mathbf{x}) = \frac{\dot{W}_{hyd,fric}(\mathbf{x})}{T_{ref}} = K_P\,u_f^2 L\,\frac{H + t_w}{H^3}\,(1 + r^2), \qquad K_P \equiv \frac{24\,\mu A_f}{T_{ref}}$$

> **ویژگی‌های ریاضی و فیزیکی کلیدی `Eq. (K17)` (بررسی‌شده عددی تا `< 1e-13`):**
> - برای تمام $C^* > 0, N > 0$ اکیداً مثبت است ($\Phi_{tr} > 0$).
> - در نقطه تعادل ظرفیت گرمایی $C^* = 1$: $\Phi_{tr}(1, N) = \frac{\psi_{diff}^2 N}{(1 + \psi_{diff} N)^2}$ که برای $N \gg 1$ دقیقاً به $\frac{1}{N} \propto H^{+2}$ میل می‌کند.
> - در خارج از تعادل ($C^* \ne 1$) و در حد $N \to \infty$: $\Phi_{tr}$ به کف مثبت برگشت‌ناپذیری عدم تعادل ظرفیت گرمایی میل می‌کند ($\frac{\psi_{diff}^2 C^*(1-C^*)}{2(1-\psi_{sens}C^*)^2}$ برای $C^*<1$ و $\frac{C^*-1}{2C^*}$ برای $C^*>1$).
> - خطای نسبی تقریب اونسگر در برابر ترم لگاریتمی دقیق $R_v\ln(p_{v,sat}/p_{v,w})$ روی ۴ اقلیم بنچمارک ([`data/phase2_spotcheck_report.md`](data/phase2_spotcheck_report.md)): **Hot-Dry:** `0.63%` | **Cool-Dry:** `0.95%` | **Moderate-Dry:** `1.90%` | **Humid:** `3.43%`.

**قانون زنجیره‌ای گرادیان تحلیلی** برای $x_j \in \{H, L, r, u_f\}$ با تعریف $K_{tr} \equiv \rho_{da} A_f c_{p,ma} (\Delta T_{dp}/T_{ref})^2$:

$$\text{Eq. (K18)}: \quad \frac{\partial \dot{S}_{gen,total}^*}{\partial x_j} = K_{tr} u_f \left(\frac{\partial \Phi_{tr}}{\partial \varepsilon}\left[\frac{\partial \varepsilon}{\partial C^*}\frac{\partial C^*}{\partial x_j} + \frac{\partial \varepsilon}{\partial N}\frac{\partial N}{\partial x_j}\right] + \left.\frac{\partial \Phi_{tr}}{\partial C^*}\right|_{\varepsilon}\frac{\partial C^*}{\partial x_j}\right) + K_{tr}\Phi_{tr}\frac{\partial u_f}{\partial x_j} + \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial x_j}$$

که در آن با $D \equiv 1 - \psi_{sens} C^*\varepsilon$:
- $\frac{\partial \Phi_{tr}}{\partial \varepsilon} = \frac{\psi_{diff}^2 C^* \big[1 - (1 + C^* - \psi_{sens} C^*)\varepsilon\big]}{D^3} = \frac{\psi_{diff}^2 C^*\big[1 - (1 + \psi_{diff} C^*)\varepsilon\big]}{D^3}$
- $\left.\frac{\partial \Phi_{tr}}{\partial C^*}\right|_{\varepsilon} = \frac{\psi_{diff}^2\,\varepsilon\big[(2 - \varepsilon) - C^*\varepsilon(2\psi_{diff} + \psi_{sens}\varepsilon)\big]}{2 D^3}$
- مشتقات جزئی هندسی/جریانی: $\frac{\partial C^*}{\partial r} = \frac{c_{sat}}{c_{p,ma}}$، $\frac{\partial N}{\partial L} = \frac{N}{L}$، $\frac{\partial N}{\partial r} = -\frac{N}{r}$، $\frac{\partial N}{\partial u_f} = -\frac{N}{u_f}$، و $\frac{\partial N}{\partial H} = N\left(\frac{1}{U_{eff}}\frac{dU_{eff}}{dH} - \frac{1}{H+t_w}\right)$ با $\frac{dU_{eff}}{dH} = -\frac{U_{eff}^2}{H}\left(\frac{1}{h_d} + \frac{c_{p,ma}}{h_w c_{sat}}\right)$.
- مشتقات اصطکاکی (`Eq. K16b`):
  $$\frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial H} = -K_P u_f^2 L (1+r^2)\frac{2H + 3t_w}{H^4}, \quad \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial L} = \frac{\dot{S}_{gen,\Delta P}^*}{L}, \quad \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial r} = \frac{2r}{1+r^2}\dot{S}_{gen,\Delta P}^*, \quad \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial u_f} = \frac{2\dot{S}_{gen,\Delta P}^*}{u_f}$$

---

## ۵. قضیه ۱ — شرایط بهینگی KKT، کفایت مرتبه دوم و طبقه‌بندی کامل ۶ رژیم
## 5. Theorem 1 — KKT Necessary & Sufficient Conditions and Complete 6-Regime Classification

$$\text{Eq. (K19)}: \quad \min_{\mathbf{x}=(H,L,r,u_f)} \dot{S}_{gen,total}^*(\mathbf{x}) \quad \text{s.t.}\quad \begin{cases} g_Q(\mathbf{x}) = \dot{Q}_{req} - \dot{Q}_{cool}(\mathbf{x}) \le 0 & (\lambda_Q \ge 0)\\ g_L(\mathbf{x}) = L - L_{max} \le 0 & (\mu_L \ge 0)\\ g_P(\mathbf{x}) = \Delta P_{branch,w}(\mathbf{x}) - \Delta P_{max} \le 0 & (\mu_P \ge 0)\\ g_{\mathrm{Re}}(\mathbf{x}) = \mathrm{Re}_{D_h}(\mathbf{x}) - 2300 \le 0 & (\mu_{\mathrm{Re}} \ge 0)\\ \text{Box bounds: } H \ge H_{min},\; r_{min} \le r \le r_{max},\; u_f > 0,\; L > 0 & (\boldsymbol{\nu} \ge 0) \end{cases}$$

### ۵.۱. شرایط لازم (KKT)، قیدصلاحیت (LICQ) و شرایط کافی مرتبه دوم (SOSC)
1. **شرایط لازم مرتبه اول (تحت LICQ):** اگر در نقطه شدنی $\mathbf{x}^*$ گرادیان‌های قیدهای فعال $\left\{\nabla g_i(\mathbf{x}^*)\right\}_{i \in \mathcal{A}(\mathbf{x}^*)}$ مستقل خطی باشند (**LICQ**)، آنگاه ضرایب لاگرانژ نامنفی $(\lambda_Q, \mu_L, \mu_P, \mu_{\mathrm{Re}}, \boldsymbol{\nu}) \ge 0$ وجود دارند به‌طوری‌که $\nabla_{\mathbf{x}}\mathcal{L}(\mathbf{x}^*) = \mathbf{0}$ و شرط مکمل اسلک برقرار باشد.
2. **فعال‌بودن اجباری قید ظرفیت برودتی ($g_Q = 0$ برای $\dot{Q}_{req} > 0$):** چون برای هر $(H, L, r)$ ثابت، کاهش $u_f \to 0^+$ به‌طور هم‌زمان $\dot{S}_{gen,trans}^* \to 0$ و $\dot{S}_{gen,\Delta P}^* \to 0$ را کاهش می‌دهد، هیچ نقطه بهینه داخلی با $g_Q(\mathbf{x}^*) < 0$ (یعنی $\lambda_Q = 0$) نمی‌تواند وجود داشته باشد؛ لذا برای $\dot{Q}_{req} > 0$ همواره $g_Q(\mathbf{x}^*) = 0$ و $\lambda_Q > 0$ است.
3. **شرایط کافی مرتبه دوم (SOSC) و عدم تحدب سراسری:** چون تابع هدف $\dot{S}_{gen,total}^*(\mathbf{x})$ و قید $\dot{Q}_{cool}(\mathbf{x})$ در فضای چهاربعدی $(H, L, r, u_f)$ محدب سراسری نیستند، شرایط KKT صرفاً **شرط لازم** برای بهینگی موضعی است و اثبات بهینگی سراسری محسوب نمی‌شود. برای تأیید بهینگی موضعی اکید در هر نقطه KKT باید **SOSC** بررسی شود:
   $$\mathbf{d}^T \nabla_{\mathbf{x}\mathbf{x}}^2 \mathcal{L}(\mathbf{x}^*)\,\mathbf{d} > 0 \qquad \forall\,\mathbf{d} \ne \mathbf{0} \text{ در مخروط بحرانی } \mathcal{C}(\mathbf{x}^*)$$
   در فاز ۳، بهینگی سراسری با حل چندآغازی (Multi-Start) و بررسی ماتریس هسین لاگرانژی روی زیرفضای مماس قیدهای فعال تأیید خواهد شد.

### ۵.۲. طبقه‌بندی کامل ۶ رژیم مجموعه فعال (Complete Active-Set Classification)
| رژیم KKT | قیدهای فعال ($g_i = 0$) | ضرایب لاگرانژ مثبت | تفسیر فیزیکی و امکان‌پذیری |
| :--- | :--- | :---: | :--- |
| **رژیم I (داخلی آزاد با طول ثابت $L=L_0$)** | فقط $g_Q = 0$ (روی زیرفضای سه‌بعدی $(H, r, u_f)$) | $\lambda_Q > 0$ | موازنه ناب ترموهیدرولیک بین آنتروپی انتقال و اصطکاک در طول هسته مفروض $L_0$ |
| **رژیم II (محدود به فن)** | $g_Q = 0,\; g_P = 0$ (به‌تنهایی یا با $g_L$) | $\lambda_Q, \mu_P > 0$ | سقف افت فشار شاخه $\Delta P_{branch,w} = \Delta P_{max}$ مانع کوچک‌تر شدن $H$ می‌شود |
| **رژیم III (محدود به گذار آرام)** | $g_Q = 0,\; g_{\mathrm{Re}} = 0$ | $\lambda_Q, \mu_{\mathrm{Re}} > 0$ | مرز $\mathrm{Re}_{D_h} = 2300$ مانع افزایش بیشتر $u_f(H+t_w)$ می‌شود |
| **رژیم IV (گوشه هم‌زمان فن + آرام)** | $g_Q = 0,\; g_P = 0,\; g_{\mathrm{Re}} = 0$ | $\lambda_Q, \mu_P, \mu_{\mathrm{Re}} > 0$ | تقاطع هم‌زمان $\Delta P_{max}$ و $\mathrm{Re}=2300$؛ تنها زمانی شدنی است که $H^3 = \frac{6\mu\mu_{in} L (1+r)\cdot 2300}{\rho_{in} \Delta P_{max}}$ در بازه مجاز قرار گیرد |
| **رژیم V (محدود به حجم/طول هسته)** | $g_Q = 0,\; g_L = 0$ | $\lambda_Q, \mu_L > 0$ | سقف طول $L = L_{max} = V_{max}/A_f$ فعال می‌شود (معمولاً در بارهای برودتی بالا یا بدون قید فشار) |
| **رژیم VI (محدود به کران‌های جعبه‌ای)** | $g_Q = 0$ + کران $H_{min}/H_{max}$ یا $r \in \{r_{min}, r_{max}\}$ | $\lambda_Q, \nu_k > 0$ | محدودیت ساختاری فاصله صفحه ($H_{min}, H_{max}$) یا کران‌های عملیاتی $(r, u_f)$ |

> **نکته جبری دقیق درباره رژیم I در فضای ۴بعدی $(H, L, r, u_f)$:** در مدل کامل با دیواره و فیلم دارای مقاومت حرارتی غیرصفر ($t_w > 0$ یا $R''_{cond} > 0$)، اگر قیدهای $g_L, g_P, g_{\mathrm{Re}}$ غیرفعال باشند، شرط ایستایی $\frac{\partial \mathcal{L}}{\partial L} = 0$ مستلزم $\sigma_N = -\dot{S}_{gen,\Delta P}^*$ است که پس از جایگذاری در مشتق $H$ دقیقاً می‌دهد $\frac{\partial \mathcal{L}}{\partial H} = -\frac{\dot{S}_{gen,\Delta P}^*}{H}\left(\frac{R''_{cond}}{R''_{cond} + \alpha_h H} + \frac{2t_w}{H+t_w}\right) < 0$. حتی در حد آرمانی $t_w = R''_{cond} = 0$، لاگرانژین تحت تبدیل مقیاس $(H, L) \mapsto (c H, c^2 L)$ ناورداست و مقدار ویژه هسین کاهش‌یافته دقیقاً صفر می‌شود. بنابراین در مسئله ۴بعدی با $L$ آزاد، نقطه بهینه یا به $L = L_{max}$ (رژیم V) می‌رسد یا به قیدهای هیدرولیکی/جعبه‌ای برخورد می‌کند، و **رژیم I با SOSC اکید ($\lambda_{min} > 0$)** منحصراً متعلق به فرمول‌بندی ۳بعدی طول ثابت ($L = L_0$ مفروض، `fixed_L`) است.

---

## ۶. خروجی دو سطحی KKT و قوانین مقیاس‌بندی مجانبی (Honest Two-Level KKT Output)

- **سطح ۱ — سیستم فراتر / نیمه‌تحلیلی دقیق (`Exact Semi-Analytical Transcendental KKT System`):** حل هم‌زمان دستگاه $\nabla_{\mathbf{x}}\mathcal{L} = 0$ با عبارات نمایی دقیق `Eq. (K11a)–(K11b)` و انتگرال دقیق `Eq. (K17)` (به‌همراه بسط تیلور مرتبه سوم `Eq. (K13)–(K15)` در $|\delta| < 5\times 10^{-4}$)، بدون حذف مقاومت $R''_{cond}$ یا ضخامت $t_w$، روی تمام ۶ رژیم فعال.
- **سطح ۲ — قضیه مجانبی فرم بسته (`Asymptotic Closed-Form Scaling Theorem`):**

> **قضیه شرطی سطح ۲ — محدوده اعتبار $\mathrm{Be}_{th}^* = 0.50$ (Conditional Framing of Level-2 $\mathrm{Be}_{th}^* = 0.50$):**
> مقدار $\mathrm{Be}_{th}^* = \frac{1}{2} = 0.50$ یک **قضیه مجانبی داخلی سطح ۲ (Level-2 Interior Asymptotic Theorem)** است و **تحت ۵ فرض صریح زیر** برقرار می‌شود (و نباید به‌عنوان مقدار ثابت جهانی در حلگر غیرخطی تلقی شود):
> 1. **جریان آرام کاملاً توسعه‌یافته بین صفحات موازی:** $f_F\mathrm{Re} = 24$ و $\mathrm{Nu}_{fd} = 7.54$.
> 2. **دیواره نازک و مقاومت رسانشی ناچیز:** $t_w \ll H$ و $R''_{cond} \ll h_d^{-1}$.
> 3. **حد تعادل ظرفیت گرمایی و NTU بالا:** $C^* = 1$ و $N \gg 1$ (به‌گونه‌ای که $\Phi_{tr}(1, N) \to 1/N \propto H^{+2}$؛ زیرا برای $C^* \ne 1$ جمله انتقال به کف مثبت $\Phi_{tr,\infty}(C^*) > 0$ همگرا می‌شود).
> 4. **منحنی اشباع خطی‌شده و تقریب درجه دوم اونسگر:** $\omega_{sat}(T_{film}) \approx \alpha_\omega + \beta_\omega T_{film}$ و حذف مد فرعی $\lambda_2$.
> 5. **طول هسته ثابت $L$ با غیرفعال بودن قید بار، فشار، رینولدز و کران‌های جعبه‌ای روی $H$:** عدم تداخل $\dot Q_{req}$، $\Delta P_{max}$، $\mathrm{Re}_{max}$ و $H_{min}/H_{max}$.

  تحت این ۵ فرض، دو سهم آنتروپی شکل توانی خالص $\propto H^{\pm 2}$ می‌گیرند:

  $$\dot{S}_{gen,trans}^*\Big|_{C^*=1,\, N\gg 1} \approx \frac{\dot{m}_{da,in} c_{p,ma} \Delta T_{dp}^2}{T_{ref}^2} \cdot \frac{1}{N} = \mathcal{A}\, H^{+2}, \qquad \dot{S}_{gen,\Delta P}^*\Big|_{t_w \ll H} \approx \frac{24\,\mu A_f u_f^2 L (1+r^2)}{T_{ref}} \cdot H^{-2} = \mathcal{B}\, H^{-2}$$

  از شرط ایستایی $\frac{\partial}{\partial H}(\mathcal{A} H^2 + \mathcal{B} H^{-2}) = 2\mathcal{A} H - 2\mathcal{B} H^{-3} = 0$ (با شرط کافی اکید مرتبه دوم $\frac{\partial^2}{\partial H^2} = 2\mathcal{A} + 6\mathcal{B} H^{-4} > 0$):

$$\text{Eq. (K20)}: \quad H^* = \left(\frac{\mathcal{B}}{\mathcal{A}}\right)^{1/4} = \left[\frac{12\,\mu\,\mathrm{Nu}_{fd}\,k_{air}\,L^2\,T_{ref}\,(1 + r^2)}{(1 + \psi_{sens})\,\rho_{da}^2\,c_{p,ma}^2\,\Delta T_{dp}^2}\right]^{1/4} \qquad [\mathrm{m}]$$
$$\text{Eq. (K21)}: \quad \mathrm{Be}_{th}^* = \frac{\dot{S}_{gen,trans}^*}{\dot{S}_{gen,trans}^* + \dot{S}_{gen,\Delta P}^*} = \frac{\mathcal{A}(H^*)^2}{\mathcal{A}(H^*)^2 + \mathcal{B}(H^*)^{-2}} = \frac{1}{1 + 1} = \mathbf{\frac{1}{2} = 0.50}$$
$$\text{Eq. (K22)}: \quad \phi_m^* = \frac{\dot{S}_{gen,\Delta \omega}^*}{\dot{S}_{gen,\Delta T}^* + \dot{S}_{gen,\Delta \omega}^*} \in [0, 1]$$

> **چرا $\mathrm{Be}_{th}^*$ در حلگر غیرخطی BVP به بازه $[0.51, 0.89]$ جابه‌جا می‌شود؟**
> در مدل کامل غیرخطی فاز ۳: (الف) مقاومت محدود دیواره و فیلم آب ($R''_{cond}, t_w$) توان مؤثر $\dot{S}_{gen,trans}$ نسبت به $H$ را از $+2$ به زیر $+2$ کاهش می‌دهد؛ (ب) انحنای نمایی Buck (1981) و ترم لگاریتمی دقیق $R_v \ln(p_{v,sat}/p_{v,w})$ به‌ویژه در اقلیم‌های گرم و خشک بازگشت‌ناپذیری انتقال جرم/حرارت را افزایش می‌دهند؛ (ج) بهینه چندمتغیره $(H, L, r, u_f)$ برای ارضای $\dot{Q}_{req}$ غالباً در $C^* < 1$ ($r < r_{bal}$) قرار می‌گیرد که کف مثبت $\Phi_{tr,\infty}(C^*) > 0$ دارد؛ و (د) فعال‌شدن قیدهای $\Delta P_{max}$، $L_{max}$ یا جبهه پارتو مانع کوچک‌شدن بیشتر $H$ می‌شود. این سه سازوکار به‌طور طبیعی سهم انتقال $\dot{S}_{gen,trans}$ را غالب‌تر کرده و $\mathrm{Be}_{th}^*$ غیرخطی بهینه را به بازه $[0.51, 0.89]$ منتقل می‌کنند.

---

## ۷. پارامترسازی مرجع برای اسکریپت تست نقطه‌ای (`scripts/06_phase2_closure_and_kkt_spotcheck.py`)

- هندسه: $A_f = 0.25\,\mathrm{m^2}$، $H_{stack} = 0.5\,\mathrm{m}$، $W = 0.5\,\mathrm{m}$، $t_w = 1.0\times 10^{-4}\,\mathrm{m}$، $k_w = 0.2\,\mathrm{W/(m\cdot K)}$، $\delta_f = 5.0\times 10^{-5}\,\mathrm{m}$، $k_l = 0.6\,\mathrm{W/(m\cdot K)}$.
- اقلیم مرجع: `Moderate-Dry` ($T_{in} = 35^\circ\mathrm{C}$, $\omega_{in} = 0.0112\,\mathrm{kg/kg}$, $P_0 = 101325\,\mathrm{Pa}$, $T_0 = 298.15\,\mathrm{K}$) + بررسی خطای تقریب اونسگر روی هر ۴ اقلیم `data/linearization_audit.json`.
- نقاط تست: نقطه داخلی $H = 0.005\,\mathrm{m}$, $L = 0.8\,\mathrm{m}$, $r = 0.5$, $u_f = 1.2\,\mathrm{m/s}$؛ نقطه نزدیک به تکینگی $C^* = 1 - 5\times 10^{-5}$؛ و راستی‌آزمایی کوادراتور گوس–لژاندر ۱۶×۶۴ برای `Eq. (K17)` و `Eq. (K11b)` در $C^* < 1, C^* = 1, C^* > 1$.

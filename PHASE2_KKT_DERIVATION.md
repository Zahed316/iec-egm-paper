# استخراج تحلیلی شرایط بهینگی کاروش–کون–تاکر (KKT) و قوانین مقیاس‌بندی مجانبی (فاز ۲ — نسخه قفل‌شده)
# Analytical Karush–Kuhn–Tucker (KKT) Optimality Conditions & Asymptotic Scaling Laws

> **پیوند بالادستی:** [`archive/PHASE2_PLAN.md`](archive/PHASE2_PLAN.md) (`v4`)، [`PHASE2_MATHEMATICAL_MODEL.md`](PHASE2_MATHEMATICAL_MODEL.md)، [`data/phase2_eq_refs.md`](data/phase2_eq_refs.md)، و [`data/linearization_audit.md`](data/linearization_audit.md).
> **هدف:** استخراج دقیق و شفاف شرایط بهینگی KKT روی مدل خطی‌شده بلوک-مثلثی بدون معادله مشخصه درجه سوم، رفع تکینگی برداشتنی در $C^* = 1$، تقریب اونسگر–بیژن، دسته‌بندی کامل ۳ رژیم بهینگی، و تفکیک صادقانه **سطح ۱ (KKT نیمه‌تحلیلی دقیق)** از **سطح ۲ (قوانین مقیاس‌بندی مجانبی فرم بسته)**.

---

## ۱. بسته‌بندی مبدل فشرده و مقیاس‌بندی صحیح آرام (Compact Heat Exchanger Packaging & Scaling)

مطابق [Shah & Sekulić (2003)](https://doi.org/10.1002/9780470172605) و [Bejan (1996)](https://doi.org/10.1063/1.362674)، بهینه‌سازی روی **سطح پیشانی کل ثابت** $A_f = W H_{stack} = \text{const}$ و **سقف حجم هسته** $V_{core} = A_f L \le V_{max}$ (معادل $L \le L_{max} = V_{max}/A_f$) قفل می‌شود. متغیرهای تصمیم عبارت‌اند از $\mathbf{x} = (H, L, r, u_f)$:

$$\text{Eq. (K1)}: \quad N_{ch}(H) = \frac{H_{stack}}{2(H + t_w)}, \qquad \sigma(H) = \frac{H}{H + t_w}, \qquad A_{c,d}(H) = \frac{A_f}{2}\sigma(H), \qquad A_s(H, L) = \frac{A_f L}{H + t_w}$$
$$\text{Eq. (K2)}: \quad u_f \equiv \frac{\dot{m}_{da,in}}{\rho_{da} A_f} = \frac{1}{2}\sigma(H) u_{in} \implies u_{in} = \frac{2 u_f (H + t_w)}{H} \qquad [\mathrm{m/s}]$$

### توان‌های مقیاس‌بندی دقیق در جریان آرام توسعه‌یافته ($D_h = 2H$، $f\mathrm{Re} = 24$):
با [Muzychka & Yovanovich (2009)](https://doi.org/10.1115/1.4000377) و [(2004)](https://doi.org/10.1115/1.1643752)، ضریب انتقال حرارت $h_d = \frac{\mathrm{Nu}_{fd} k_{air}}{2H} \propto H^{-1}$ و مقاومت کلی $U_d = \left(\frac{1}{h_d} + R''_{cond}\right)^{-1}$ است:

$$\text{Eq. (K3)}: \quad \mathrm{NTU}_d(H, L, u_f) = \frac{U_d A_s}{\dot{m}_{da,in} c_{p,ma}} = \frac{U_d(H)\, L}{\rho_{da} c_{p,ma}\, u_f (H + t_w)} \xrightarrow{R''_{cond}\ll h_d^{-1},\; t_w\ll H} \frac{\mathrm{Nu}_{fd} k_{air}}{2\rho_{da} c_{p,ma}}\cdot \frac{L}{u_f H^2}$$
> *(تأکید کلیدی: توان $H^{-2}$ متعلق به $\mathrm{NTU}_d$ است؛ توان $H^{-3}$ منحصراً مختص افت فشار است.)*

$$\text{Eq. (K4)}: \quad \Delta P_f(H, L, r, u_f) = \frac{f\mathrm{Re}\,\mu L}{2 D_h^2}\,u_{in}(1 + r^3) = \frac{f\mathrm{Re}\,\mu L (H + t_w)}{4 H^3}\,u_f (1 + r^3) \propto \frac{\mu u_f L (H + t_w)}{H^3} \qquad [\mathrm{Pa}]$$
*(توجه: عامل $(1 + r^3)$ منحصراً حد مجانبی جریان کاملاً توسعه‌یافته در مدل تحلیلی KKT است و در حلگر غیرخطی فاز ۳ از $f_{app}\mathrm{Re}$ مجزا برای هر کانال استفاده می‌شود.)*

$$\text{Eq. (K5)}: \quad \mathrm{Re}_{D_h}(H, u_f) = \frac{\rho u_{in} (2H)}{\mu} = \frac{4\rho u_f (H + t_w)}{\mu} \le 2300 \qquad [\mathrm{-}]$$
$$\text{Eq. (K6)}: \quad \dot{Q}_{cool}(H, L, r, u_f) = (1 - r)\rho_{da} A_f u_f c_{p,ma} \Delta T_{dp}\,\varepsilon_{dp}(H, L, r, u_f) \ge \dot{Q}_{req} \qquad [\mathrm{W}]$$

**چرا ۳ بسته‌بندی دیگر رد شدند؟** (۱) *تک‌کانال با دبی متغیر*: کاهش دبی به‌جای بهبود هندسه قید را ارضا می‌کند. (۲) *$N_{ch}$ آزاد بدون $V_{max}$*: تکینگی منحط $(L\to 0, u_{in}\to 0, N_{ch}\to\infty)$ با $\dot{S}_{gen,\Delta P}\to 0$. (۳) *$B_{eff} = N_{ch}W$ ثابت مصنوعی*: ارتفاع کل استک با $H$ تغییر می‌کند.

---

## ۲. خطی‌سازی اشباع و کاهش بلوک-مثلثی بدون معادله درجه سوم ($\mathrm{Le}_f = 1$)
## 2. Linearization & Block-Triangular ODE Reduction

### ۲.۱. خلاصه عددی ممیزی خطی‌سازی ([`data/linearization_audit.md`](data/linearization_audit.md) — Buck 1981 [`10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2`](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2))

$$\text{Eq. (K7)}: \quad \omega_{sat}(T_{film}) \approx \alpha_\omega + \beta_\omega T_{film}$$

| اقلیم / پنجره | بازه $[T_{min}, T_{max}]\;({}^\circ\mathrm{C})$ | $R^2$ | Max Abs Error $(\mathrm{g/kg})$ | وضعیت ایمنی برون‌یابی |
| :--- | :---: | :---: | :---: | :--- |
| پنجره ثابت `[5, 25]` / `[10, 30]` / `[15, 35]` | — | `0.9778–0.9797` | `1.54–2.60` | از دست رفتن بخشی از اقلیم گرم و خشک |
| پنجره ثابت عریض `[5, 45]` | `[5.0, 45.0]` | `0.9257` | `12.34` | خطای نسبی ۱۵۱٪ (غیرقابل‌قبول برای KKT) |
| **Hot-Dry** ($45^\circ\mathrm{C}, 6.9\,\mathrm{g/kg}$) | `[8.5, 33.4]` | **`0.9681`** | `3.39` | تطبیقی ایمن |
| **Moderate-Dry** ($35^\circ\mathrm{C}, 11.2\,\mathrm{g/kg}$) | `[15.8, 28.5]` | **`0.9915`** | `0.86` | تطبیقی ایمن |
| **Humid** ($34^\circ\mathrm{C}, 19.0\,\mathrm{g/kg}$) | `[24.1, 30.3]` | **`0.9980`** | `0.26` | تطبیقی ایمن (*`T_wb+10 = 36.6 > T_in` ناایمن!*) |
| **Cool-Dry** ($25^\circ\mathrm{C}, 6.9\,\mathrm{g/kg}$) | `[8.5, 20.2]` | **`0.9922`** | `0.48` | تطبیقی ایمن (*`T_wb+10 = 25.3 > T_in` ناایمن!*) |

*(ضرایب $(\alpha_\omega, \beta_\omega)$ اکیداً تابعی از اقلیم ورودی $(T_{in}, \mathrm{RH}_{in})$ هستند و تنها نسبت به متغیرهای تصمیم $(H, L, r, u_f)$ ثابت‌اند.)*

### ۲.۲. تبدیل متغیر و ساختار بلوک-مثلثی (بدون معادله درجه سوم)
با تقریب $\mathrm{Le}_f = \frac{h_w}{c_{p,ma} h_m} = 1$ ([Kloppers & Kröger, 2005](https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004)) و تعریف آنتالپی خطی‌شده کانال مرطوب $i_w = c_{p,ma} T_w + h_{fg,0}\omega_w$ و آنتالپی اشباع فیلم $i_{sat}(T_{film}) = c_{p,ma} T_{film} + h_{fg,0}(\alpha_\omega + \beta_\omega T_{film}) = i_0 + c_{sat} T_{film}$ که در آن $c_{sat} \equiv c_{p,ma} + h_{fg,0}\beta_\omega$، و **حفظ کامل مقاومت رسانشی $R''_{cond} = \frac{t_w}{k_w} + \frac{\delta_f}{k_l}$ داخل $U_d = (1/h_d + R''_{cond})^{-1}$**:

تعریف نسبت مقاومت‌ها $\gamma \equiv \frac{U_d}{U_d + h_w (c_{sat}/c_{p,ma})}$ و ظرفیت گرمایی مؤثر سمت مرطوب $C_w^* \equiv \dot{m}_{da,w} c_{sat}$:
با حذف جبری $T_{film}$ از موازنه انرژی فصل مشترک، دستگاه ۳ معادله ODE در پایه $(T_d, i_w, T_w)$ به شکل **بلوک-مثلثی** زیر کاهش می‌یابد:

$$\text{Eq. (K8)}: \quad \frac{d}{dx}\begin{bmatrix} T_d \\ i_w \\ T_w \end{bmatrix} = \begin{bmatrix} -a_{11} & a_{12} & 0 \\ -a_{21} & a_{22} & 0 \\ a_{31} & a_{32} & a_{33} \end{bmatrix}\begin{bmatrix} T_d \\ i_w \\ T_w \end{bmatrix} + \begin{bmatrix} b_1 \\ b_2 \\ b_3 \end{bmatrix}$$

که در آن بلوک ۲×۲ بالا $(T_d, i_w)$ کاملاً از $T_w$ جدا (decoupled) است و دارای ضرایب $a_{11} = \frac{U_{eff} P_w}{\dot{m}_{da,in} c_{p,ma}}$، $a_{12} = a_{11}/c_{sat}$، $a_{21} = \frac{U_{eff} P_w}{\dot{m}_{da,w}}$، $a_{22} = a_{21}/c_{sat}$ با ضریب انتقال حرارت مؤثر $U_{eff} = \left(\frac{1}{U_d} + \frac{c_{p,ma}}{h_w c_{sat}}\right)^{-1}$ و $a_{33} = \frac{h_w P_w}{\dot{m}_{da,w} c_{p,ma}}$ است. سه مقدار ویژه ماتریس عبارت‌اند از:

$$\text{Eq. (K9)}: \quad \lambda_0 = 0, \qquad \lambda_1 = a_{22} - a_{11} = \frac{\mathrm{NTU}^*}{L}(1 - C^*), \qquad \lambda_2 = a_{33} = \frac{\mathrm{NTU}_{wet}}{L}$$

که در آن **عدد واحدهای انتقال مؤثر** و **نسبت ظرفیت گرمایی مؤثر** عبارت‌اند از:

$$\text{Eq. (K10)}: \quad \mathrm{NTU}^* = \frac{U_{eff}(H)\, A_s(H, L)}{\dot{m}_{da,w}\, c_{sat}} = \frac{U_{eff}(H)\, L}{r\,\rho_{da} c_{sat}\, u_f (H + t_w)}, \qquad C^* = \frac{\dot{m}_{da,w}\, c_{sat}}{\dot{m}_{da,in}\, c_{p,ma}} = r\,\frac{c_{sat}}{c_{p,ma}}$$

و اثربخشی جریان مخالف بر پایه $(C^*, \mathrm{NTU}^*)$ به فرم دقیق نمایی به‌دست می‌آید (منطبق بر تحلیل [Ren & Yang, 2006](https://doi.org/10.1016/j.ijheatmasstransfer.2005.08.019) و [Wang et al., 2019](https://doi.org/10.1016/j.energy.2019.01.099)):

$$\text{Eq. (K11)}: \quad \varepsilon(C^*, N) = \frac{1 - e^{-(1-C^*)N}}{1 - C^* e^{-(1-C^*)N}}, \qquad N \equiv \mathrm{NTU}^*$$

*(توجه: برای $C^* < 1$ ظرفیت کمینه روی کانال مرطوب و برای $C^* > 1$ نسبت معکوس تعریف می‌شود؛ ساختار جبری `Eq. (K11)` روی هر دو سمت $C^* \gtrless 1$ کاملاً پیوسته و تحلیلی است.)*

---

## ۳. رفع تکینگی برداشتنی در $C^* = 1$ (حد هوپیتال و بسط تیلور مرتبه دوم)
## 3. Removable Singularity Handling at $C^* = 1$

با تعریف $\delta \equiv 1 - C^*$ و $N \equiv \mathrm{NTU}^*$:

$$\text{Eq. (K12)}: \quad \lim_{\delta \to 0} \varepsilon(1 - \delta, N) = \frac{N}{1 + N} \qquad \text{(قاعده هوپیتال)}$$

برای تضمین پیوستگی $C^1$ و خطای `< 1e-10` در **هر سه کمیت** $(\varepsilon, \partial\varepsilon/\partial N, \partial\varepsilon/\partial C^*)$ روی بازه $|\delta| < 10^{-4}$، بسط تیلور مرتبه سوم دقیق حول $\delta = 0$ به کار می‌رود:

$$\text{Eq. (K13)}: \quad \varepsilon(1-\delta, N) = \underbrace{\frac{N}{1+N}}_{c_0(N)} + \underbrace{\frac{N^2}{2(1+N)^2}}_{c_1(N)}\,\delta + \underbrace{\frac{N^3(2-N)}{12(1+N)^3}}_{c_2(N)}\,\delta^2 \underbrace{- \frac{N^4(2N-1)}{24(1+N)^4}}_{c_3(N)}\,\delta^3 + \mathcal{O}(\delta^4)$$

مشتقات تحلیلی پیوسته در $|\delta| < 10^{-4}$:
$$\text{Eq. (K14)}: \quad \frac{\partial \varepsilon}{\partial N} = \frac{1}{(1+N)^2} + \frac{N}{(1+N)^3}\,\delta + \frac{N^2(6 - 4N - N^2)}{12(1+N)^4}\,\delta^2 - \frac{N^3(N^2 + 5N - 2)}{12(1+N)^5}\,\delta^3 + \mathcal{O}(\delta^4)$$
$$\text{Eq. (K15)}: \quad \frac{\partial \varepsilon}{\partial C^*} = -\frac{\partial \varepsilon}{\partial \delta} = -\frac{N^2}{2(1+N)^2} - \frac{N^3(2-N)}{6(1+N)^3}\,\delta + \frac{N^4(2N-1)}{8(1+N)^4}\,\delta^2 + \mathcal{O}(\delta^3)$$

*(توجه: برای $|\delta| \ge 10^{-4}$ مشتقات دقیق فرم بسته `Eq. (K11)` به کار می‌روند:
$\frac{\partial \varepsilon}{\partial N} = \frac{(1-C^*)^2 e^{-(1-C^*)N}}{\left[1 - C^* e^{-(1-C^*)N}\right]^2}$ و $\frac{\partial \varepsilon}{\partial C^*} = \frac{e^{-(1-C^*)N}\left[1 - e^{-(1-C^*)N} - (1-C^*)N\right]}{\left[1 - C^* e^{-(1-C^*)N}\right]^2}$.)*

---

## ۴. انتگرال‌های بسته تقریب اونسگر–بیژن و گرادیان‌های تحلیلی
## 4. Closed-Form Onsager–Bejan Entropy Integrals & Analytical Gradients

مطابق [Bejan (1996)](https://doi.org/10.1063/1.362674)، با دمای مرجع $T_{ref}$ (خطای $\mathcal{O}(\Delta T/T_0) \lesssim 4\%$) و نسبت رطوبت مرجع $\bar{\omega}_{ref}$:

$$\text{Eq. (K16)}: \quad \dot{S}_{gen,\Delta T}^* + \dot{S}_{gen,\Delta \omega}^* \approx \underbrace{\dot{m}_{da,in} c_{p,ma} \left(\frac{\Delta T_{dp}}{T_{ref}}\right)^2 \Phi_{tr}(C^*, N)}_{\dot{S}_{gen,trans}^*}, \qquad \dot{S}_{gen,\Delta P}^* = \frac{\dot{m}_{da,in}}{\rho_{da} T_{ref}}\,\Delta P_{tot}(H, L, r, u_f)$$

که در آن تابع انتقال بی‌بعد تلفات کل گرما–جرم روی پروفیل نمایی برابر است با:
- **سهم انتقال حرارت (درجه دوم روی افت دمای خشک):** $\dot{S}_{gen,\Delta T}^* \approx \frac{\dot{m}_{da,in} c_{p,ma} (\Delta T_{dp})^2}{T_{ref}^2} \cdot \left[\frac{C^*}{1 + h_w c_{sat}/(U_d c_{p,ma})}\,\varepsilon(1 - C^* \varepsilon)\right]$ (همراه با سهم موازنه کانال مرطوب؛ برای دقت آزمایش نقطه‌ای گرادیان در `scripts/06` از تابع صریح زیر استفاده می‌شود):
$$\text{Eq. (K17)}: \quad \dot{S}_{gen,trans}^*(\mathbf{x}) = \dot{m}_{da,in} c_{p,ma}\frac{\Delta T_{dp}^2}{T_{ref}^2}\,C^*\,\varepsilon(C^*, N)\big[1 - C^*\varepsilon(C^*, N)\big]\,\psi_{sens} + \dot{m}_{da,in}\frac{R_v}{\bar{\omega}_{ref}}\,(\Delta\omega_0)^2\,r\,\varepsilon(C^*, N)\,\psi_{diff}$$
که در آن ضرایب تفکیک اقلیمی $\psi_{sens} \equiv \frac{c_{p,ma}}{c_{sat}}$ و $\psi_{diff} \equiv \left(1 - \frac{c_{p,ma}}{c_{sat}}\right)$ کاملاً مستقل از $\mathbf{x} = (H, L, r, u_f)$ هستند.

> **نتیجه راستی‌آزمایی خطای تقریب اونسگر ([`data/phase2_spotcheck_report.md`](data/phase2_spotcheck_report.md)):** خطای نسبی تقریب خطی–درجه دوم اونسگر در برابر ترم لگاریتمی دقیق $R_v \ln(p_{v,sat}/p_{v,w})$ روی ۴ اقلیم بنچمارک برابر است با: **Hot-Dry:** `0.63%` | **Cool-Dry:** `0.95%` | **Moderate-Dry:** `1.90%` | **Humid:** `3.43%` (بیشینه خطا در اقلیم مرطوب زیر `3.5%`).

**قانون زنجیره‌ای گرادیان تحلیلی** برای $x_j \in \{H, L, r, u_f\}$:
$$\text{Eq. (K18)}: \quad \frac{\partial \dot{S}_{gen,total}^*}{\partial x_j} = \frac{\partial \dot{S}_{gen,trans}^*}{\partial \varepsilon}\left(\frac{\partial \varepsilon}{\partial C^*}\frac{\partial C^*}{\partial x_j} + \frac{\partial \varepsilon}{\partial N}\frac{\partial N}{\partial x_j}\right) + \left.\frac{\partial \dot{S}_{gen,trans}^*}{\partial x_j}\right|_{\varepsilon} + \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial x_j}$$
با مشتقات جزئی صریح هندسی/جریانی:
- $\frac{\partial C^*}{\partial r} = \frac{c_{sat}}{c_{p,ma}}$ و $\frac{\partial C^*}{\partial H} = \frac{\partial C^*}{\partial L} = \frac{\partial C^*}{\partial u_f} = 0$.
- $\frac{\partial N}{\partial L} = \frac{N}{L}$، $\frac{\partial N}{\partial r} = -\frac{N}{r}$، $\frac{\partial N}{\partial u_f} = -\frac{N}{u_f}$، و $\frac{\partial N}{\partial H} = N\left(\frac{1}{U_{eff}}\frac{dU_{eff}}{dH} - \frac{1}{H+t_w}\right)$ که در آن $\frac{dU_{eff}}{dH} = -\frac{U_{eff}^2}{H}\left(\frac{1}{h_d} + \frac{c_{p,ma}}{h_w c_{sat}}\right)$.
- از `Eq. (K4)` و `Eq. (K16)`: $\dot{S}_{gen,\Delta P}^* = K_P\,u_f^2 L \frac{H+t_w}{H^3}(1+r^3)$ با $K_P \equiv \frac{f\mathrm{Re}\,\mu A_f}{4 T_{ref}}$، که مشتقات آن کاملاً جبری است:
  $$\frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial H} = -K_P u_f^2 L (1+r^3)\frac{2H + 3t_w}{H^4}, \quad \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial L} = \frac{\dot{S}_{gen,\Delta P}^*}{L}, \quad \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial r} = \frac{3 r^2}{1+r^3}\dot{S}_{gen,\Delta P}^*, \quad \frac{\partial \dot{S}_{gen,\Delta P}^*}{\partial u_f} = \frac{2\dot{S}_{gen,\Delta P}^*}{u_f}$$

---

## ۵. قضیه ۱ — شرایط بهینگی تحلیلی KKT و طبقه‌بندی ۳ رژیم
## 5. Theorem 1 — Analytical KKT Conditions & Three Regimes

$$\text{Eq. (K19)}: \quad \min_{\mathbf{x}=(H,L,r,u_f)} \dot{S}_{gen,total}^*(\mathbf{x}) \quad \text{s.t.}\quad \begin{cases} g_Q(\mathbf{x}) = \dot{Q}_{req} - \dot{Q}_{cool}(\mathbf{x}) \le 0 & (\lambda_Q \ge 0)\\ g_L(\mathbf{x}) = L - L_{max} \le 0 & (\mu_L \ge 0)\\ g_P(\mathbf{x}) = \Delta P_{tot}(\mathbf{x}) - \Delta P_{max} \le 0 & (\mu_P \ge 0)\\ g_{\mathrm{Re}}(\mathbf{x}) = \mathrm{Re}_{D_h}(\mathbf{x}) - 2300 \le 0 & (\mu_{\mathrm{Re}} \ge 0) \end{cases}$$

با تابع لاگرانژی $\mathcal{L}(\mathbf{x}, \lambda_Q, \boldsymbol{\mu}) = \dot{S}_{gen,total}^*(\mathbf{x}) + \lambda_Q g_Q + \mu_L g_L + \mu_P g_P + \mu_{\mathrm{Re}} g_{\mathrm{Re}}$، شرایط لازم مرتبه اول KKT عبارت‌اند از:
1. **ایستایی (Stationarity):** $\nabla_{\mathbf{x}} \mathcal{L} = 0$ برای هر چهار متغیر $(H, L, r, u_f)$.
2. **امکان‌پذیری اولیه و ثانویه:** $g_i(\mathbf{x}^*) \le 0$ و $\lambda_Q, \mu_L, \mu_P, \mu_{\mathrm{Re}} \ge 0$.
3. **مکمل اسلک (Complementary Slackness):** $\lambda_Q g_Q = \mu_L g_L = \mu_P g_P = \mu_{\mathrm{Re}} g_{\mathrm{Re}} = 0$.

### طبقه‌بندی ۳ رژیم بهینگی:
| رژیم KKT | وضعیت ضرایب لاگرانژ | شرط فعال | معنای فیزیکی |
| :--- | :---: | :--- | :--- |
| **رژیم I (داخلی آزاد)** | $\mu_P = 0,\; \mu_{\mathrm{Re}} = 0$ | فقط $g_Q = 0$ (و در صورت نیاز $g_L = 0$) | موازنه ناب ترموهیدرولیک بین آنتروپی انتقال و اصطکاک |
| **رژیم II (محدود به فن)** | $\mu_P > 0,\; \mu_{\mathrm{Re}} = 0$ | $\Delta P_{tot} = \Delta P_{max}$ | محدودیت سقف افت فشار فن مانع کوچک‌تر شدن $H$ می‌شود |
| **رژیم III (محدود به گذار آرام)** | $\mu_{\mathrm{Re}} > 0$ | $\mathrm{Re}_{D_h} = 2300$ | مرز گذار به آشفتگی مانع افزایش بیشتر $u_f(H+t_w)$ می‌شود |

---

## ۶. خروجی دو سطحی KKT (Honest Two-Level KKT Output)

- **سطح ۱ — سیستم فراتر / نیمه‌تحلیلی دقیق (`Exact Semi-Analytical Transcendental KKT System`):** حل هم‌زمان دستگاه $\nabla_{\mathbf{x}}\mathcal{L} = 0$ با عبارات نمایی دقیق `Eq. (K11)` (و بسط `Eq. (K13)` در $|\delta| < 10^{-4}$)، بدون حذف مقاومت $R''_{cond}$ یا ضخامت $t_w$.
- **سطح ۲ — قوانین مقیاس‌بندی مجانبی فرم بسته (`Asymptotic Closed-Form Scaling Laws`):** در رژیم $t_w \ll H$، $R''_{cond} \ll h_d^{-1}$ و $N \gg 1$، تولید آنتروپی انتقال به شکل $\dot{S}_{gen,trans}^* \approx \mathcal{A}\, H^2$ و تولید آنتروپی اصطکاکی به شکل $\dot{S}_{gen,\Delta P}^* \approx \mathcal{B}\, H^{-3}$ درمی‌آیند. از شرط ایستایی $\frac{\partial}{\partial H}(\mathcal{A} H^2 + \mathcal{B} H^{-3}) = 2\mathcal{A} H - 3\mathcal{B} H^{-4} = 0$:

$$\text{Eq. (K20)}: \quad H^* = \left(\frac{3\,\mathcal{B}}{2\,\mathcal{A}}\right)^{1/5} \propto \left[\frac{f\mathrm{Re}\,\mu\,u_f^3\,T_{ref}\,(1+r^3)}{\mathrm{Nu}_{fd}\,k_{air}\,c_{p,ma}\,\Delta T_{dp}^2}\,\cdot\,\text{const}\right]^{1/5}$$
$$\text{Eq. (K21)}: \quad \mathrm{Be}_{th}^* = \frac{\dot{S}_{gen,trans}^*}{\dot{S}_{gen,trans}^* + \dot{S}_{gen,\Delta P}^*} = \frac{\mathcal{A}(H^*)^2}{\mathcal{A}(H^*)^2 + \mathcal{B}(H^*)^{-3}} = \frac{3}{3 + 2} = \frac{3}{5} = \mathbf{0.60}$$
$$\text{Eq. (K22)}: \quad \phi_m^* = \frac{\dot{S}_{gen,\Delta \omega}^*}{\dot{S}_{gen,\Delta T}^* + \dot{S}_{gen,\Delta \omega}^*} \in [0, 1]$$

*(یادداشت مهم: مقدار مجانبی دقیق $\mathrm{Be}_{th}^* = 0.60$ نتیجه مستقیم توان‌های $H^{+2}$ (انتقال آرام) و $H^{-3}$ (اصطکاک آرام) در بسته‌بندی سطح پیشانی ثابت $A_f$ است و یکی از دستاوردهای شاخص تحلیلی این پژوهش در تراز Q1 به شمار می‌آید!)*

---

## ۷. پارامترسازی مرجع برای اسکریپت تست نقطه‌ای (`scripts/06_phase2_closure_and_kkt_spotcheck.py`)

- هندسه: $A_f = 0.25\,\mathrm{m^2}$، $H_{stack} = 0.5\,\mathrm{m}$، $W = 0.5\,\mathrm{m}$، $t_w = 1.0\times 10^{-4}\,\mathrm{m}$، $k_w = 0.2\,\mathrm{W/(m\cdot K)}$، $\delta_f = 5.0\times 10^{-5}\,\mathrm{m}$، $k_l = 0.6\,\mathrm{W/(m\cdot K)}$.
- اقلیم مرجع: `Moderate-Dry` ($T_{in} = 35^\circ\mathrm{C}$, $\omega_{in} = 0.0112\,\mathrm{kg/kg}$, $P_0 = 101325\,\mathrm{Pa}$, $T_0 = 298.15\,\mathrm{K}$) + بررسی خطای تقریب اونسگر روی هر ۴ اقلیم `data/linearization_audit.json`.
- نقطه تست داخلی: $H = 0.005\,\mathrm{m}$, $L = 0.8\,\mathrm{m}$, $r = 0.5$, $u_f = 1.2\,\mathrm{m/s}$؛ و نقاط نزدیک به تکینگی: $C^* = 1 \pm 10^{-4}, 1 \pm 10^{-6}, 1 \pm 10^{-8}$.

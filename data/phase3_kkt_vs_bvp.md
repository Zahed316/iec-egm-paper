# گزارش مرحله ۳: اعتبارسنجی بهینه‌سازی KKT در برابر BVP غیرخطی و جبهه پارتوی دوهدفه
# Stage 3 Report: KKT vs. Nonlinear BVP Optimization Audit & Constrained $\varepsilon$-Constraint Pareto Front

> **چارچوب شرطی $\mathrm{Be}_{th}^* = 0.50$ (قضیه سطح ۲):** مقدار $\mathrm{Be}_{th}^* = 0.50$ منحصراً یک **قضیه مجانبی داخلی سطح ۲** تحت ۵ فرض صریح است (جریان آرام کاملاً توسعه‌یافته $f_F\mathrm{Re}=24, \mathrm{Nu}=7.54$؛ دیواره نازک و مقاومت رسانشی ناچیز $t_w\ll H, R''_{cond}\ll h_d^{-1}$؛ حد متعادل و NTU بالا $C^*=1, N\gg 1$؛ خطی‌سازی اشباع؛ و طول ثابت با غیرفعال بودن قیدهای $\Delta P_{max}, \mathrm{Re}_{max}$ و کران‌های $H$). در حلگر غیرخطی BVP، مقاومت محدود دیواره، انحنای Buck، عدم تعادل $C^*\ne 1$ و قیدهای فعال به‌صورت فیزیکی $\mathrm{Be}_{th}^*$ را به بازه `[0.51, 0.89]` منتقل می‌کنند.

## ۱. ممیزی خطای خطی‌سازی و مقایسه بهینه KKT (`v2.1`) در برابر BVP غیرخطی روی ۴ اقلیم (قیدهای دقیق در `n_cells=120`)

| اقلیم | $\dot{Q}_{req}$ (W) | رژیم KKT | $H^*_{KKT}$ (mm) | $H^*_{BVP}$ (mm) | $r^*_{KKT}$ | $r^*_{BVP}$ | $\mathrm{Be}_{th,BVP}^*$ | $\dot{Q}_{BVP}$ (W) | خطای خطی‌سازی $T_{sup}$ (K) | شکاف هدف $\dot{S}_{tot}$ (%) | پسماند انرژی BVP |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hot-Dry** | `1800` | Regime V (Core-Length / Volume Limited) | `1.78` | `2.49` | `0.283` | `0.198` | `0.879` | `1805.1` | `1.23` | `21.14%` | `1.06e-15` |
| **Moderate-Dry** | `1500` | Regime V (Core-Length / Volume Limited) | `2.38` | `2.60` | `0.278` | `0.241` | `0.614` | `1504.6` | `0.08` | `5.04%` | `8.68e-16` |
| **Humid** | `800` | Regime V (Core-Length / Volume Limited) | `3.31` | `3.31` | `0.184` | `0.216` | `0.501` | `802.4` | `1.41` | `15.04%` | `2.25e-16` |
| **Cool-Dry** | `1100` | Regime V (Core-Length / Volume Limited) | `2.56` | `2.67` | `0.344` | `0.335` | `0.579` | `1103.2` | `0.13` | `6.34%` | `2.27e-15` |

## ۲. نقشه ۶ رژیم KKT (`9x9` روی `Moderate-Dry`): تعداد fallback SLSQP = `0/81`

## ۳. جبهه پارتوی دوهدفه قفل‌شده با روش مقید $\varepsilon$-Constraint ($\max\,\varepsilon_{dp}$ در برابر $\min\,N_s$؛ اقلیم `Moderate-Dry`)

- **تعداد نقاط نامغلوب تاییدشده در `n_cells=120, tol=1e-13`:** `17` (ذخیره‌شده در `data/phase3_pareto_front.csv` با قیدهای سخت دقیق $\dot{Q}_{cool} \ge 1500\,\mathrm{W},\; \Delta P_{branch,w} \le 300\,\mathrm{Pa},\; \mathrm{Re}_{D_h} \le 2300$).
- **مقایسه ابر پایه سوبول (`128` نقطه):** جبهه سوبول `6` نقطه داشت که `6/6` (`100.0%`) از آن‌ها توسط جبهه $\varepsilon$-Constraint مغلوب شد؛ ابرحجم (Hypervolume): `HV_eps = 1.9431e-04` در برابر `HV_Sobol = 1.4113e-04` (`+37.68%`).
- **راه‌حل مصالحه کمترین فاصله تا اتوپیا (Normalized Utopia-Distance Compromise, `idx=13`):** $\varepsilon_{dp} = 0.980$، $N_s = 0.00046$، $\mathrm{Be}_{th} = 0.676$، $\phi_m = 0.130$، $H = 2.14\,\mathrm{mm}$، $L = 1.20\,\mathrm{m}$، $r = 0.336$، $u_f = 0.42\,\mathrm{m/s}$، $\Delta P_{branch,w} = 62.3\,\mathrm{Pa}$.
- **نقطه زانویی بیشینه انحنا / بیشینه فاصله عمودی از وتر (Max-Curvature Knee, `idx=13`):** $\varepsilon_{dp} = 0.980$، $N_s = 0.00046$، $\mathrm{Be}_{th} = 0.676$، $H = 2.14\,\mathrm{mm}$، $L = 1.20\,\mathrm{m}$، $r = 0.336$، $u_f = 0.42\,\mathrm{m/s}$.
- شکل‌های برداری تولیدشده: `figures/fig3_kkt_regime_map.{pdf,png}` و `figures/fig4_pareto_2obj_epsdp_Ns.{pdf,png}`.

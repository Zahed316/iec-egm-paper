# گزارش مرحله ۳: اعتبارسنجی بهینه‌سازی KKT در برابر BVP غیرخطی و جبهه پارتوی دوهدفه
# Stage 3 Report: KKT vs. Nonlinear BVP Optimization Audit & 2-Objective Pareto Front

## ۱. ممیزی خطای خطی‌سازی و مقایسه بهینه KKT (`v2.1`) در برابر BVP غیرخطی روی ۴ اقلیم (استک متقارن $N_{sides}=2$)

| اقلیم | $\dot{Q}_{req}$ (W) | رژیم KKT | $H^*_{KKT}$ (mm) | $H^*_{BVP}$ (mm) | $r^*_{KKT}$ | $r^*_{BVP}$ | $\mathrm{Be}_{th,BVP}^*$ | خطای خطی‌سازی $T_{sup}$ (K) | شکاف هدف $\dot{S}_{tot}$ (%) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hot-Dry** | `1800` | Regime V (Core-Length / Volume Limited) | `1.78` | `2.15` | `0.283` | `0.150` | `0.820` | `1.30` | `76.20%` |
| **Moderate-Dry** | `1500` | Regime V (Core-Length / Volume Limited) | `2.38` | `2.78` | `0.278` | `0.150` | `0.642` | `0.10` | `28.28%` |
| **Humid** | `800` | Regime V (Core-Length / Volume Limited) | `3.31` | `3.46` | `0.184` | `0.150` | `0.514` | `0.79` | `14.54%` |
| **Cool-Dry** | `1100` | Regime V (Core-Length / Volume Limited) | `2.56` | `2.20` | `0.344` | `0.151` | `0.564` | `0.04` | `1.35%` |

## ۲. خلاصه جبهه پارتوی دوهدفه قفل‌شده ($\max\,\varepsilon_{dp}$ در برابر $\min\,N_s$؛ اقلیم `Moderate-Dry`)

- **تعداد نقاط نامغلوب:** `9` (ذخیره‌شده در `data/phase3_pareto_front.csv`).
- **نقطه زانویی (Knee Optimum):** $\varepsilon_{dp} = 0.657$، $N_s = 0.0009$، $\mathrm{Be}_{th} = 0.887$، $\phi_m = 0.199$، $H = 4.14\,\mathrm{mm}$، $L = 0.91\,\mathrm{m}$، $r = 0.339$، $u_f = 1.39\,\mathrm{m/s}$، $\Delta P_{branch,w} = 42.7\,\mathrm{Pa}$.
- شکل‌های برداری تولیدشده: `figures/fig3_kkt_regime_map.{pdf,png}` و `figures/fig4_pareto_2obj_epsdp_Ns.{pdf,png}`.

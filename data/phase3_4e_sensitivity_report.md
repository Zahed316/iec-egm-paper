# گزارش لایه ۲: ارزیابی چندهدفه 4E روی جبهه پارتو و تحلیل حساسیت سراسری سوبول
# Tier-2 Report: Post-Optimality 4E Assessment & SciPy-Native Global Sobol Sensitivity

- **مبنای اقتصادی/زیست‌محیطی:** `International Baseline (2024 USD)` (`ASSUMED_BASELINE_SENSITIVITY_SWEPT` با جاروب `±50%`؛ همگن‌سازی `CEPCI` به `2024 USD`).

## ۱. شاخص‌های 4E در نقطه زانویی جبهه پارتو (`Knee Optimum` — `Moderate-Dry`)

| ستون 4E | شاخص کلیدی | مقدار در نقطه زانویی |
| :--- | :--- | :---: |
| **Energy** | $\varepsilon_{dp}$ / $\varepsilon_{wb}$ / $\mathrm{COP}_e$ / $\mathrm{WUR}$ | `0.657` / `0.971` / `153.1` / `1.88 kg/kWh` |
| **Exergy** | $\eta_{ex}$ / $\mathrm{Be}_{th}$ / $\phi_m$ / $N_s$ | `20.63%` / `0.887` / `0.199` / `0.0009` |
| **Environmental** | کاهش نشر سالانه $\Delta\dot{m}_{\mathrm{CO_2},ann}$ | `987.0 kg CO2/yr` |
| **Economic** | هزینه واحد سرمایش $\mathrm{UCC}$ (`2024 USD`) | `0.0833 USD/kWh` |

## ۲. شاخص‌های حساسیت سراسری سوبول ($S_i$ و $S_{Ti}$ روی `128` اجرای BVP)

| متغیر | $S_{Ti}(N_s)$ | $S_{Ti}(\mathrm{Be}_{th})$ | $S_{Ti}(\mathrm{UCC})$ |
| :--- | :---: | :---: | :---: |
| `T_in_C` | `0.163` | `0.042` | `0.049` |
| `RH_in` | `1.075` | `0.372` | `0.289` |
| `H_mm` | `0.025` | `0.933` | `0.326` |
| `L_m` | `0.008` | `0.104` | `0.128` |
| `r` | `0.211` | `0.047` | `0.026` |
| `u_f` | `0.025` | `0.022` | `0.110` |

## ۳. حساسیت اقتصادی `±50%` روی $\mathrm{UCC}$ و $\mathrm{CO_2}$

| پارامتر اقتصادی/زیست‌محیطی | $\mathrm{UCC}(-50\%)$ | $\mathrm{UCC}(+50\%)$ | $\Delta\dot{m}_{\mathrm{CO_2}}(-50\%)$ | $\Delta\dot{m}_{\mathrm{CO_2}}(+50\%)$ |
| :--- | :---: | :---: | :---: | :---: |
| `tariff_elec_USD_kWh` | `0.0829` | `0.0837` | `987.0` | `987.0` |
| `tariff_water_USD_m3` | `0.0819` | `0.0847` | `987.0` | `987.0` |
| `EF_CO2_kg_kWh` | `0.0833` | `0.0833` | `493.5` | `1480.5` |
| `CEPCI_target_2024` | `0.0434` | `0.1231` | `987.0` | `987.0` |

- داده‌های کامل: `data/phase3_pareto_4e.csv` و `data/phase3_4e_sensitivity.json`.
- شکل‌های برداری تراز Q1: `figures/fig5_4e_pareto_pillars.{pdf,png}` و `figures/fig6_sobol_sensitivity_4e.{pdf,png}`.

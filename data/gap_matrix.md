# گزارش زنجیره‌سازی استنادی و نگاشت شکاف پژوهشی (`iec-egm-paper`)

## ۱. آمار کلی
- تعداد بذرهای طلایی: **5**
- کل شناسه‌های یکتای پس‌رو (`referenced_works`): **214**
- کل رکوردهای پیش‌رو (واکشی‌شده، حداکثر 50 به ازای هر بذر): **240**
- کل مقالات یکتا پس از ادغام و یکتاسازی: **402**
- مقالات دارای متن چکیده (`abstract_inverted_index`): **114**
- زیرمجموعه مرتبط با دامنه IEC/M-Cycle: **306**

## ۲. ماتریس پوشش ابعاد کلیدی روی زیرمجموعه IEC/M-Cycle
| آرایش جریان | کل مقالات | EGM/Entropy | Exergy | dP/Friction | Mass/Conc | Analytical | Opt/Pareto | ترکیب کامل (EGM + dP + Analytical + Opt) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| counter-flow | 25 | 3 | 2 | 1 | 3 | 1 | 3 | **0** |
| cross-flow | 32 | 0 | 1 | 0 | 4 | 4 | 5 | **0** |
| regenerative/M-cycle | 128 | 4 | 9 | 5 | 9 | 11 | 25 | **0** |
| All IEC (incl. unspecified) | 306 | 6 | 23 | 9 | 19 | 26 | 38 | **0** |

## ۳. آزمون شکاف سه‌گانه (تولید آنتروپی + افت فشار + انتقال جرم/غلظت)
- مقالات IEC دارای کلیدواژه Entropy/EGM/Bejan: **6**
- هم‌زمان Entropy + Pressure Drop/Friction: **1**
- هم‌زمان Entropy + Mass Transfer/Concentration: **0**
- هم‌زمان هر سه مؤلفه (Entropy + dP + Mass/Conc): **0**
- هم‌زمان هر سه مؤلفه + Optimization/Pareto/KKT: **0**

> **یادداشت مهم:** این تحلیل بر پایه عنوان و چکیده‌های موجود در OpenAlex انجام شده است. مقالاتی که چکیده ندارند (`has_abstract = false`) فقط بر اساس عنوان برچسب خورده‌اند.

## ۴. ۲۵ مقاله برتر بر اساس امتیاز ارتباط با هسته پژوهش
| # | Score | Src | Year | Cit | ID | Flow | Tags | Title | DOI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 13 | B,S | 2019 | 53 | W2911593512 | counter-flow, regenerative/M-cycle | EGM/Entropy, Opt/Pareto | Optimization of the counter-flow heat and mass exchanger for M-Cycle indirect evaporative cooling assisted with entropy analysis | https://doi.org/10.1016/j.energy.2019.01.099 |
| 2 | 12 | F,S | 2017 | 41 | W2621198325 | - | dP/Friction, Analytical | Analytical estimation of pressure drop in indirect evaporative coolers for power reduction | https://doi.org/10.1016/j.enbuild.2017.05.080 |
| 3 | 11 | F | 2020 | 0 | W3091980284 | - | EGM/Entropy, Exergy, dP/Friction | Low energy evaporative cooling system linked with ground water for hot and dry climate | https://doi.org/10.22032/dbt.46251 |
| 4 | 10 | B | 1989 | 22 | W2783602881 | - | dP/Friction, Mass/Conc, Opt/Pareto | A Heat and Mass Transfer Model for Thermal and Hydraulic Calculations of Indirect Evaporative Cooler Performance |  |
| 5 | 10 | B | 2004 | 12 | W1978020861 | - | EGM/Entropy, Exergy, Opt/Pareto | Exergy method of optimisation of a wavy plate indirect evaporative cooler | https://doi.org/10.1504/ijex.2004.005562 |
| 6 | 10 | F | 2026 | 6 | W7149278457 | regenerative/M-cycle | dP/Friction, Analytical, Opt/Pareto | Advances, limitations, and research opportunities in indirect evaporative cooling systems: a systematic and critical literature review | https://doi.org/10.1016/j.applthermaleng.2026.130863 |
| 7 | 9 | F | 2023 | 8 | W4321492543 | regenerative/M-cycle | EGM/Entropy, Opt/Pareto | Optimization of the performance of M-Cycle indirect evaporative cooling via thermodynamic approach | https://doi.org/10.1080/13467581.2023.2183774 |
| 8 | 9 | F | 2024 | 5 | W4399765273 | counter-flow, regenerative/M-cycle | EGM/Entropy, Opt/Pareto | Local Entropy Generation Analysis of the Counter-Flow Dew-Point Evaporative Coolers | https://doi.org/10.1115/1.4065740 |
| 9 | 8 | F,S | 2021 | 51 | W3122782176 | regenerative/M-cycle | Exergy | Energy and exergy performance comparison of conventional, dew point and new external-cooling indirect evaporative coolers | https://doi.org/10.1016/j.enconman.2021.113824 |
| 10 | 8 | B | 2018 | 11 | W2804603540 | counter-flow, regenerative/M-cycle | Exergy, Mass/Conc, Opt/Pareto | The energy and exergy analysis on the performance of counter-flow heat and mass exchanger for M-cycle indirect evaporative cooling | https://doi.org/10.2298/tsci171221153w |
| 11 | 7 | S | 2021 | 190 | W3127925643 | - | - | A review of recent advances in indirect evaporative cooling technology | https://doi.org/10.1016/j.icheatmasstransfer.2021.105140 |
| 12 | 7 | B | 2005 | 169 | W2030654255 | counter-flow | Mass/Conc, Analytical | An analytical model for the heat and mass transfer processes in indirect evaporative cooling with parallel/counter flow configurations | https://doi.org/10.1016/j.ijheatmasstransfer.2005.08.019 |
| 13 | 7 | B,S | 2014 | 125 | W1989655181 | cross-flow, regenerative/M-cycle | - | Performance investigation of a M (Maisotsenko)-cycle cross-flow heat exchanger used for indirect evaporative cooling | https://doi.org/10.1016/j.energy.2014.08.055 |
| 14 | 7 | B | 2013 | 64 | W1562796220 | - | Mass/Conc, Analytical | Simplified thermal modeling of indirect evaporative heat exchangers | https://doi.org/10.1080/10789669.2013.763653 |
| 15 | 7 | F | 2021 | 44 | W3199702527 | regenerative/M-cycle | Analytical, Opt/Pareto | Evaporative Cooling Integrated with Solid Desiccant Systems: A Review | https://doi.org/10.3390/en14185982 |
| 16 | 7 | F | 2024 | 41 | W4396778306 | regenerative/M-cycle | Analytical, Opt/Pareto | A technological review of dew point evaporative cooling: experimental, analytical, numerical and optimization perspectives | https://doi.org/10.1016/j.jobe.2024.109544 |
| 17 | 7 | F | 2024 | 33 | W4391716045 | regenerative/M-cycle | Analytical, Opt/Pareto | A vision of dew point evaporative cooling: Opportunities and challenges | https://doi.org/10.1016/j.applthermaleng.2024.122683 |
| 18 | 7 | F | 2024 | 13 | W4404959865 | regenerative/M-cycle | Analytical, Opt/Pareto | Full optimal geometric exploration of M-cycle indirect evaporative dewpoint cooler using a substantial experiment-oriented AI algorithm | https://doi.org/10.1016/j.applthermaleng.2024.125125 |
| 19 | 7 | F | 2024 | 7 | W4402669055 | counter-flow, regenerative/M-cycle | EGM/Entropy | Unsteady-state entropy generation analysis of the counter-flow dew-point evaporative coolers | https://doi.org/10.1016/j.applthermaleng.2024.124443 |
| 20 | 7 | F | 2025 | 0 | W4406231882 | regenerative/M-cycle | Mass/Conc, Opt/Pareto | Measuring the Efficiency of a Solar-Powered Dew Point Evaporative Cooling System: An Experimental Analysis | https://doi.org/10.18311/jmmf/2025/46214 |
| 21 | 6 | B | 2016 | 83 | W2413790215 | regenerative/M-cycle | dP/Friction | Numerical investigation of the energy performance of a guideless irregular heat and mass exchanger with corrugated heat transfer surface for dew point cooling | https://doi.org/10.1016/j.energy.2016.05.062 |
| 22 | 6 | B | 2008 | 67 | W2021219429 | regenerative/M-cycle | dP/Friction | MAISOTSENKO CYCLE FOR COOLING PROCESSES | https://doi.org/10.1615/interjenercleanenv.v9.i1-3.50 |
| 23 | 6 | F | 2023 | 25 | W4390064279 | - | Exergy, Analytical | Experimental and analytical study of the energy and exergy performance for different evaporative pads in hot and dry climate | https://doi.org/10.1016/j.rineng.2023.101696 |
| 24 | 6 | F | 2019 | 14 | W2967676413 | counter-flow, regenerative/M-cycle | dP/Friction | Performance evaluation and comparison of multistage indirect evaporative cooling systems in two operation modes | https://doi.org/10.1002/er.4803 |
| 25 | 6 | F | 2022 | 6 | W4297969085 | regenerative/M-cycle | dP/Friction | Performance and design analyses of various configurations of dew point evaporative cooling-based desiccant air-conditioning (DAC) systems for hot and humid conditions | https://doi.org/10.1007/s44189-022-00011-7 |

# گزارش آزمون اصالت عنوان و عدم هم‌پوشانی (`data/novelty_report.md`)

## ۱. عنوان نهایی قفل‌شده (Phase 1 Locked Title)
- **عنوان انگلیسی:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
- **عنوان فارسی:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E

## ۲. آزمون بولی خلأ پژوهشی در OpenAlex (`title_and_abstract.search`)
| کد آزمون | توصیف ترکیب بولی | تعداد مقالات موجود در جهان | وضعیت شکاف |
| --- | --- | --- | --- |
| `probe_1_full_intersection` | IEC/M-Cycle/Dew-Point + Entropy/Bejan + Pressure Drop/Friction + KKT/Analytical Optimality | **0** | خلأ کامل (Virgin Gap = 0) |
| `probe_2_three_component_egm_mcycle` | Counter-flow M-Cycle/Dew-Point + Entropy Generation + Frictional/Pressure Drop + Mass/Diffusive | **0** | خلأ کامل (Virgin Gap = 0) |
| `probe_3_generalized_bejan_iec` | IEC/M-Cycle/Dew-Point + Bejan Number | **0** | خلأ کامل (Virgin Gap = 0) |
| `probe_4_egm_plus_4e_iec` | IEC/M-Cycle/Dew-Point + Entropy Generation + 4E Assessment | **0** | خلأ کامل (Virgin Gap = 0) |

## ۳. آزمون تشابه واژگانی عنوان‌ها در OpenAlex و CrossRef (Jaccard Title Overlap)
> آستانه هشدار تشابه عنوان: `Jaccard >= 0.50`. تمامی کاندیدها بسیار پایین‌تر از آستانه هشدار هستند.

### C1_LOCKED (LOCKED)
- **EN:** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
- **FA:** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **بیشینه تشابه واژگانی (Max Jaccard):** `0.333`

| پایگاه | سال | Jaccard | عنوان نزدیک‌ترین رکورد بازیابی‌شده | DOI / ID |
| --- | --- | --- | --- | --- |
| OpenAlex | 2009 | `0.148` | Analysis of entropy generation in counter-flow premixed hydrogen–air combustion | https://doi.org/10.1016/j.ijhydene.2009.11.080 |
| OpenAlex | 2010 | `0.129` | Effects of hydrogen addition on entropy generation in ultra-lean counter-flow methane-air premixed combustion | https://doi.org/10.1016/j.ijhydene.2010.01.120 |
| OpenAlex | 2011 | `0.071` | Thermodynamic performance assessment of a novel air cooling cycle: Maisotsenko cycle | https://doi.org/10.1016/j.ijrefrig.2011.02.001 |
| OpenAlex | 2017 | `0.061` | A comprehensive analysis of a laboratory scale counter flow wet cooling tower using the first and the second laws of thermodynamics | https://doi.org/10.1016/j.applthermaleng.2017.07.090 |
| OpenAlex | 2011 | `0.061` | First and second thermodynamic-law analyses of hydrogen-air counter-flow diffusion combustion in various combustion modes | https://doi.org/10.1016/j.ijhydene.2011.12.039 |
| CrossRef | 2024 | `0.333` | Local Entropy Generation Analysis of the Counter-Flow Dew-Point Evaporative Coolers | https://doi.org/10.1115/1.4065740 |
| CrossRef | 2024 | `0.320` | Unsteady-state entropy generation analysis of the counter-flow dew-point evaporative coolers | https://doi.org/10.1016/j.applthermaleng.2024.124443 |
| CrossRef | 2025 | `0.258` | Multi-objective optimization of counter-flow dew-point evaporative coolers for multi-scenario applications using non-dominated sorting genetic algorithm II | https://doi.org/10.1016/j.applthermaleng.2024.125292 |
| CrossRef | 2024 | `0.231` | Multi-objective optimization of dew point indirect evaporative coolers for data centers | https://doi.org/10.1016/j.applthermaleng.2024.122425 |
| CrossRef | 2025 | `0.222` | Geometric optimization of multi-perforated dew-point indirect evaporative coolers: A multi-objective approach | https://doi.org/10.1016/j.energy.2025.135084 |

### C2_ALT (ALTERNATIVE)
- **EN:** *Three-Component Thermo-Hydraulic Entropy Generation Minimization and KKT-Pareto Optimization of Counter-Flow Maisotsenko-Cycle Indirect Evaporative Coolers with 4E Assessment*
- **FA:** کمینه‌سازی سه‌مولفه‌ای تولید آنتروپی ترموهیدرولیکی و بهینه‌سازی KKT-پارتو در مبدل‌های تبخیری غیرمستقیم چرخه مایسوتسنکو جریان مخالف همراه با ارزیابی 4E
- **بیشینه تشابه واژگانی (Max Jaccard):** `0.261`

| پایگاه | سال | Jaccard | عنوان نزدیک‌ترین رکورد بازیابی‌شده | DOI / ID |
| --- | --- | --- | --- | --- |
| OpenAlex | 2009 | `0.167` | Analysis of entropy generation in counter-flow premixed hydrogen–air combustion | https://doi.org/10.1016/j.ijhydene.2009.11.080 |
| OpenAlex | 2010 | `0.143` | Effects of hydrogen addition on entropy generation in ultra-lean counter-flow methane-air premixed combustion | https://doi.org/10.1016/j.ijhydene.2010.01.120 |
| OpenAlex | 2011 | `0.125` | Thermodynamic performance assessment of a novel air cooling cycle: Maisotsenko cycle | https://doi.org/10.1016/j.ijrefrig.2011.02.001 |
| OpenAlex | 2009 | `0.087` | Optimization for entransy dissipation minimization in heat exchanger | https://doi.org/10.1007/s11434-009-0299-8 |
| OpenAlex | 2017 | `0.067` | A comprehensive analysis of a laboratory scale counter flow wet cooling tower using the first and the second laws of thermodynamics | https://doi.org/10.1016/j.applthermaleng.2017.07.090 |
| CrossRef | 2015 | `0.227` | Performance study of counter-flow indirect evaporative air coolers | https://doi.org/10.1016/j.enbuild.2015.10.004 |
| CrossRef | 2024 | `0.261` | Local Entropy Generation Analysis of the Counter-Flow Dew-Point Evaporative Coolers | https://doi.org/10.1115/1.4065740 |
| CrossRef | 2024 | `0.250` | Unsteady-state entropy generation analysis of the counter-flow dew-point evaporative coolers | https://doi.org/10.1016/j.applthermaleng.2024.124443 |
| CrossRef | 2016 | `0.250` | Numerical study and optimization of the cross-flow Maisotsenko cycle indirect evaporative air cooler | https://doi.org/10.1016/j.ijheatmasstransfer.2016.08.014 |
| CrossRef | 2017 | `0.200` | Numerical study and performance correlation development on counter-flow indirect evaporative air coolers | https://doi.org/10.1016/j.ijheatmasstransfer.2017.07.109 |

### C3_ALT (ALTERNATIVE)
- **EN:** *Analytical KKT Optimality and Generalized Bejan-Number Analysis of Counter-Flow Dew-Point M-Cycle Evaporative Coolers: Coupled Heat, Mass, and Fluid-Friction Irreversibility*
- **FA:** بهینگی تحلیلی KKT و تحلیل عدد بیژن تعمیم‌یافته در خنک‌کننده‌های تبخیری نقطه شبنم چرخه M جریان مخالف: برگشت‌ناپذیری توأمان گرما، جرم و اصطکاک سیال
- **بیشینه تشابه واژگانی (Max Jaccard):** `0.304`

| پایگاه | سال | Jaccard | عنوان نزدیک‌ترین رکورد بازیابی‌شده | DOI / ID |
| --- | --- | --- | --- | --- |
| OpenAlex | 2009 | `0.115` | Analysis of entropy generation in counter-flow premixed hydrogen–air combustion | https://doi.org/10.1016/j.ijhydene.2009.11.080 |
| OpenAlex | 2017 | `0.100` | A comprehensive analysis of a laboratory scale counter flow wet cooling tower using the first and the second laws of thermodynamics | https://doi.org/10.1016/j.applthermaleng.2017.07.090 |
| OpenAlex | 2013 | `0.100` | Performance Augmentation and Optimization of Aluminum Oxide‐Water Nanofluid Flow in a Two‐Fluid Microchannel Heat Exchanger | https://doi.org/10.1115/1.4025431 |
| OpenAlex | 2010 | `0.065` | Effects of hydrogen addition on entropy generation in ultra-lean counter-flow methane-air premixed combustion | https://doi.org/10.1016/j.ijhydene.2010.01.120 |
| OpenAlex | 2011 | `0.065` | First and second thermodynamic-law analyses of hydrogen-air counter-flow diffusion combustion in various combustion modes | https://doi.org/10.1016/j.ijhydene.2011.12.039 |
| CrossRef | 2024 | `0.304` | Local Entropy Generation Analysis of the Counter-Flow Dew-Point Evaporative Coolers | https://doi.org/10.1115/1.4065740 |
| CrossRef | 2024 | `0.292` | Unsteady-state entropy generation analysis of the counter-flow dew-point evaporative coolers | https://doi.org/10.1016/j.applthermaleng.2024.124443 |
| CrossRef | 2023 | `0.190` | Modeling of Dew-Point Evaporative Coolers | https://doi.org/10.1007/978-3-031-30758-4_4 |
| CrossRef | 2023 | `0.190` | Engineering of Dew-Point Evaporative Coolers | https://doi.org/10.1007/978-3-031-30758-4_3 |
| CrossRef | 2017 | `0.304` | The heat and mass transfer process of the counter-flow dew point evaporative cooler | https://doi.org/10.1016/j.egypro.2017.12.280 |

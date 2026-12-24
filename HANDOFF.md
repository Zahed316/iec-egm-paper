# Research handoff

This repository contains the revised English and Persian research drafts. The submission decision for *Energy* is **major revision**. The published short-core Sobol study and historical replay files are preserved. [Capacity review and decision](docs/capacity_review_revision.md)

## Current results

- Both models now calculate airflow using actual inlet dry-air density. The humid analytical design still gave 678.93 W against an 800 W requirement. All four corrected analytical candidates failed the nonlinear design screens. The shorter moderate-dry example gave 1,519.25 W against 1,500 W required, with 11.77 Pa core pressure drop. It passed on three grids and was independently checked on a fourth. [Design results](data/capacity_review/capacity_designs.json)
- The model overpredicted cooling in 16 of 17 Liu tests by 939.83 W on average. A different airflow assumption increased the bias. The excess modeled temperature drop contributed +1594.54 W on average. The remaining flow and observed-duty reconstruction contributed −654.71 W. Lin supplied two flat-plate pressure endpoints and, in a second paper, paired product and interior temperatures. The profile simulations still slightly exceeded wet-channel saturation. [Liu data](data/capacity_review/liu_capacity.csv) · [Lin data](data/capacity_review/lin_flat_plate.csv)
- The code passed 47 tests and the manuscripts passed 26 checks. The full Sobol audit verified 824 original file hashes and 12,288 production evaluations with zero invalid cases. A fresh capacity run reproduced the three original review data files byte for byte. [Document audit](data/phase5_submission_audit_report.md) · [Published Sobol report](data/qualified_sobol_v1/report.md)

- On the same bounds and minimum duties, the reduced analytical candidates failed nonlinear replay in all four climates. The direct search found feasible points in three climates. A separate cool-dry check delivered 1408.79 W against a 1100 W target. A separate script checked the accepted points and recomputed duty, entropy and pressure. [Design comparison](docs/capacity_review_revision.md#same-inputs-and-design-limits)

## Open before submission

- Obtain Wang’s exact *Energy* paper and compare its governing equations and optimization with this draft. The preview already describes pressure loss in its entropy measure.
- Obtain Liu’s nozzle airflow and air-state records and Lin’s paired workbook measurements. Use measurements that distinguish straight-core and turn losses to strengthen the pressure comparison.
- Gather evidence for packaged power and cost assumptions before making claims about installed performance.

See the [source review](docs/submission_source_review.md) for access outcomes and the [capacity review](docs/capacity_review_revision.md#follow-up-submission-evidence) for the remaining physical limitations.

## Resume here

- [English draft PDF](manuscript/main_en.pdf) · [Persian draft PDF](manuscript/main_fa.pdf) · [Reproduction commands](README.md#reproduce-the-current-drafts)
- [Design-search commands and checkpoint recovery](README.md#reproduce-the-current-drafts) · [Experimental and literature source register](docs/submission_source_review.md)
- [Published Sobol run record](data/qualified_sobol_v1/active_run.json) · [Sobol audit and checkpoint guide](docs/qualified_sobol.md)
- [Project decisions](DECISIONS.md) · [Session milestones](SESSION_LOG.md)

## خلاصهٔ فارسی

نسخه‌های پژوهشی مقاله در این مخزن قرار دارند. ارسال به *Energy* به بازنگری عمده نیاز دارد. با یکسان‌سازی چگالی هوای خشک در ورودی، چهار طرح تحلیلی همچنان در آزمون غیرخطی رد شدند. طرح کوتاه‌تر معتدل خشک ۱۵۱۹٫۲۵ وات در برابر بار ۱۵۰۰ وات فراهم کرد. مقایسهٔ لیو سوگیری ظرفیت را نشان می‌دهد و داده‌های لین بررسی محدود دما و افت فشار را ممکن می‌کنند. متن کامل مقالهٔ وانگ، داده‌های تفصیلی آزمایش و شواهد عملکرد و هزینهٔ سامانهٔ کامل هنوز لازم‌اند. در مقایسهٔ مشترک، جست‌وجوی مستقیم در سه اقلیم طرح پذیرفتنی یافت و پیمایش جداگانه شدنی بودن اقلیم خنک خشک را تأیید کرد. آرشیو تاریخی و اجرای منتشرشدهٔ سوبول حفظ شده‌اند.

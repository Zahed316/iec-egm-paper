# گزارش داوری مستقل برای Energy

تاریخ بررسی ۲۰۲۶-۱۲-۲۳ · [نسخهٔ ثابت main](https://github.com/Zahed316/iec-egm-paper/tree/3894ddc075ff8bbf200d215026ec4747a69d9718) · همهٔ شماره‌خط‌ها مربوط به همین نسخه‌اند. EN و FA در ادامه به فایل‌های `manuscript/main_en.tex` و `manuscript/main_fa.tex` اشاره دارند. شماره‌های eq نام برچسب در سورس‌اند.

## ۱. حکم سردبیری

**Reject در شکل فعلی، با امکان ارسال مجدد پس از بازسازی تحلیل. خطر desk reject بالا است.** آمار پایهٔ تصمیم‌های مجله برای این نوع مقاله در اختیارم نیست. عدد احتمالی ارائه نمی‌کنم. نام و نشانی نمونه هنوز در PDF است. چکیده بر دقت عددی و تقدم روش تأکید می‌کند ولی خطای آزمایش و کسری ظرفیت طرح‌ها را حذف کرده است. مهم‌ترین مانع علمی، مقایسهٔ طرح‌هایی است که بار یکسان را تأمین نمی‌کنند. هیچ‌یک از ۱۷ طرح در دامنهٔ نمونه‌برداری شاهد نیست. حذف دو نقطهٔ مردود در کنترل موضعی نیز انتخاب زانو را عوض می‌کند.

|اقلیم|بار لازم W|خروجی BVP روی طرح KKT، W|کسری نسبت به بار لازم|خروجی طرح مستقل BVP، W|اختلاف آنتروپی گزارش‌شده|
|---|---:|---:|---:|---:|---:|
|Hot-Dry|1800|1641.38|8.81٪|1805.11|21.14٪|
|Moderate-Dry|1500|1448.75|3.42٪|1504.59|5.04٪|
|Humid|800|668.36|16.45٪|802.38|15.04٪|
|Cool-Dry|1100|1062.05|3.45٪|1103.25|6.34٪|

مبنای جدول [خروجی ثبت‌شدهٔ مدل](https://github.com/Zahed316/iec-egm-paper/blob/3894ddc075ff8bbf200d215026ec4747a69d9718/data/phase3_kkt_vs_bvp.json) و محاسبهٔ مستقل (100(1-Q_{BVP@KKT}/Q_{req})) است. این جدول وجود ناسازگاری در شواهد نویسنده را نشان می‌دهد. اعتبار عددی هر حالت جداگانه در بخش ۸ آمده است. نتیجهٔ قابل دفاع فعلی، کاربرد احتمالی KKT برای مقداردهی اولیه و آشکار شدن تضاد هزینه با کارایی است.

## ۲. غربال تشابه

واحد مقایسه یک اثر مستقل است. نسخه‌های پروژه، کپی عنوان خود مقاله و مدخل تکراری یک DOI وارد جدول نشدند. نمونهٔ ۳۵ اثری هدفمند است و رتبه‌بندی جامع جهان نیست. شماره‌ها شناسهٔ انتخاب هستند و پیوسته نیستند. ردیف ۱۲ پایان‌نامه و ۸ مرور است. ردیف‌های ۶، ۱۹، ۲۱، ۲۳ و ۲۴ در OpenAlex مقالهٔ همایش‌اند. ردیف ۲۰ در نمایه preprint و در خود فایل مقالهٔ کنفرانس است. سال در رکوردهای OpenAlex سال انتشار ثبت‌شده در نمایه است و می‌تواند با سال چاپ تفاوت داشته باشد.

**روش خواندن هر عدد** — تمام ستون‌های امتیاز درصد هستند. روش و سطح دسترسی در کل ردیف مشترک است. عنوان و چکیده Jaccard مجموعهٔ واژه‌های انگلیسی با اعداد و بدون حذف stopword هستند. چکیدهٔ هدف شامل Keywords است. کلیدواژه‌های مستقل منبع در صورت نبود فهرست، بررسی نشد. برای «قطعه» فقط متن نمایان ناشر وارد شد و امتیاز چکیده محدود به همان قطعه است. چهار ستون میانی قضاوت محتوایی داور با مقیاس ترتیبی ۰، ۲۵، ۵۰، ۷۵ و ۱۰۰ هستند. این مقیاس به ترتیب بیانگر تفاوت روشن، ارتباط زمینه‌ای، اشتراک جزئی، اشتراک نزدیک و تطابق هستهٔ همان محور است. شواهد ناکافی با «بررسی نشد» مشخص و وزنش از مخرج حذف شد. در این موارد مقایسهٔ مستقیم کل با ردیف‌های کامل معتبر نیست.

- مسئله، وزن ۲۵٪. از کاربرد مجاور تا هدف صریح قانون دوم در M-cycle یا جریان مخالف نقطه شبنم.
- مدل، ۲۰٪. از مدل هندسی دور تا معادلات هم‌ارز انتقال جفت‌شده و تولید آنتروپی سه‌گانه.
- حل، ۲۰٪. از آزمایش یا شبیه‌سازی صرف تا پیمایش پارامتری، بهینه‌سازی چندهدفهٔ دیگر و سرانجام KKT یا ε-constraint هم‌ارز.
- نتایج، ۱۰٪. از یک خروجی فرعی تا چند شاخص مشترک، الگوهای مکانی یا طراحی مشابه و در بالاترین سطح تطابق واقعی نتایج. این شاخص‌ها موضوع خروجی را می‌سنجند. تطابق عدد، منحنی، تصویر و معادله از آنها استنتاج نمی‌شود. بررسی محتوایی جداگانه در ادامه آمده است.
- عنوان ۵٪، چکیده ۱۰٪ و پوشش متن ۱۰٪. کل میانگین وزنی محورهای در دسترس با استفاده از امتیازهای نمایش‌داده‌شده است. وزن‌ها قضاوت داورند. تکرار مفاهیم قانون دوم در سه محور به مطالعات ترمودینامیکی وزن بیشتری می‌دهد. نمرهٔ کل، احتمال سرقت علمی یا اندازهٔ قطعی نوآوری نیست.

**متن** — پیکرهٔ هدف از Abstract تا پیش از References در PDF انگلیسی، با استخراج pypdf و عادی‌سازی NFKC، اتصال شکست کلمه در انتهای سطر و توکن‌های `[a-z0-9]+` ساخته شد. برای هر n از ۵ تا ۸ مجموعهٔ توالی‌های یکتا ساخته شد. درصد متن برابر ۱۰۰ ضرب در مجموع تعداد اشتراک‌ها تقسیم بر مجموع اندازه‌های هدف است. ستون آخر تعداد تطابق‌ها به ترتیب ۵، ۶، ۷، ۸ و جملهٔ کامل است. جمله با نشانهٔ پایان و فاصله تفکیک شد و حداقل ۸ توکن داشت. عنوان منبع داخل آزمون کپی متن نیست. متن کامل یعنی PDF در دسترس و بدنهٔ استخراج‌شده برای جست‌وجو، نه بررسی بصری تمام شکل‌ها. برای چکیده یا قطعه، **متن کامل، معادلات، جداول و شکل‌های خارج از آن بررسی نشد**. نمرهٔ صفر در این موارد فقط برای همان نمونه است. این سنجش مستقل است و خروجی iThenticate یا Turnitin نیست.

|شناسه و مقاله|DOI یا پیوند|سال|عنوان|چکیده|مسئله|مدل|حل|نتایج|متن|کل|دسترسی|تعداد تطابق|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 Full optimal geometric exploration of M-cycle indirect evaporative dewpoint cooler using a substantial experiment-oriented AI algorithm | [10.1016/j.applthermaleng.2024.125125](https://doi.org/10.1016/j.applthermaleng.2024.125125) | 2024 | 7.5 | 10.7 | 75 | 50 | 50 | 50 | 0.0000 | 45.2 | چکیده | 0/0/0/0/0 |
| 2 Optimization of the performance of M-Cycle indirect evaporative cooling via thermodynamic approach | [10.1080/13467581.2023.2183774](https://doi.org/10.1080/13467581.2023.2183774) | 2023 | 8.8 | 9.8 | 100 | 75 | 50 | 75 | 0.0000 | 58.9 | چکیده | 0/0/0/0/0 |
| 3 Local Entropy Generation Analysis of the Counter-Flow Dew-Point Evaporative Coolers | [10.1115/1.4065740](https://doi.org/10.1115/1.4065740) | 2024 | 27.6 | 10.2 | 100 | 75 | بررسی نشد | 75 | 0.0000 | 62.4 | چکیده | 0/0/0/0/0 |
| 4 Analytic approach for the evaporative cooling performance of flat membrane cells | [10.1016/j.ijthermalsci.2021.107205](https://doi.org/10.1016/j.ijthermalsci.2021.107205) | 2021 | 2.9 | 7.1 | 25 | 50 | 50 | 25 | 0.0000 | 29.6 | چکیده | 0/0/0/0/0 |
| 5 Energetic and exergetic performance investigation of a cross-flow regenerative indirect evaporative cooler made up of aluminium plate heat exchangers | [10.1177/09544089231164830](https://doi.org/10.1177/09544089231164830) | 2023 | 10.0 | 9.8 | 50 | 50 | 50 | 75 | 0.0000 | 41.5 | چکیده | 0/0/0/0/0 |
| 6 Mathematical model of indirect evaporative heat exchanger with allowance for the motion mode of the water film | [10.1063/1.5133361](https://doi.org/10.1063/1.5133361) | 2019 | 2.6 | 6.8 | 75 | 50 | بررسی نشد | 25 | 0.0000 | 40.1 | چکیده | 0/0/0/0/0 |
| 7 Experimental and parametric sensitivity analysis of a novel indirect evaporative cooler for greener cooling | [10.1016/j.tsep.2023.101887](https://doi.org/10.1016/j.tsep.2023.101887) | 2023 | 5.4 | 6.6 | 25 | بررسی نشد | 50 | 50 | 0.0000 | 27.7 | چکیده | 0/0/0/0/0 |
| 8 Advances, limitations, and research opportunities in indirect evaporative cooling systems: a systematic and critical literature review | [10.1016/j.applthermaleng.2026.130863](https://doi.org/10.1016/j.applthermaleng.2026.130863) | 2026 | 8.1 | 8.8 | 25 | بررسی نشد | بررسی نشد | بررسی نشد | 0.0000 | 15.1 | چکیده | 0/0/0/0/0 |
| 9 Exergy analysis of two indirect evaporative cooling experimental prototypes | [10.1016/j.aej.2021.09.065](https://doi.org/10.1016/j.aej.2021.09.065) | 2021 | 3.0 | 11.0 | 50 | 50 | 50 | 50 | 0.0000 | 38.8 | چکیده | 0/0/0/0/0 |
| 10 Operational mode optimization of indirect evaporative cooling in hot climates | [10.1016/j.csite.2019.100574](https://doi.org/10.1016/j.csite.2019.100574) | 2020 | 6.1 | 9.7 | 25 | بررسی نشد | 50 | 25 | 0.0000 | 25.0 | چکیده | 0/0/0/0/0 |
| 11 Optimization criteria for the performance of heat and mass transfer in indirect evaporative cooling systems | [10.1007/s11434-011-4903-3](https://doi.org/10.1007/s11434-011-4903-3) | 2012 | 8.1 | 7.7 | 50 | 50 | 50 | 50 | 0.0000 | 38.7 | کامل | 0/0/0/0/0 |
| 12 OPTIMIZATION OF WATER AND ENERGY USE IN INDIRECT EVAPORATIVE COOLING SYSTEM BY CFD | [OpenAlex](https://openalex.org/W2972355942) | 2016 | 8.6 | 9.0 | 25 | 25 | 50 | 25 | 0.0000 | 25.1 | چکیده | 0/0/0/0/0 |
| 13 The energy and exergy analysis on the performance of counter-flow heat and mass exchanger for M-cycle indirect evaporative cooling | [10.2298/tsci171221153w](https://doi.org/10.2298/tsci171221153w) | 2018 | 15.8 | 10.1 | 75 | 75 | 50 | 75 | 0.0000 | 53.0 | چکیده | 0/0/0/0/0 |
| 15 Performance optimization of indirect evaporative cooling heat exchanger with porous copper foam | [10.1063/5.0349674](https://doi.org/10.1063/5.0349674) | 2026 | 2.8 | 10.8 | 50 | 50 | 50 | 25 | 0.0000 | 36.2 | چکیده | 0/0/0/0/0 |
| 17 Study on Irreversible Exergy Destructions of Indirect Evaporative Coolers | [OpenAlex](https://openalex.org/W2369828999) | 2006 | 6.2 | 3.6 | 50 | 50 | 25 | 50 | 0.0000 | 33.2 | چکیده | 0/0/0/0/0 |
| 19 Parametric analysis of a counter-flow dew point evaporative cooler | [10.5109/5909100](https://doi.org/10.5109/5909100) | 2022 | 16.7 | 11.2 | 75 | بررسی نشد | 50 | 75 | 0.0000 | 47.8 | چکیده | 0/0/0/0/0 |
| 20 Analysis on Exergy Efficiency of a Dew Point Evaporative Cooler | [10.46855/energy-proceedings-7087](https://doi.org/10.46855/energy-proceedings-7087) | 2021 | 9.4 | 11.0 | 75 | 50 | 50 | 50 | 0.0000 | 45.3 | کامل | 0/0/0/0/0 |
| 21 The heat and mass transfer process of the counter-flow dew point evaporative cooler | [10.1016/j.egypro.2017.12.280](https://doi.org/10.1016/j.egypro.2017.12.280) | 2017 | 18.8 | 10.8 | 75 | 50 | 25 | 75 | 0.0000 | 43.3 | چکیده | 0/0/0/0/0 |
| 22 Heat Exchanger Improvement of a Counter-Flow Dew Point Evaporative Cooler Through COMSOL Simulations | [10.3390/thermo4040026](https://doi.org/10.3390/thermo4040026) | 2024 | 14.7 | 10.4 | 75 | 50 | 50 | 50 | 0.0000 | 45.5 | چکیده | 0/0/0/0/0 |
| 23 Performance Investigation and Energy Saving Analysis of Novel Geometry Counter Flow Dew Point Evaporative Cooler | [10.1115/imece-india2025-160712](https://doi.org/10.1115/imece-india2025-160712) | 2025 | 17.6 | 10.0 | 75 | بررسی نشد | 50 | 50 | 0.0000 | 44.5 | چکیده | 0/0/0/0/0 |
| 24 Optimizing a dew point evaporative cooler in data center applications | [10.1088/1755-1315/1372/1/012090](https://doi.org/10.1088/1755-1315/1372/1/012090) | 2024 | 12.9 | 8.3 | 75 | 50 | 75 | 50 | 0.0000 | 50.2 | چکیده | 0/0/0/0/0 |
| 25 Analysis and multi-response optimization of two dew point cooler configurations using the desirability function approach | [10.1016/j.egyr.2021.08.128](https://doi.org/10.1016/j.egyr.2021.08.128) | 2021 | 10.8 | 10.8 | 75 | 50 | 75 | 50 | 0.0000 | 50.4 | چکیده | 0/0/0/0/0 |
| 26 Exergy, economic, and water consumption perspectives in the comparative assessment of inlet air cooling methods | [10.1016/j.ijft.2025.101292](https://doi.org/10.1016/j.ijft.2025.101292) | 2025 | 8.1 | 9.3 | 25 | بررسی نشد | بررسی نشد | 50 | 0.0000 | 21.0 | چکیده | 0/0/0/0/0 |
| 27 Optimization of the counter-flow heat and mass exchanger for M-Cycle indirect evaporative cooling assisted with entropy analysis | [10.1016/j.energy.2019.01.099](https://doi.org/10.1016/j.energy.2019.01.099) | 2019 | 18.9 | 7.7 | 100 | 75 | 50 | 75 | 0.0000 | 59.2 | قطعه | 0/0/0/0/0 |
| 28 Unsteady-state entropy generation analysis of the counter-flow dew-point evaporative coolers | [10.1016/j.applthermaleng.2024.124443](https://doi.org/10.1016/j.applthermaleng.2024.124443) | 2024 | 26.7 | 7.8 | 100 | 75 | بررسی نشد | 75 | 0.0000 | 62.0 | قطعه | 0/0/0/0/0 |
| 29 Multi-objective optimization of counter-flow dew-point evaporative coolers for multi-scenario applications using non-dominated sorting genetic algorithm II | [10.1016/j.applthermaleng.2024.125292](https://doi.org/10.1016/j.applthermaleng.2024.125292) | 2025 | 21.6 | 1.9 | 75 | 50 | 75 | بررسی نشد | 0.0000 | 50.0 | قطعه | 0/0/0/0/0 |
| 30 Experimental and numerical investigation of a high-efficiency dew-point evaporative cooler | [10.1016/j.enbuild.2019.05.038](https://doi.org/10.1016/j.enbuild.2019.05.038) | 2019 | 12.1 | 8.7 | 75 | 75 | 50 | 75 | 0.0000 | 52.7 | کامل | 0/0/0/0/0 |
| 31 The enhanced dew-point evaporative cooling with a macro-roughened structure | [10.1016/j.ijheatmasstransfer.2023.124898](https://doi.org/10.1016/j.ijheatmasstransfer.2023.124898) | 2023 | 9.1 | 10.0 | 50 | 50 | 50 | 50 | 0.0000 | 39.0 | چکیده | 0/0/0/0/0 |
| 32 Experimental Study on the Performance of a Dew-Point Evaporative Cooling System with a Nanoporous Membrane | [10.3390/en15072592](https://doi.org/10.3390/en15072592) | 2022 | 8.1 | 10.9 | 50 | بررسی نشد | 50 | 50 | 0.0000 | 36.2 | چکیده | 0/0/0/0/0 |
| 33 Experimental Investigation on the Cooling Performance of a Counterflow Dew Point Evaporative Cooler | [10.29109/gujsc.1037675](https://doi.org/10.29109/gujsc.1037675) | 2022 | 8.6 | 8.6 | 75 | بررسی نشد | 50 | 50 | 0.0000 | 43.8 | چکیده | 0/0/0/0/0 |
| 34 Performance prediction for modified design of dew point evaporative cooler for air cooling | [10.1080/14484846.2022.2140476](https://doi.org/10.1080/14484846.2022.2140476) | 2022 | 8.8 | 10.1 | 50 | 50 | 50 | 50 | 0.0000 | 39.0 | چکیده | 0/0/0/0/0 |
| 35 Comparative Study on the Performance of Atomization and Falling-Film Dew-Point Evaporative Coolers | [10.3390/pr14152470](https://doi.org/10.3390/pr14152470) | 2026 | 14.7 | 10.4 | 50 | بررسی نشد | 50 | 50 | 0.0000 | 36.6 | چکیده | 0/0/0/0/0 |
| 36 Experimental study of an innovative counter-flow dew-point indirect evaporative cooler with polymer composite membrane | [10.1093/ijlct/ctaf122](https://doi.org/10.1093/ijlct/ctaf122) | 2025 | 13.9 | 9.6 | 75 | بررسی نشد | 25 | 50 | 0.0000 | 38.0 | چکیده | 0/0/0/0/0 |
| 37 Study on performance of perforated dew point indirect evaporative coolers | [10.1038/s41598-025-85253-2](https://doi.org/10.1038/s41598-025-85253-2) | 2025 | 12.9 | 9.5 | 75 | 50 | 50 | 50 | 0.0000 | 45.3 | چکیده | 0/0/0/0/0 |
| 38 Experimental performance of a new mixed-flow two-stage regenerative indirect evaporative cooler | [10.1016/j.enbuild.2025.116431](https://doi.org/10.1016/j.enbuild.2025.116431) | 2025 | 8.6 | 13.1 | 50 | بررسی نشد | 25 | 50 | 0.0000 | 30.3 | چکیده | 0/0/0/0/0 |

تعداد n-gramهای یکتای هدف به‌ترتیب ۷۰۷۷، ۷۱۸۴، ۷۲۴۲ و ۷۲۸۰ و تعداد جمله‌های واجد شرط ۱۶۸ بود. در این استخراج هیچ اشتراک دقیق ۵ تا ۸ توکنی در نمونهٔ بدنه یافت نشد. در کنترل تکمیلی ۵‌تایی روی بدنهٔ TeX نیز تطابقی نبود. نسخهٔ Markdown انگلیسی با Liu شش پنجرهٔ مشترک ۵‌تایی داشت که به رشتهٔ DOI منبع مربوط بودند. این شناسه‌ها در امتیاز بدنهٔ PDF لحاظ نشدند. این نتیجه به پوشش متن و خرابی استخراج دو ستون حساس است. برای بازتولید، هستهٔ شمارش پس از آماده‌سازی توکن‌ها چنین است.

~~~python
def grams(words, n):
    return set(zip(*(words[i:] for i in range(n))))
A = [grams(target, n) for n in range(5, 9)]
B = [grams(source, n) for n in range(5, 9)]
hits = [len(a & b) for a, b in zip(A, B)]
coverage = 100 * sum(hits) / sum(map(len, A))
~~~

**شواهد مبنای نمرات مفهومی** — هر شناسه به منبع همان ردیف پیوند دارد. برای مطالعهٔ تجربی که دربارهٔ معادلاتش اطلاعات کافی نداریم، خانهٔ مدل خالی از نمره است. هم‌پوشانی جدول‌ها و تصاویر خارج از نمونهٔ در دسترس بررسی نشد.

|شناسه|شاهد و تفاوت اصلی|
|---|---|
| [1](https://doi.org/10.1016/j.applthermaleng.2024.125125) | جست‌وجوی هندسه M-cycle با مدل تحلیلی و ML در شرایط ورودی ثابت |
| [2](https://doi.org/10.1080/13467581.2023.2183774) | هدف بهبود ترمودینامیکی M-cycle با عدد تولید آنتروپی و تغییر نسبت تأمین هوا |
| [3](https://doi.org/10.1115/1.4065740) | آنتروپی موضعی دستگاه جریان مخالف در لایه‌ها و کل، با مدل ریاضی |
| [4](https://doi.org/10.1016/j.ijthermalsci.2021.107205) | سلول تخت غشایی، تحلیل و آزمایش فاصله و دبی |
| [5](https://doi.org/10.1177/09544089231164830) | اگزرژی دستگاه بازیافتی متقاطع، شبیه‌سازی در MATLAB و مقایسه با تراکم بخار |
| [6](https://doi.org/10.1063/1.5133361) | مدل جریان فیلم روی دیواره و ضریب انتقال در چرخه M |
| [7](https://doi.org/10.1016/j.tsep.2023.101887) | آزمون و حساسیت افت دما، COP و بازده حباب مرطوب |
| [8](https://doi.org/10.1016/j.applthermaleng.2026.130863) | مرور فناوری، هندسه و مواد، فاقد مبنای کافی برای نمرهٔ روش عددی |
| [9](https://doi.org/10.1016/j.aej.2021.09.065) | تخریب اگزرژی دو نمونه در ۱۶ حالت، اثر فاصلهٔ صفحات |
| [10](https://doi.org/10.1016/j.csite.2019.100574) | انتخاب وضعیت کار هواساز برای کاهش مصرف و کربن |
| [11](https://doi.org/10.1007/s11434-011-4903-3) | معیار اگزرژی و entransy در تنظیم توزیع جریان و سطح برای بیشینه‌سازی ظرفیت |
| [12](https://openalex.org/W2972355942) | پایان‌نامهٔ CFD با هندسهٔ کویل و تحلیل پارامتری آب و انرژی |
| [13](https://doi.org/10.2298/tsci171221153w) | مدل انرژی و اگزرژی جریان مخالف M-cycle و اثر دما و رطوبت |
| [15](https://doi.org/10.1063/5.0349674) | مدل انتقال جفت‌شده در فوم مسی متخلخل و مقایسه شار |
| [17](https://openalex.org/W2369828999) | تحلیل اتلاف اگزرژی و تبدیل انرژی در سه فرایند با CFD |
| [19](https://doi.org/10.5109/5909100) | پیمایش طول، ارتفاع، سرعت و نسبت جریان در هندسهٔ هدف |
| [20](https://doi.org/10.46855/energy-proceedings-7087) | محاسبهٔ اگزرژی حرارتی و شیمیایی کانال‌ها و پاسخ به شرایط هوا |
| [21](https://doi.org/10.1016/j.egypro.2017.12.280) | توزیع اندازه‌گیری‌شدهٔ دما و رطوبت دو جریان و فیلم، استخراج ضرایب |
| [22](https://doi.org/10.3390/thermo4040026) | هندسه و اقلیم مشترک، شبیه‌سازی COMSOL با جریان آشفته |
| [23](https://doi.org/10.1115/imece-india2025-160712) | مقایسهٔ آرایش صفحات با کارایی حباب مرطوب و نقطه شبنم و برآورد انتشار |
| [24](https://doi.org/10.1088/1755-1315/1372/1/012090) | مدل عددی اعتبارسنجی‌شده، پاسخ سطح و الگوریتم ژنتیک برای سه شاخص |
| [25](https://doi.org/10.1016/j.egyr.2021.08.128) | دو پیکربندی، تجمیع با تابع مطلوبیت، GenOpt و مقایسه مصرف آب |
| [26](https://doi.org/10.1016/j.ijft.2025.101292) | سرمایش هوای ورودی نیروگاه، اشتراک در اگزرژی، هزینه و آب |
| [27](https://doi.org/10.1016/j.energy.2019.01.099) | مدل ترمودینامیکی جریان مخالف، آنتروپی و توصیهٔ ابعادی و نسبت جریان |
| [28](https://doi.org/10.1016/j.applthermaleng.2024.124443) | اتلاف گذرای لایه‌های هوا، صفحه و فیلم و اثر شرایط ورودی |
| [29](https://doi.org/10.1016/j.applthermaleng.2024.125292) | بهینه‌سازی چندهدفهٔ جریان مخالف با NSGA-II، اهداف دقیق از قطعه تعیین نشد |
| [30](https://doi.org/10.1016/j.enbuild.2019.05.038) | مدل دوبعدی و آزمون، اثر صفحه و دبی آب، داده‌های مرجع مشترک |
| [31](https://doi.org/10.1016/j.ijheatmasstransfer.2023.124898) | سطح زبرشده و CFD انتقال جرم و حرارت با اعتبارسنجی |
| [32](https://doi.org/10.3390/en15072592) | غشای نانوحفره، تغییر دما و رطوبت و سرعت در آزمون |
| [33](https://doi.org/10.29109/gujsc.1037675) | آزمایش جریان مخالف با چند دما و رطوبت ورودی |
| [34](https://doi.org/10.1080/14484846.2022.2140476) | مدل عددی اصلاح هندسه با تغییر شرایط ورودی و ابعاد |
| [35](https://doi.org/10.3390/pr14152470) | مقایسهٔ تجربی پاشش و فیلم ریزان با تغییر دما و سرعت |
| [36](https://doi.org/10.1093/ijlct/ctaf122) | آزمون جریان مخالف دوگانه با غشای مرکب، اثربخشی و COP |
| [37](https://doi.org/10.1038/s41598-025-85253-2) | مقایسهٔ صفحات سوراخ‌دار با حالت مرجع و تغییر اندازه و هوای ورودی |
| [38](https://doi.org/10.1016/j.enbuild.2025.116431) | دستگاه بازیافتی دومرحله‌ای با جریان ترکیبی و سطح فتیله‌ای |

**کنترل محتوایی فراتر از واژه‌ها**

- در [ردیف ۱۱، متن کامل](https://link.springer.com/content/pdf/10.1007/s11434-011-4903-3.pdf) توزیع جریان و سطح، ظرفیت، بازده اگزرژی و مقاومت مبتنی بر entransy در شکل‌های ۵ تا ۷ مطرح‌اند. ارتباط با مقاله در انتخاب معیار طراحی است. برای انتساب دستگاه KKT مرطوب شواهدی به دست نیامد.
- در [ردیف ۲۰، بخش ۲ و جدول ۱](https://www.energy-proceedings.org/wp-content/uploads/enerarxiv/1607086414.pdf) تفکیک اگزرژی حرارتی و شیمیایی دو کانال و ورودی مکانیکی فن و پمپ با بحث CV-System مرتبط است. جدول در سه دمای ورودی تنظیم شده و با جدول سناریوی تجهیزات این مقاله کارکرد متفاوتی دارد. سال رویداد روی PDF، ۲۰۲۰ است.
- [ردیف ۳۰، صفحات ۱۲۶ و ۱۲۷](https://zenodo.org/records/3588290) منشأ مستقیم داده‌های تجربی است. بازاستفاده در جدول EN:342–345 با استناد انجام شده است. شکل‌های ۱۰ و ۱۱ گذرا هستند و شکل ۱۲ هندسه‌ها را مقایسه می‌کند. هیچ امتیاز شباهت تصویری از کپشن‌ها استخراج نشده است.
- [ردیف ۲](https://doi.org/10.1080/13467581.2023.2183774) با ۶۷۵۰ فرایند، عدد تولید آنتروپی، کارایی نقطه شبنم و نسبت هوای تحویلی را هم‌زمان بررسی می‌کند. این پیشینه در فهرست منابع فعلی غایب است. [ردیف ۱۳](https://doi.org/10.2298/tsci171221153w) نیز تفاوت بهترین عملکرد حرارتی و ترمودینامیکی را مطرح می‌کند. [اصلاحیه](https://doi.org/10.2298/TSCI190416139E) باید همراه آن خوانده شود.
- در [ردیف ۱](https://doi.org/10.1016/j.applthermaleng.2024.125125) فضای هندسه با ML بررسی شده و در [ردیف ۲۴](https://doi.org/10.1088/1755-1315/1372/1/012090) مدل پاسخ و الگوریتم ژنتیک سه خروجی را هدف قرار می‌دهند. وجه تمایز قابل آزمون این مقاله، عملکرد حل مقید در بار و بودجهٔ ارزیابی یکسان است.

## ۳. موارد پرخطر در انتساب علمی

عبارت‌های زیر برای نشان دادن خطر انتساب یا تعمیم آمده‌اند. شواهد کافی برای اتهام رونویسی ندارم.

|محل و نقل کوتاه مقاله|نقل کوتاه منبع|اصلاح|
|---|---|---|
|EN:34 «ablation against the two-term framework of Wang et al.»|[Wang، پیش‌نمایش ناشر](https://www.sciencedirect.com/science/article/abs/pii/S0360544219301197) «the channel gap should be controlled to 3–5 mm»|نتیجهٔ ۱٫۵ میلی‌متر خروجی مدل داخلی است. بنویسید «We compared two entropy objectives on the same channel-gap grid, using identical flow solutions.» در اسکریپت ۰۷ سطرهای ۲۸۳–۳۱۰ کمینه روی شبکه انتخاب می‌شود. فیلتر فشار در این پیمایش وجود ندارد.|
|EN:330 «directly matching the adiabatic film assumption»|[Liu، ص ۱۲۶](https://zenodo.org/records/3588290) «decreased to a minimum and then increased again»|بنویسید «The pump-off minimum provides a transient comparison under residual wetting.»|
|EN:116 «six mutually exclusive active-set regimes»|[کد خود پروژه، سطر ۳۴۹](https://github.com/Zahed316/iec-egm-paper/blob/3894ddc075ff8bbf200d215026ec4747a69d9718/src/iec_egm/kkt_analytical.py#L346) «Box/Geometric Bound Active»|شش برچسب با ترتیب اولویت را تعریف کنید و تمام قیود فعال هر جواب را جداگانه بدهید.|
|EN:90 «water-energy-exergy-economic (4E)»|[عنوان Kousar](https://doi.org/10.1016/j.jobe.2021.103466) «Energy, Exergy, Economic, Environmental»|آب را شاخص مکمل بنویسید. در کل مقاله یک تعریف ثابت از 4E بدهید.|

**شاهدی که ادعای مبنا را تغییر می‌دهد.** در [متن نمایه‌شدهٔ خود ناشر](https://www.sciencedirect.com/science/article/pii/S0360544219301197) برای Wang عبارت «combined influence of heat and mass transfer and pressure drop» صریح است. این جمله دربارهٔ قابلیت عدد تولید آنتروپی است. بدون دستگاه معادلات نمی‌توان وجود یا حذف سهم موضعی اصطکاک در پیاده‌سازی آنان را تعیین کرد. در جدول مقایسهٔ EN:103 خانهٔ Wang باید «تفکیک محلی بررسی نشد» باشد. معرفی اثر به‌عنوان مدل دوجزئی قطعی، حتی با درج محدودیت دسترسی، توجیه ندارد.

## ۴. رأی دربارهٔ نوآوری

|ادعا|رأی|حد قابل دفاع|
|---|---|---|
|EGM سه‌مؤلفه‌ای|تا حدی جدید|[تحلیل انتقال هم‌زمان](https://www.mdpi.com/1099-4300/8/1/1) هر سه منشأ را در محفظه بررسی کرده است. [Wang](https://doi.org/10.1016/j.energy.2019.01.099)، [بهینه‌سازی تولید آنتروپی M-cycle](https://doi.org/10.1080/13467581.2023.2183774)، [تحلیل موضعی](https://doi.org/10.1115/1.4065740) و [تحلیل ناپایا](https://doi.org/10.1016/j.applthermaleng.2024.124443) تقدم کلی تحلیل قانون دوم را رد می‌کنند. تفکیک سازگار در هندسه و بسته‌بندی خاص، نامزد سهم تازه است. حذف اصطکاک در همهٔ پیشینیان احراز نشد.|
|شش رژیم KKT|تا حدی جدید، موقت|[بهینه‌سازی چندهدفهٔ موجود](https://doi.org/10.1016/j.applthermaleng.2024.125292) از NSGA-II استفاده می‌کند. در جست‌وجوی حاضر معادل دقیق طبقه‌بندی نویسندگان پیدا نشد. تقدم تاریخی اثبات نشده است. KKT سطح اول دستگاهی غیرخطی با حل عددی است.|
|Be_th*=0.50|اصل موازنه قبلاً انجام‌شده، کاربرد خاص تا حدی جدید|[مطالعهٔ کلاسیک مبدل جریان مخالف](https://doi.org/10.1115/1.3450705) افت فشار و اختلاف دما را با هم بهینه می‌کند. [مرور Bejan](https://doi.org/10.1063/1.362674) زمینهٔ EGM را می‌دهد. [نمونهٔ کاربرد Be](https://doi.org/10.18280/ijcmem.110305) بین برابری دو سهم و بهینه فرق می‌گذارد. سندی برای نسبت دادن همین قضیهٔ M-cycle به Bejan پیدا نکردم.|
|بهینه‌سازی 4E|ارزیابی 4E قبلاً انجام‌شده، ترکیب دومرحله‌ای تا حدی جدید|[Kousar](https://doi.org/10.1016/j.jobe.2021.103466) مقایسهٔ چهارگانه و [Li](https://doi.org/10.1016/j.applthermaleng.2024.125292) بهینه‌سازی چندهدفه را پوشش می‌دهند. این مقاله روی دو هدف فیزیکی جبهه می‌سازد و سپس 4E را می‌سنجد. «4E optimization» توصیف درستی از الگوریتم جاری نیست.|

**آزمون مستقل ادعای نیم.** در حد جریان آرام توسعه‌یافته، دیوارهٔ نازک با مقاومت ناچیز، ظرفیت متوازن و NTU بزرگ، اشباع خطی و کران‌های غیرفعال، با سطح پیشانی، سرعت پیشانی و طول ثابت، باید نشان داد که ضرایب مثبت A و B مستقل از H هستند. اگر تابع به صورت زیر باشد،

$$S=A H^p+B H^{-q},\qquad p,q>0,$$

در نقطهٔ ایستای داخلی داریم $pS_{tr}=qS_{fr}$ و بنابراین $Be_{th}=q/(p+q)$. با $p=q=2$ سهم‌ها برابر، $H^*=(B/A)^{1/4}$ و مشتق دوم $2A+6B/H^4>0$ است. پس مقدار نیم مستقیماً از تقارن توان‌ها می‌آید. در کد، وقتی  $C^*=1$ ، با جایگذاری (ε=N/(1+N)) و (ψ_{diff}=1-ψ_{sens})، تابع انتقال به (ψ_{diff}^2 N/(1+ψ_{diff}N)^2) می‌رسد. شرط عملی $ψ_{diff}N\gg1$ را برای طرح‌های واقعی گزارش کنید. اعتبار این کاهش، حفظ قید ظرفیت حین تغییر H و دامنهٔ خطای آن سهم علمی محتمل‌اند. افزایش یک‌طرفهٔ Be در حالت عمومی از این جبر نتیجه نمی‌شود.

## ۵. کنترل تک‌تک منابع

برای هر DOI، رکورد مستقل Crossref را با DOI، توالی کامل family و given، سال published و عنوان BibTeX پس از یکسان‌سازی حروف، اعراب و نشانه‌ها مقایسه کردم. ۳۲ شناسه برگشتند. در عنوان Tsilingiris تنها تفاوت نماد درجه در TeX بود. «مطابق» صرفاً این چهار میدان را پوشش می‌دهد. کلید BibTeX جانشین نام نویسنده نیست. در ستون آخر هر جا فقط عنوان یا چکیده ذکر شده، تأیید معادله و اعداد خارج از آن **بررسی نشد**.

|کلید و DOI|سال|عنوان ثبت‌شده|فراداده|پشتیبانی از انتساب|
|---|---:|---|---|---|
|[Wang2019](https://doi.org/10.1016/j.energy.2019.01.099) · 10.1016/j.energy.2019.01.099|2019|Optimization of the counter-flow heat and mass exchanger for M-Cycle indirect evaporative cooling assisted with entropy analysis|مطابق|پیش‌نمایش ناشر مؤید بهینه‌سازی پارامتری است. ساختار دقیق دوترمی بررسی نشد.|
|[Ren2006](https://doi.org/10.1016/j.ijheatmasstransfer.2005.08.019) · 10.1016/j.ijheatmasstransfer.2005.08.019|2006|An analytical model for the heat and mass transfer processes in indirect evaporative cooling with parallel/counter flow configurations|تطابق با Crossref، وارونگی نام|[رکورد دانشگاه](https://research.polyu.edu.hk/en/publications/an-analytical-model-for-the-heat-and-mass-transfer-processes-in-i/) و [ناشر](https://www.sciencedirect.com/science/article/pii/S0017931005005430) نشان می‌دهند تفکیک نام در BibTeX و Crossref وارونه است. برای اصلاح در مولد از Ren, Chengqin and Yang, Hongxing استفاده شود. عنوان از مدل موازی و مخالف پشتیبانی می‌کند.|
|[Kloppers2005](https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004) · 10.1016/j.ijheatmasstransfer.2004.09.004|2005|A critical investigation into the heat and mass transfer analysis of counterflow wet-cooling towers|مطابق|عنوان درباره برج خنک‌کن است. صورت Lewis factor و انتقال آن به فیلم این دستگاه بررسی نشد.|
|[Cui2014](https://doi.org/10.1016/j.enconman.2014.08.056) · 10.1016/j.enconman.2014.08.056|2014|Fundamental formulation of a modified LMTD method to study indirect evaporative heat exchangers|مطابق|عنوان مؤید روش LMTD اصلاح‌شده است. پشتیبانی از ادعای آزمایش مستقل بررسی نشد.|
|[Lin2018](https://doi.org/10.1016/j.apenergy.2018.02.120) · 10.1016/j.apenergy.2018.02.120|2018|On the fundamental heat and mass transfer analysis of the counter-flow dew point evaporative cooler|مطابق|عنوان با انتقال گرما و جرم جریان مخالف مرتبط است. معادله‌های موضعی بررسی نشد.|
|[Maranzana2004](https://doi.org/10.1016/j.ijheatmasstransfer.2004.04.016) · 10.1016/j.ijheatmasstransfer.2004.04.016|2004|Mini- and micro-channels: influence of axial conduction in the walls|مطابق|عنوان مؤید رسانش محوری است. تعریف طول مشخصه و آستانه ۰٫۰۱ بررسی نشد.|
|[Buck1981](https://doi.org/10.1175/1520-0450%281981%29020%3C1527%3Anefcvp%3E2.0.co;2) · 10.1175/1520-0450(1981)020&lt;1527:nefcvp&gt;2.0.co;2|1981|New Equations for Computing Vapor Pressure and Enhancement Factor|مطابق|عنوان مؤید فشار بخار است. ضرایب دقیق نسخهٔ Buck و دامنهٔ دما بررسی نشد.|
|[Tsilingiris2008](https://doi.org/10.1016/j.enconman.2007.09.015) · 10.1016/j.enconman.2007.09.015|2008|Thermophysical and transport properties of humid air at temperature range between 0 and 100°C|مطابق|عنوان مؤید خواص هوای مرطوب است. منشأ هر چهار تابع به‌ویژه D_va بررسی نشد.|
|[Moshari2017](https://doi.org/10.1016/j.enbuild.2017.05.080) · 10.1016/j.enbuild.2017.05.080|2017|Analytical estimation of pressure drop in indirect evaporative coolers for power reduction|مطابق|عنوان مستقیماً افت فشار IEC را پوشش می‌دهد. مقدار ضرایب جزئی بررسی نشد.|
|[Muzychka2009](https://doi.org/10.1115/1.4000377) · 10.1115/1.4000377|2009|Pressure Drop in Laminar Developing Flow in Noncircular Ducts: A Scaling and Modeling Approach|مطابق|چکیده درباره جریان در حال توسعه است. مقدار دقیق f_F Re و شرایط حدی بررسی نشد.|
|[Muzychka2004](https://doi.org/10.1115/1.1643752) · 10.1115/1.1643752|2004|Laminar Forced Convection Heat Transfer in the Combined Entry Region of Non‐Circular Ducts|مطابق|چکیده درباره ناحیه ورودی است. Nu=7.54 برای شرط مرزی مقاله بررسی نشد.|
|[Shah2003](https://doi.org/10.1002/9780470172605) · 10.1002/9780470172605|2003|Fundamentals of Heat Exchanger Design|مطابق|کتاب مرجع طراحی مبدل است. استناد به بسته‌بندی خاص نیازمند فصل و صفحه است.|
|[Ham2016](https://doi.org/10.1016/j.energy.2016.02.019) · 10.1016/j.energy.2016.02.019|2016|DPHX (dew point evaporative heat exchanger): System design and performance analysis|مطابق|عنوان طراحی و عملکرد DPHX را پوشش می‌دهد. ضرایب هیدرولیکی بررسی نشد.|
|[Bejan1996](https://doi.org/10.1063/1.362674) · 10.1063/1.362674|1996|Entropy generation minimization: The new thermodynamics of finite-size devices and finite-time processes|مطابق|چکیده از چارچوب EGM پشتیبانی می‌کند. انتساب شرط نیم برای کانال مرطوب تأیید نشد.|
|[Qureshi2003](https://doi.org/10.1002/er.933) · 10.1002/er.933|2003|Application of exergy analysis to various psychrometric processes|مطابق|چکیده پشتیبان اگزرژی سایکرومتریک است. تجزیهٔ محلی سه‌گانه بررسی نشد.|
|[Chengqin2002](https://doi.org/10.1016/s0360-1323%2801%2900104-4) · 10.1016/s0360-1323(01)00104-4|2002|Principles of exergy analysis in HVAC and evaluation of evaporative cooling schemes|تطابق با Crossref، نام مشکوک|[صفحهٔ ناشر](https://www.sciencedirect.com/science/article/pii/S0360132301001044) از تحلیل HVAC پشتیبانی می‌کند. احتمال وارونگی سه نام خانوادگی Ren، Li و Tang را با رکورد دانشگاهی بررسی کنید. تغییر قطعی بدون شناسهٔ نویسندگان توصیه نمی‌شود. قرارداد مرجع بررسی نشد.|
|[Yang2024a](https://doi.org/10.1115/1.4065740) · 10.1115/1.4065740|2024|Local Entropy Generation Analysis of the Counter-Flow Dew-Point Evaporative Coolers|مطابق|چکیده مؤید توزیع محلی آنتروپی است. حضور یا غیاب سهم اصطکاک بررسی نشد.|
|[Kousar2022](https://doi.org/10.1016/j.jobe.2021.103466) · 10.1016/j.jobe.2021.103466|2022|Energy, Exergy, Economic, Environmental (4Es) comparative performance evaluation of dewpoint evaporative cooler configurations|مطابق|پیش‌نمایش و عنوان مؤید 4E است. آب عنوان یکی از چهار محور نیست. اعداد تعرفه بررسی نشد.|
|[Caliskan2012](https://doi.org/10.1016/j.enbuild.2012.03.024) · 10.1016/j.enbuild.2012.03.024|2012|Exergoeconomic, enviroeconomic and sustainability analyses of a novel air cooler|مطابق|عنوان مؤید تحلیل اقتصادی و محیطی است. انتساب راندمان‌های فن و موتور بررسی نشد.|
|[Farahani2012](https://doi.org/10.1016/j.energy.2012.01.075) · 10.1016/j.energy.2012.01.075|2012|Exergy analysis of evaporative cooling to select the optimum system in diverse climates|مطابق|عنوان بررسی اقلیم‌ها را تأیید می‌کند. تعریف دقیق حالت مرده و آب جبرانی بررسی نشد.|
|[Caliskan2011](https://doi.org/10.1016/j.ijrefrig.2011.02.001) · 10.1016/j.ijrefrig.2011.02.001|2011|Thermodynamic performance assessment of a novel air cooling cycle: Maisotsenko cycle|مطابق|عنوان درباره چرخه است. استناد برای رشد تقاضای جهانی برق و حالت مرده دقیق نیازمند شاهد جداست.|
|[Jamil2017](https://doi.org/10.1016/j.energy.2017.08.053) · 10.1016/j.energy.2017.08.053|2017|Design and analysis of a forward feed multi-effect mechanical vapor compression desalination system: An exergo-economic approach|مطابق|موضوع نمک‌زدایی است. این مقالهٔ ۲۰۱۷ نمی‌تواند مشاهدهٔ تاریخی CEPCI سال ۲۰۲۴ را تأیید کند. روش و عدد پایه بررسی نشد.|
|[Zare2025](https://doi.org/10.1016/j.ijft.2025.101292) · 10.1016/j.ijft.2025.101292|2025|Exergy, economic, and water consumption perspectives in the comparative assessment of inlet air cooling methods|مطابق|چکیده درباره هوای ورودی نیروگاه سیکل ترکیبی است. شاهد مستقیم هزینهٔ IEC ساختمانی نیست.|
|[Riangvilaikul2010](https://doi.org/10.1016/j.enbuild.2009.10.034) · 10.1016/j.enbuild.2009.10.034|2010|An experimental study of a novel dew point evaporative cooling system|مطابق|عنوان آزمایش نقطه شبنم را تأیید می‌کند. هندسهٔ تک‌طرفه بررسی نشد.|
|[Lin2016](https://doi.org/10.1016/j.enconman.2015.11.059) · 10.1016/j.enconman.2015.11.059|2016|Study on dew point evaporative cooling system with counter-flow configuration|مطابق|عنوان مؤید دستگاه جریان مخالف است. معادله و سطر آزمایشی بررسی نشد.|
|[Pakari2019](https://doi.org/10.1016/j.ijrefrig.2019.01.013) · 10.1016/j.ijrefrig.2019.01.013|2019|Comparison of 1D and 3D heat and mass transfer models of a counter flow dew point evaporative cooling system: Numerical and experimental study|مطابق|عنوان مقایسهٔ مدل‌های 1D و 3D است. منشأ داده تجربی بررسی نشد.|
|[Xu2017](https://doi.org/10.1016/j.apenergy.2017.06.095) · 10.1016/j.apenergy.2017.06.095|2017|Experimental investigation of a super performance dew point air cooler|مطابق|عنوان آزمایش را پشتیبانی می‌کند. جدول و شرایط مرزی بررسی نشد.|
|[Liu2019](https://doi.org/10.1016/j.enbuild.2019.05.038) · 10.1016/j.enbuild.2019.05.038|2019|Experimental and numerical investigation of a high-efficiency dew-point evaporative cooler|مطابق|متن کامل و جدول‌ها بررسی شد. تفسیر حالت پایای pump-off مردود است.|
|[Sajjad2021](https://doi.org/10.1016/j.icheatmasstransfer.2021.105140) · 10.1016/j.icheatmasstransfer.2021.105140|2021|A review of recent advances in indirect evaporative cooling technology|مطابق|عنوان مرور IEC را پشتیبانی می‌کند. دادهٔ تقاضای برق جهانی بررسی نشد.|
|[Anisimov2014](https://doi.org/10.1016/j.energy.2014.08.055) · 10.1016/j.energy.2014.08.055|2014|Performance investigation of a M (Maisotsenko)-cycle cross-flow heat exchanger used for indirect evaporative cooling|مطابق|عنوان صریحاً cross-flow است. استناد برای هندسه counter-flow محدود شود.|
|[Yang2024b](https://doi.org/10.1016/j.applthermaleng.2024.124443) · 10.1016/j.applthermaleng.2024.124443|2024|Unsteady-state entropy generation analysis of the counter-flow dew-point evaporative coolers|مطابق|قطعه ناشر مؤید تحلیل گذرای لایه‌هاست. نبود KKT و اصطکاک بررسی نشد.|
|[Li2025](https://doi.org/10.1016/j.applthermaleng.2024.125292) · 10.1016/j.applthermaleng.2024.125292|2025|Multi-objective optimization of counter-flow dew-point evaporative coolers for multi-scenario applications using non-dominated sorting genetic algorithm II|مطابق|عنوان و پیش‌نمایش، NSGA-II را تأیید می‌کنند. یکسان بودن اهداف یا حدود طراحی بررسی نشد.|
|[Wepfer1979](https://dergipark.org.tr/tr/download/article-file/65699#page=82) · [No DOI]|1979|Proper Evaluation of Available Energy for HVAC|جزئی|[فهرست رسمی ASHRAE](https://www.ashrae.org/File%20Library/Technical%20Resources/ASHRAE%20Transactions%20and%20Conferences%20Programs/1979-Philadelphia-TOC.pdf) مدخل ۲۵۲۴ و آغاز در ص ۲۱۴ را نشان می‌دهد. در استخراج نام اول اختلاف املایی وجود دارد. فهرست ثانویه نام اول، عنوان، سال، جلد و صفحات ۲۱۴ تا ۲۳۰ را پشتیبانی می‌کند. ترتیب کامل نویسندگان، نبود قطعی DOI و متن معادلات بررسی نشد.|

## ۶. ایرادهای مؤثر بر تصمیم

### Major ۱ — مقایسهٔ نامنصفانهٔ طراحی و کسری بار

EN:398–412، FA:338–352، `scripts/08_pareto_and_kkt_comparison.py:49,189–243` و `src/iec_egm/kkt_analytical.py:50`. حداقل سرعت پیشانی KKT برابر ۰٫۲۰ و در بهینه‌سازی BVP تک‌هدفه ۰٫۳۰ m/s است. در Hot-Dry جواب KKT با ۰٫۲۵۴۷ حتی داخل دامنهٔ رقیب نیست. جواب BVP در ۰٫۳۰ دقیقاً روی کران است. در نتیجه برابری مجموعهٔ فعال با رژیم V برای هر چهار اقلیم احراز نمی‌شود. در Humid تطابق ظاهری H تا دو اعشار هم‌زمان با کسری ۱۶٫۴۵٪ بار رخ می‌دهد.

عامل دیگری در اختلاف ظرفیت وجود دارد. در `kkt_analytical.py:59–74,151–153` دبی جرمی از چگالی در T_ref و در `bvp_solver.py:408` از چگالی در T_in محاسبه می‌شود. طبق `properties.py:197–199` برای فشار و رطوبت ویژهٔ یکسان، نسبت این دو دبی در یک سرعت برابر T_in/T_ref با دمای مطلق است. محاسبهٔ مستقل از فایل پیکربندی در چهار اقلیم به ترتیب ۵٫۶۳، ۳٫۱۰، ۱٫۶۳ و ۲٫۶۰ درصد اضافه‌برآورد دبی در مدل خطی نشان می‌دهد. این نسبت، سهم علّی دقیق از خطای ظرفیت نیست. ابتدا دبی ورودی را در هر دو مدل یکسان تعریف کنید و سپس اثر خطی‌سازی اشباع را جدا بسنجید.

در خط ۲۴۳ اختلاف مطلق آنتروپی در دو نقطه با بار متفاوت محاسبه می‌شود. برای Hot-Dry خطای خود مدل خطی در تخمین آنتروپی همان طرح ۶۶٫۷۸٪ است. این مقدار از فاصلهٔ ۲۱٫۱۴٪ با طرح دوم متفاوت است. ابتدا دامنه‌ها را یکسان کنید. طرح خطی را با ثابت نگه داشتن هندسه و تنظیم سرعت به بار لازم برسانید. اگر این اصلاح با قید فشار یا Re سازگار نبود، طرح را ناممکن اعلام کنید. سپس جریمهٔ آنتروپی در بار برابر، ضرایب لاگرانژ و فاصله از هر کران را گزارش کنید.

### Major ۲ — معادلات چاپی تابع هدف کد را بازتولید نمی‌کنند

EN:194–206، FA:210–213، برچسب‌های eq:23–26، `src/iec_egm/bvp_solver.py:710–747,774–782`. در کد دو سهم اضافی در بخش حرارتی وجود دارد. اگر دماها مطلق باشند، شکل آن‌ها چنین است.

$$
\dot m'_{ev} c_{p,v}[\ln(T_w/T_f)+(T_f-T_w)/T_w]
+\dot m'_{ev}[s_l(T_f)-s_l(T_{mu})-(h_l(T_f)-h_l(T_{mu}))/T_f].
$$

در کد سهم نفوذی فقط لگاریتم فشار جزئی است. در EN و FA جملهٔ دوم بالا در تعادل اشباع سازگار به سهم نفوذی منتقل می‌شود، اما جملهٔ اول از جمع چاپی هم حذف شده است. انتقال صرف بین دو مؤلفه فقط φ_m را عوض می‌کند. حذف جمله، کل، N_s و Be_th را نیز تغییر می‌دهد. در Buck اختلاف پتانسیل شیمیایی را با همان علامت و تعریف کد منتشر کنید. نسبت جرمی دقیق در `properties.py:22–24` را از تقریب ۰٫۶۲۲ تفکیک کنید. ρ در eq:25 باید جرم هوای خشک بر حجم مخلوط باشد تا با R_ma/P کد هم‌ارز شود.

**اصلاح** — از یک سلول نمونه، سه سهم مستقل و مجموع مرزی را با استفاده از فرمول چاپی و سپس کد در هر دو حالت اشباع بسنجید. در جبههٔ ذخیره‌شده، پسماند نسبی خام Buck بین ۰٫۰۰۱۱۶ و ۰٫۰۰۸۴۹ است. پس از تصحیح بین ۲٫۸۶×۱۰⁻¹³ و ۹٫۸۶×۱۰⁻¹³ است. روشن کنید کدام مجموع در هدف و کدام در بستار استفاده می‌شود. حساسیت رتبه و انتخاب زانو به این انتخاب را بسنجید.

### Major ۳ — تعارض توان فن و مرز اگزرژی

EN:186–190 و ۲۱۰–۲۲۳، eq:27–30، FA:206–215، `four_e.py:64–77,101–116` و `bvp_solver.py:790–797`. در eq:28 کل دبی ورودی در افت مسیر بحرانی ضرب شده است. کد توان هیدرولیکی دو مسیر را با دبی مخصوص هر مسیر جمع می‌کند. هر دو ابعاد وات دارند. در حد خواص ثابت اولی با ۱+r و دومی با ۱+r² مقیاس می‌شود.

|محاسبه در طرح منتخب|توان هسته W|COP هسته|توان پکیج W|COP پکیج|
|---|---:|---:|---:|---:|
|جایگذاری در eq:28|11.736|128.19|41.807|35.99|
|اجرای کد|9.324|161.34|39.395|38.19|

برای بازتولید، دبی ورودی ۰٫۲۵×۰٫۴۱۶۳۲۱، فشار شاخه ۶۲٫۳۰۰۵ Pa، بازده مرکب ۰٫۶۵×۰٫۸۵، توان هیدرولیک هسته در کد ۵٫۱۵۱۷ W و بار ۱۵۰۴٫۴۱۳ W است. در پکیج ۸۰ Pa و ۱۵ W اضافه می‌شود. محل فن، افت متعادل‌کننده و فشار تحویل دو خروجی را رسم کنید و محاسبهٔ سازگار با آن را در هر دو نسخه قرار دهید. در CV-Core با فشار داخل اگزرژی جریان، افزوده نشدن کار محور سازگار است. در CV-System تفریق W_hyd در هر دو طرف کنترل عددی خطوط ۱۱۰–۱۱۲ بستار مستقل فن را نمی‌آزماید. حالت‌های قبل و بعد فن را مستقل تعریف کنید.

### Major ۴ — هیچ‌یک از ۱۷ طرح در دامنهٔ ابر شاهد نیست

EN:424–428، `scripts/08_pareto_and_kkt_comparison.py:265–280,287–288,342–343,570–575,640–686`. دامنهٔ حل‌گر با H بین ۱٫۵ و ۱۲ mm، طول ۰٫۲ تا ۱٫۲ m، نسبت ۰٫۱۵ تا ۰٫۷۰ و سرعت ۰٫۳۸ تا ۴ m/s است. شاهد Sobol به‌ترتیب ۱٫۸ تا ۸٫۵، ۰٫۳ تا ۱٫۲، ۰٫۱۸ تا ۰٫۶۰ و ۰٫۵ تا ۲٫۲ را پوشش می‌دهد. بازشماری مستقیم CSV نشان داد ردیف‌های صفر تا ۱۴ سرعت زیر ۰٫۵ و دو ردیف آخر H برابر ۱٫۵ دارند. شاهد حتی با تعداد نامتناهی نمونه از جعبهٔ خود این طرح‌ها را نمی‌بیند.

در ۱۲۸ نمونهٔ گزارش‌شده، ۶۶ طرح اولیهٔ مجاز و ۶ نقطه روی جبههٔ شاهد وجود دارد. کد برای هر نقطهٔ شاهد، وجود حداقل یک طرح غالب را می‌آزماید. گزارهٔ «هر ۱۷ طرح بر همه غالب‌اند» قوی‌تر است. همچنین حل‌گر از همان ابر برای شروع استفاده می‌کند. پس از یکسان‌سازی دامنه و تعداد ارزیابی‌های BVP، شاهد مستقلی با چند seed، مرجع ثابت hypervolume و بازهٔ عدم‌قطعیت بسازید. در کنترل نهایی مقدار ε هدف را همراه x منتقل کنید. تابع کنترل فعلی فقط قیود عمومی را دارد. عبارت «exact» را صرفاً برای پذیرش قیود سخت به کار ببرید. عدد ۳۷٫۶۸٪ تا اجرای مقایسهٔ منصفانه از چکیده حذف شود.

**آزمون حساسیت انتخاب زانو.** در بازاجرای مستقل همهٔ ۱۷ طرح CSV با شبکهٔ ۱۲۰ و تلرانس 1e−13 همهٔ حل‌ها همگرا و بدون محافظ بودند. هیچ‌کدام آستانهٔ 1e−10 ادعاشده در EN:301 را نگذراندند. با آستانهٔ 1e−8 پروژه، فقط ردیف‌های صفرمبنای ۱۵ و ۱۶ با بیشینهٔ محلی 1.273e−8 و 1.718e−8 مردود شدند. اتفاقاً این دو، نقاط با ε بالای یک هستند. پس از حذف موقت آن‌ها و تکرار min–max بر ۱۵ نقطه برای هر دو هدف، هر دو انتخابگر فاصله از آرمان و وتر تغییر کردند.

|مجموعه|ردیف صفرمبنا|ε_dp|N_s|COP پکیج|UCC پکیج|
|---|---:|---:|---:|---:|---:|
|۱۷ طرح اولیه|13|0.980435|0.000459465|38.19|0.43330|
|۱۵ طرح پالایش‌شده|9|0.937119|0.000328877|40.52|0.30203|

تفاوت حاصل تغییر دامنهٔ نرمال‌سازی و وتر است. این آزمون اعتبار انتخاب نهایی را به نقاط انتهایی وابسته نشان می‌دهد. طرح ۹ صرفاً نتیجهٔ آزمون حساسیت است. برای انتخاب نهایی، ابتدا پسماند دو نقطهٔ مرزی را رفع کنید، سپس با مقیاس‌های از پیش تعیین‌شده جبهه را دوباره بسازید.

### Major ۵ — کفایت اعتبارسنجی تجربی

EN:326–346، FA:290، `data/benchmarks_verified.json:77–132`، `scripts/07_validate_benchmarks.py:55–107,190–219`. [نسخهٔ کامل منتشرشده](https://zenodo.org/records/3588290) با شناسهٔ فایل p2.1.pdf و checksum مطابق رکورد خوانده شد. شماره آزمون، دمای خروجی و ظرفیت هر ۱۷ ردیف جدول ۲ با دادهٔ محاسباتی تطبیق داشت. با تفریق پیش‌بینی منهای آزمایش دوباره محاسبه کردم.

|کمیت|Bias|MAE|RMSE|کمینه تا بیشینهٔ خطا|
|---|---:|---:|---:|---:|
|دمای خروجی °C|−3.223|3.223|3.495|−6.374 تا −0.909|
|ظرفیت W|+939.83|946.48|1077.28|−56.56 تا +2091.90|

تمام خطاهای دما منفی‌اند. آزمون‌های ۲ و ۳ [جدول ۲](https://zenodo.org/records/3588290) شرایط ورودی و دبی‌های هوای یکسان دارند. تغییر دبی آب از ۹۶۰ به ۳۶۰ L/h دمای خروجی را از ۲۳ به ۲۲٫۵ درجه می‌برد. مدل این متغیر را نمی‌گیرد. با این شاهد نمی‌توان کل بایاس را به گردش آب نسبت داد. سطح موج‌دار، خیس‌شوندگی، طول ورودی و آرایش واقعی هم اثر دارند.

[متن ص ۱۲۶، جدول ۳ ص ۱۲۷ و شکل ۱۱ ص ۱۲۸](https://zenodo.org/records/3588290) دمای ۱۷٫۸ درجه را کمینهٔ گذرا بعد از آزمایش ۸ معرفی می‌کند. مقدار پایای آزمایش ۸ با پمپ روشن ۲۰٫۴ درجه است. جدول ۳ ظرفیت ۱۰٫۸۳ kW را گرد می‌کند و متن ۱۰۸۲۹ W می‌دهد. مدل برای وضعیت بدون پمپ ۱۶٫۵۷ درجه و ۱۰۶۸۸ W می‌دهد. نزدیکی ظرفیت به‌تنهایی شاهد دقت دما نیست. ظرفیت از افت دما و دبی مشتق می‌شود. درصد خطای دمای سلسیوس به مبدأ وابسته است. خطا را با K و نسبت به افت دما گزارش کنید. مقدار ۰٫۶۸۴ در JSON به توضیح نیاز دارد، زیرا متن ۶۸٪ می‌گوید و جدول ۳ اصلاً ستون کارایی نقطه شبنم ندارد.

داده‌ها را ۱۷ حالت پایا و یک مشاهدهٔ گذرا معرفی کنید. یک مجموعهٔ مستقل صفحات تخت با اندازه‌گیری هم‌زمان دما، رطوبت، مصرف آب و ΔP لازم است. دادهٔ موجود سهم اصطکاکی و جابه‌جایی بهینه را اعتبارسنجی نمی‌کند. برازش و آزمون باید جدا باشند. نمودار باقیمانده برحسب بار، رطوبت و دبی آب با عدم‌قطعیت ابزار ارائه شود.

### Major ۶ — حدود استدلال KKT و بستار عددی

EN:232–292، FA:220–252، `PHASE2_KKT_DERIVATION.md:145–168` و `kkt_analytical.py:124–149,346–406,515–550,699–722`. رابطهٔ موسوم به انتگرال بسته در eq:K17 خود تابع انتقال را به‌صورت نماد مجهول باقی می‌گذارد. تعریف N، C*، ψها، Φ، گرادیان و ژاکوبین قیود باید داخل مقاله یا پیوست قابل ارجاع باشد. ریشه‌یابی عددی دستگاه ایستایی را از حل بستهٔ حد مجانبی تفکیک کنید.

- ادعای فعال بودن همیشگی ظرفیت در خط ۲۵۳ به مسیر شدنی با کاهش هدف نیاز دارد. با کران پایین سرعت، کاهش بار همیشه ممکن نیست. حتی فعال بودن قید به‌تنهایی مثبت بودن سخت ضریب را نتیجه نمی‌دهد.
- طبقه‌بندی تابع کد هر کران جعبه‌ای را VI می‌خواند، اما EN:269 فقط یک حالت خاص را نشان می‌دهد. I با طول ثابت مسئلهٔ سه‌بعدی است. در شمارش عمومی ترکیبات سه کران جعبه‌ای صریحاً تولید نمی‌شوند و در صورت موفقیت اولویت اول، دستهٔ دوم اجرا نمی‌شود. بهترین نامزد در خطوط ۷۲۰–۷۲۱ حتی بدون شرط نهایی موفقیت SOSC قابل بازگشت است. همهٔ مجموعه‌های فعال و دلایل حذف هر ترکیب را منتشر کنید.
- در خطوط ۳۶۱–۴۰۶ هسین روی فضای صفر همهٔ قیود فعال آزموده می‌شود. خط ۶۶۷ ضریب صفر را می‌پذیرد. بدون مکملی سخت، جهات مجاز قید فعال با ضریب صفر ممکن است حذف شوند. برای ادعای SOSC یا مثبت بودن سخت ضرایب را احراز کنید یا هسین را روی مخروط بحرانی بیازمایید.
- بازاجرای مستقل ۸۱ نقطهٔ نقشه با همان حل‌گر، ۱۴ مورد II و ۶۷ مورد V، صفر fallback، ۸۱ پرچم SOSC مثبت، کمترین مقدار تکین گزارش‌شده ۰٫۱۳۶۵۵ و بیشینه هنجار ایستایی ۹٫۹۱×۱۰⁻¹⁶ داد. این نقشه دو رژیم را پوشش می‌دهد. در `tests/test_phase3_verification.py:188–231` شش مثال جدا وجود دارد و III و IV با سقف Re برابر ۱۲۰۰ آزموده شده‌اند. در `scripts/08*:516–528` خطاها صفر می‌شوند و شمارندهٔ fallback آن‌ها را نمی‌شمارد. وضعیت هر سلول ذخیره شود.
- EN:301 مدعی پسماندهای محلی زیر ۱۰⁻¹⁰ است. در JSON چهار بهینهٔ BVP بیشینه‌های ۳٫۰۲×۱۰⁻⁹، ۳٫۲۵×۱۰⁻⁹، ۱٫۵۲×۱۰⁻⁹ و ۷٫۹۱×۱۰⁻¹⁰ دارند. هیچ‌یک به آن آستانه نمی‌رسد. بازاجرای Hot-Dry روی طرح KKT با ۱۲۰ سلول، همگرایی مثبت و بدون clamp، بیشینهٔ محلی ۴٫۷۵×۱۰⁻⁸ و پسماند تصحیح‌شدهٔ Buck برابر ۷٫۷۰×۱۰⁻¹¹ داد. مقدار محلی ذخیره‌شده ۳٫۱۱×۱۰⁻⁸ است. هیچ‌کدام آزمون محلی ۱۰⁻⁸ را نمی‌گذرانند. در اسکریپت ۰۷ پیش از استخراج خروجی و در ۰۸ بعد از ارزیابی BVP روی KKT، شرط پذیرش کامل را اعمال کنید. GCI یک حالت مرجع را به تمام طرح‌ها تعمیم ندهید.

### Major ۷ — اقتصاد و حساسیت

EN:442–499، `src/iec_egm/four_e.py:23–39,124–135` و `scripts/09_4e_and_sensitivity.py:105–130,371–383,610–627`. در سناریوی مرجع ۰٫۴۳۳۳۰۴ در برابر ۰٫۰۶۵۷ دلار بر kWh سرمایش تقریباً ۶٫۶۰ برابر است. ارزش ترمودینامیکی پژوهش باقی می‌ماند. ادعای مزیت اقتصادی در این سناریو پشتیبانی نمی‌شود.

در طرح منتخب، سرمایهٔ مدل ۸۷۶۴٫۴۴ دلار و هزینهٔ سالانه ۱۳۰۳٫۷۴ دلار است. با نرخ ۸٪، ۱۵ سال و O&M سالانهٔ ۳٪، ضریب سالانهٔ سرمایه به‌علاوه نگهداری ۰٫۱۴۶۸۳ است. حدود ۹۸٫۷٪ هزینه از این دو جزء می‌آید. با ثابت نگه داشتن ۳۰۰۸٫۸۳ kWh سرمایش سالانه و مخارج جاری، سرمایهٔ سربه‌سر حدود ۱۲۳۲ دلار می‌شود. این محاسبه سناریویی است. کمترین UCC پکیج در CSV حدود ۰٫۲۸۱۶ در ردیف صفرمبنای ۱۰ است. چون ظرفیت‌ها یکسان نیستند، انتخاب اقتصادی نیازمند مقایسه در خدمت تحویلی مشترک است.

قیمت ۴۵ دلار بر متر مربع، هزینهٔ ثابت ۱۵۰ دلار، ۰٫۸ دلار بر وات و CEPCI=800 را به سال، منبع و دامنه وصل کنید. [مطالعهٔ نمک‌زدایی ۲۰۱۷](https://doi.org/10.1016/j.energy.2017.08.053) مرجع مستقیم قیمت ۲۰۲۴ این تجهیز نیست. قیمت به ازای وات در کد بر توان کل شامل بار کمکی اعمال می‌شود. سهم پمپ و کنترل را تفکیک کنید. بار محسوس، نیاز رطوبت‌گیری، آب، ساعات بهره‌برداری و شرایط خروجی VC را یکسان کنید. صرفه‌جویی CO₂ در این مدل عملیاتی است و چرخهٔ عمر را پوشش نمی‌دهد.

در اسکریپت ۰۹ خطوط ۴۷–۵۰، دامنهٔ تحلیل حساسیت طول تا ۱٫۱ m و سرعت از ۰٫۶ m/s است. نقطهٔ منتخب با طول ۱٫۲ و سرعت ۰٫۴۱۶ از هر دو حد بیرون است. بازمرتب‌سازی مستقل ST_raw ذخیره‌شده برای سه seed در N=256 برای هر خروجی ترتیب یکسان داد. در N=512 نیم‌عرض بیشینهٔ CI برای N_s، Be_th و UCC به‌ترتیب ۰٫۰۹۸۲، ۰٫۱۰۸۴ و ۰٫۰۸۲۴ است. فاصلهٔ شاخص‌های دو متغیر اول UCC حدود ۰٫۰۸۴ است. برای ادعای جدایی رتبه‌ها، بازهٔ اختلاف را در بازنمونه‌گیری زوجی بسنجید.

Sobol از cfg_core استفاده می‌کند. نتیجهٔ UCC را به پکیج تعمیم ندهید. رتبه‌های مشابه در سه seed جای دقت شاخص‌ها را نمی‌گیرند. ورودی ششم واقعی u_f است. نگاشت به u_in وابسته به H است و تغییر متغیر، توزیع مستقل نمونه‌گیری را عوض می‌کند. حدود، توزیع، نحوهٔ برخورد با نقاط نامجاز و CI هر شاخص را منتشر کنید.

### Minor و انسجام دو نسخه

1. EN:143–168 و FA:193، در سطح شمارش شش متغیر دیفرانسیلی و یک دمای فیلم جبری، شش شرط دو سر و یک موازنهٔ موضعی وجود دارد. جمع دو معادلهٔ انتقال انرژی با موازنهٔ فیلم، مشتق شار خالص هوای خشک منهای مرطوب را برابر آنتالپی آب جبرانی ضرب در نرخ تبخیر می‌دهد. علامت‌ها با محور رفت سازگارند. شمارش، یکتایی را اثبات نمی‌کند. P_w هم محیط ترشده و هم فشار است و h هم آنتالپی و هم ضریب انتقال. نمادها و واحدها جدا شوند.
2. EN:176–189، با قطر هیدرولیکی ۲H و f_F Re=24 ضریب ۱۲ و واحد Pa درست است. نسبت‌های ۱+r و ۱+r² در حد خواص ثابت‌اند. تغییر چگالی و تبخیر در مسیر مرطوب را تصریح کنید. افت برگشت صفر و شرایط Nu ثابت با فیلم متغیر نیازمند تحلیل حساسیت است.
3. EN:34، ۳۶۹–۳۸۵ و FA:304 به بعد، H برابر ۸٫۰۰ mm کران بالای پیمایش است. به آن «داخلی» نگویید. شبکهٔ H را ریز کنید، دامنه را گسترش دهید و مرزها را مشخص کنید. در EN:428 افت ۲۹۹٫۱ Pa مربوط به شاخه است. برای تبیین ε بالای یک، فشار محلی، فشار جزئی و دمای نقطه شبنم در محل خروج محصول را گزارش کنید.
4. EN:25–30، ۹۲، ۱۱۷، ۱۷۶، ۳۲۸، ۳۹۸، ۴۴۴ و FA:96، ۲۹۰، ۳۳۸، ۳۸۹. نام و وابستگی نمونه، Virgin Gap، BM5_OA، PENDING_PDF_TABLE، baseline_fd، v2.1، idx، telemetry و برچسب مفروضات به متن علمی یا ضمیمهٔ بازتولید تبدیل شوند. نام فاز در کامنت TeX در PDF چاپ نمی‌شود. برچسب فایل را با ایراد نمایشی اشتباه نگیرید.
5. EN:232–250 در FA:222 به یک توضیح کوتاه تقلیل یافته و صورت کامل eq:28 در بخش فارسی متناظر نیامده است. اعداد کلیدی MAE، زانو و UCC در جدول‌های دو نسخه سازگارند. Markdownها خلاصه‌اند. اصطلاح «بیژن» در FA:220 با «بژان (Bejan)» یکدست شود. چکیدهٔ هر دو زبان باید محدودیت تجربی و کسری بار را بیان کند.
6. در `scripts/08*:690–722` انتخاب زانو با فاصله از وتر انجام می‌شود. انحنای Menger نیز جدا محاسبه شده و این بار بیشینه‌اش همان ردیف است. دو معیار از نظر ریاضی یکی نیستند. نقطه را با مختصات طراحی معرفی کنید.

## ۷. عنوان و چکیدهٔ پیشنهادی

**Design limits of counter-flow regenerative dew-point coolers under entropy generation and cooling-capacity constraints**

**حدود طراحی خنک‌کننده‌های بازیافتی نقطه شبنم جریان مخالف تحت قیود تولید آنتروپی و ظرفیت سرمایش**

پیشنهاد برای نسخهٔ انگلیسی بر مبنای شواهد فعلی، پیش از اصلاح و محاسبهٔ مجدد

> We examine how passage friction and cooling-capacity requirements affect the design of a counter-flow regenerative dew-point evaporative cooler. A linearized model supplies candidate designs through Karush–Kuhn–Tucker conditions. A nonlinear boundary-value model then evaluates their cooling duty. Across four climates, the reported candidates fall 3.4–16.5% short of the required duty. Equal transport and friction contributions follow in a balanced, high-NTU limit with opposing quadratic gap dependence. Against 17 steady tests on a corrugated prototype, the flat-plate model underpredicts supply temperature by 3.22 K on average. A separate pump-off observation represents a transient minimum. At a selected design, the assumed packaged-unit cost is 0.433 USD per kWh of cooling, compared with 0.066 for vapor compression. These results identify limits on using linearized designs and highlight the importance of matching both delivered load and equipment cost when evaluating low-entropy designs.

مدل خطی طرح‌های اولیه را از شرایط KKT به دست می‌دهد. ارزیابی غیرخطی نشان می‌دهد این طرح‌ها در چهار اقلیم ۳٫۴ تا ۱۶٫۵ درصد کمتر از بار لازم سرمایش فراهم می‌کنند. تساوی سهم انتقال و اصطکاک در حد متوازن با NTU بزرگ و وابستگی‌های متقابل درجه دوم به فاصلهٔ صفحات به دست می‌آید. در مقایسه با ۱۷ آزمون پایای نمونهٔ موج‌دار، مدل تخت دمای تحویل را به‌طور متوسط ۳٫۲۲ کلوین کمتر برآورد می‌کند. مشاهدهٔ قطع پمپ کمینه‌ای گذراست. در طرح منتخب هزینهٔ سناریویی هر کیلووات‌ساعت سرمایش برای پکیج و سامانهٔ تراکمی به‌ترتیب ۰٫۴۳۳ و ۰٫۰۶۶ دلار است. مقایسهٔ طرح‌ها به کنترل هم‌زمان بار تحویلی و هزینهٔ تجهیزات نیاز دارد.

## ۸. حدود بررسی و قابلیت بازتولید

یک clone مجزای main تهیه شد. تست و اسکریپت‌های تولیدکنندهٔ فایل روی کپی‌های موقت اجرا شدند. commit و push انجام نشد. متن هر دو PDF استخراج شد. فایل‌های متنی در مسیرهای خواسته‌شده به‌صورت ماشینی خوانده شدند. فایل‌های JSON تجزیه و فایل‌های Python از نظر نحو کنترل شدند. پوشش شامل ۶ فایل متنی manuscript، یازده اسکریپت، شش فایل src، یک فایل آزمون، ۲۳ فایل data، سند قفل موضوع و دو سند Phase 2 بود. تحلیل دقیق دستی روی معادلات، مسیر محاسبه، نتایج و شواهد متمرکز شد. همهٔ ۶۴۴۷۱ خط data دستی خوانده نشدند. تمام صفحات PDF و تصویرها به‌صورت بصری مقابله نشدند.

|آزمون|آنچه مستقلاً انجام شد|حد استنتاج|
|---|---|---|
|Python 3.14 و pytest|پس از فراهم کردن وابستگی‌ها در پوشهٔ موقت، ۱۱ آزمون در ۸۰٫۱۲ ثانیه قبول شد.|آزمون‌ها ناسازگاری متن و کد یا تفاوت جعبهٔ شاهد را رد نمی‌کنند.|
|۰۱، ۰۲ و ۰۳|پس از تکرار درخواست‌های ناموفق، هر سه اجرا کامل شد. اسکریپت ۰۲ از seedهای نسخهٔ مخزن استفاده کرد. ۴۰۲ رکورد یکتا و فقط ۱۱۴ چکیده، یعنی ۲۸٫۴٪. چهار تقاطع بولی صفر و Jaccard عنوان رسمی ۰٫۳۳۳ بازتولید شد.|در ۰۳ سطرهای ۱۲۷–۱۳۷ stopword و توکن تک‌حرفی حذف می‌شود. با روش مستقل این گزارش، امتیاز عنوان [Yang](https://doi.org/10.1115/1.4065740) برابر ۲۷٫۶٪ است. هر دو به روش توکن‌سازی حساس‌اند.|
|۰۴ و ۱۰|۲۷ DOI معادلات و بازسازی ۳۳ مدخل کتابنامه در نسخهٔ آزمایشی موفق بود.|فایل تاریخی از داده‌های پروژه می‌آید. تطبیق مستقل Crossref در بخش ۵ انجام شد.|
|۰۵ و ۰۶|هر دو خروجی موفق. خطای انرژی 8.61e−16، آنتروپی 1.09e−13، پیوستگی 6.95e−11 و خطای گرادیان 2.96e−9. آزمون Onsager اختلاف نسبی بیشینهٔ ۳٫۴۳٪ را گزارش کرد.|کنترل نقطه‌ای است. این خطا با اختلاف انتگرال تحلیلی و quadrature در همان تقریب فرق دارد.|
|۰۷|اسکریپت اجرا شد. فراخوانی مستقل تابع آزمون برای تمام ۱۷ ردیف و نقطهٔ قطع پمپ، همگرایی ۱۸ از ۱۸ و صفر guard با بیشینه پسماند موضعی 1.74e−11 داد. اعداد بخش ۶ بازتولید شدند. اجرای کامل پیمایش و شبکه هنوز تأیید نشده است.|نمونه‌های دیگر فاقد متن یا جدول معتبر برای این داوری‌اند.|
|۰۸|اجرای بخش A در سه اقلیم اول مقادیر H بهینهٔ جدول را بازتولید کرد. در Cool-Dry فاصلهٔ BVP برابر ۲٫۶۹ به‌جای ۲٫۶۷ mm و Be برابر ۰٫۵۸۴ به‌جای ۰٫۵۷۹ شد. حساسیت به نسخهٔ حل‌گر و شروع را بررسی کنید. نقشهٔ ۸۱ حالته و بار چهار طرح را جداگانه بازاجرا کردم. در بخش C با ۱۲۰ سلول، ۶۶ طرح از ۱۲۸ نمونهٔ Sobol شدنی و ۶ طرح نامغلوب بودند. تولید کامل جبهه از ابتدا تأیید نشد.|تولید جبهه و کنترل مجدد نقاط ذخیره‌شده دو آزمون جدا هستند.|
|۰۹|بخش ۱۷ طرح در ۲۰۱ ثانیه اجرا شد. اجرای کامل ۸۱۹۲ ارزیابی Sobol تأیید نشد.|رتبه‌های دقیق ۱ و عرض CI را فقط در صورت بازتولید از ارزیابی‌های خام بپذیرید.|
|۱۱|خروج موفق روی نسخهٔ مقاله. مقایسهٔ مستقل جدول‌ها و کد اختلاف‌های بخش ۶ را نشان داد.|عبور از کنترل رشته‌ها، اثبات صحت ارجاع یا فرمول نیست.|

**بازاجرای مستقل چهار طرح** با پارامترهای ذخیره‌شدهٔ هر اقلیم، `solve_stack_bvp`، خواص Buck، `baseline_fd`، ۱۲۰ سلول، تلرانس 1e−13 و سقف ۸۰۰ تکرار انجام شد. چهار اجرا همگرا و بدون فعال‌شدن محافظ عددی بودند. «مردود» به آزمون موضعی مربوط است. دادهٔ مردود برای تأیید بهینه استفاده نشده است.

|اقلیم|بار محاسبه‌شده W|بیشینهٔ پسماند محلی|بستار Buck تصحیح‌شده|آستانهٔ محلی 1e−8|
|---|---:|---:|---:|---|
|Hot-Dry|1641.3824|4.75e−8|7.70e−11|مردود|
|Moderate-Dry|1448.7495|2.49e−9|1.96e−13|قبول|
|Humid|668.3617|8.99e−10|2.31e−12|قبول|
|Cool-Dry|1062.0455|2.00e−9|1.85e−12|قبول|

در فایل [جبههٔ ۱۷ طرح](https://github.com/Zahed316/iec-egm-paper/blob/3894ddc075ff8bbf200d215026ec4747a69d9718/data/phase3_pareto_front.csv) هر دو ستون ε و N_s با هم صعودی‌اند. در همین مجموعه هیچ طرحی طرح دیگری را مغلوب نمی‌کند. کمینهٔ بار ۱۵۰۴٫۴۱ W، بیشینهٔ افت ۲۹۹٫۱۱ Pa و بیشینهٔ Re برابر ۳۵۵٫۹۷ است. محاسبهٔ مستقل فاصله از آرمان و وتر با نرمال‌سازی min–max هر دو ردیف چهاردهم را برگزیدند. این شاهدی برای بهینگی سراسری نیست. محاسبهٔ ۱۰۰×(۰٫۰۰۰۱۹۴۳۰۷۵۴۴۲÷۰٫۰۰۰۱۴۱۱۲۸۱۵۲۵−۱) با ابرحجم‌های ذخیره‌شده ۳۷٫۶۸٪ می‌دهد. محدودیت جعبه‌های نامساوی کماکان برقرار است.

بازاجرای 4E روی ۱۷ طرح با کنترل همگرایی و عدم فعال‌شدن محافظ، بیشینهٔ اختلاف مطلق ۲٫۳۰×۱۰⁻⁸ وات در ظرفیت، کمتر از ۶٫۸×۱۰⁻¹⁰ در COP پکیج و ۶٫۷×۱۰⁻¹² دلار بر kWh در UCC پکیج نسبت به CSV داشت. نتیجهٔ منتخب ε=0.980435، N_s=0.000459465، Be_th=0.675944، COP=38.1882 و UCC=0.433304 است. این سازگاری عددی با کد، تعارض آن با eq:28 را رفع نمی‌کند.

**محدودیت شواهد بیرونی** — متن کامل [Wang](https://www.sciencedirect.com/science/article/pii/S0360544219301197) بررسی نشد. مقایسه به فراداده، چکیده و بخش‌های نمایان محدود است. فقط سه متن کامل در سنجش n-gram وارد شد. سایر متون، تشابه ترجمهٔ فارسی با پایگاه‌های بسته، بررسی سراسری همهٔ n-gramها در وب، شکل‌به‌شکل و اصالت دادهٔ آزمایشگاهی بررسی نشد. جدول شباهت غربال موردی است. اختلاف در پوشش، OCR، خط تیره، فرمول‌های PDF، زبان و سبک بازنویسی می‌تواند تطابق واقعی را پنهان کند. ارزیابی هیچ مبنایی برای اعلام نبود پیشینه یا نبود قطعی هم‌پوشانی فراهم نمی‌کند.

### پیوست جست‌وجو در ۲۰۲۶-۱۲-۲۳

**پایگاه‌ها** — [OpenAlex](https://openalex.org/)، [Crossref](https://search.crossref.org/)، [Semantic Scholar](https://www.semanticscholar.org/) و [Google Scholar](https://scholar.google.com/) به‌طور مستقیم درخواست شدند. دو مورد آخر HTTP 429 دادند. برای آن‌ها جست‌وجوی دامنه‌ای نیز انجام شد. جست‌وجوی دامنه‌ای در وب عمومی جایگزین جست‌وجوی کامل در نمایهٔ داخلی SID، Magiran، Civilica، IranDoc، SpringerLink، ScienceDirect، ASME، MDPI و arXiv نیست. هیچ سد دسترسی دور زده نشد.

**OpenAlex** — دو عدد پایانی هر خط به ترتیب تعداد گزارش‌شده و تعداد رکورد دریافت‌شده است. بازیابی شناسه‌ای تجمیعی با جست‌وجوی موضوعی متفاوت است. یک‌بار ۰۱ با 429 و ۰۲ با قطع اتصال متوقف شدند و تکرار موفق بود. جست‌وجوهای ۰۳ صرفاً برای بازتولید ادعای پروژه آمده‌اند.

~~~text
title_and_abstract.search:("M-cycle" OR "Maisotsenko" OR "dew-point" OR "regenerative") AND "indirect evaporative" AND ("entropy generation" OR "exergy destruction" OR "pressure drop" OR "4E" OR "thermoeconomic")  20 20
title_and_abstract.search:"indirect evaporative cooling" AND ("entropy" OR "exergy" OR "optimization")  150 100
title_and_abstract.search:"dew point evaporative" AND ("optimization" OR "exergy" OR "counter-flow")  75 75
title_and_abstract.search:"Maisotsenko" AND ("friction" OR "Bejan number" OR "KKT" OR "constructal" OR "4E")  15 15
cites:W2911593512  51 51
cited_by:W2911593512  22 22
cites:W4405631928  14 14
cited_by:W4405631928  44 44
cites:W4402669055  7 7
cited_by:W4402669055  46 46
cites:W4399765273  5 5
cited_by:W4399765273  44 44
title_and_abstract.search:("indirect evaporative cooling" OR "indirect evaporative cooler" OR "M-cycle") AND ("entropy generation" OR "Bejan" OR "Maisotsenko" OR "thermo-hydraulic") 190 15
title_and_abstract.search:("indirect evaporative cooler" OR "indirect evaporative cooling" OR "M-cycle") AND ("entropy generation" OR "exergy" OR "pressure drop") 98 15
cites:W2911593512 51 50
cites:W2621198325 40 40
cites:W3122782176 52 50
cites:W1989655181 124 50
cites:W3127925643 191 50
openalex:W1214580979|W1459687978|W1479898937|W1562796220|W1782892022|W1798248975|W1943942397|W1950971739|W1964342961|W1965661226|W1965688565|W1966784276|W1967265716|W1968617364|W1970877900|W1971569991|W1972789440|W1973193520|W1973325732|W1976816958|W1978020861|W1978201590|W1979191708|W1979427085|W1981210412|W1984224952|W1984584838|W1985737993|W1986069167|W1988556963|W1989335440|W1991903286|W1992317674|W1994169643|W1994533687|W1996504056|W1999867350|W1999943842|W2000304964|W2000394936|W2000549623|W2000826176|W2002963464|W2003524066|W2004813297|W2005693225|W2013969890|W2015025381|W2015616426|W2016552790 50 50
openalex:W2019422259|W2019427216|W2020536018|W2021219429|W2022223561|W2023231547|W2024898249|W2025080393|W2029476093|W2030233447|W2030654255|W2031711948|W2034536907|W2035009052|W2039439702|W2039947616|W2040078939|W2040329835|W2041511680|W2041590421|W2044611862|W2046280281|W2046523103|W2049649584|W2050411331|W2050877958|W2053895780|W2054059624|W2056912058|W2057825334|W2059233690|W2065957018|W2066446018|W2067791508|W2068283697|W2069982572|W2072384314|W2074810645|W2078897494|W2080196666|W2080305201|W2086931518|W2087875361|W2088980337|W2089440400|W2089885973|W2093702983|W2094875048|W2097087443|W2106351453 50 50
openalex:W2115684314|W2116750221|W2120457468|W2127929898|W2155537942|W2158039428|W2166527890|W2171819989|W2175473489|W2193770698|W2204966350|W2219296258|W2257934949|W2266954219|W2268243267|W2338241290|W2342972627|W2343055166|W2413790215|W2418968173|W2466535631|W2516401373|W2530265952|W2532132370|W2560304465|W2684746588|W2758380677|W2759533518|W2773701702|W2783602881|W2790098774|W2797186788|W2804603540|W2804606993|W2806283197|W2885372386|W2887177461|W2891689597|W2892656114|W2895683187|W2896467088|W2900094911|W2900198072|W2900847435|W2901116292|W2903548171|W2917232480|W2920956420|W2921185371|W2922400914 50 50
openalex:W2946459871|W2950067943|W2951011512|W2954582273|W2969987785|W2975070228|W2975662023|W2981308828|W2991425486|W2994931285|W2998042174|W2998961992|W3003925409|W3004095428|W3004284088|W3005984933|W3007012888|W3011418213|W3012125065|W3012770261|W3015797887|W3017384590|W3022620692|W3027588572|W3027784016|W3032090490|W3035339724|W3038145114|W3039597512|W3041045428|W3044600680|W3045285791|W3046909173|W3049725576|W3094133816|W47402692|W6993164159|W7000617812|W7096171174 36 36
title_and_abstract.search:("indirect evaporative" OR "dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") AND ("entropy generation" OR "Bejan") AND ("pressure drop" OR "friction" OR "frictional") AND ("KKT" OR "Karush-Kuhn-Tucker" OR "Lagrange" OR "closed-form") 0 0
title_and_abstract.search:("counter-flow" OR "counter flow") AND ("dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") AND ("entropy generation" OR "Bejan") AND ("pressure drop" OR "friction" OR "frictional") 0 0
title_and_abstract.search:("indirect evaporative" OR "dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") AND ("Bejan number" OR "generalized Bejan") 0 0
title_and_abstract.search:("indirect evaporative" OR "dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") AND ("entropy generation") AND ("4E" OR "exergoeconomic" OR "enviroeconomic") 0 0
title.search:Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment 0 0
title_and_abstract.search:("counter-flow" OR "M-cycle" OR "dew-point") AND ("entropy generation") 78 10
title.search:Three-Component Thermo-Hydraulic Entropy Generation Minimization and KKT-Pareto Optimization of Counter-Flow Maisotsenko-Cycle Indirect Evaporative Coolers with 4E Assessment 0 0
title_and_abstract.search:("counter-flow" OR "M-cycle" OR "dew-point") AND ("entropy generation") 78 10
title.search:Analytical KKT Optimality and Generalized Bejan-Number Analysis of Counter-Flow Dew-Point M-Cycle Evaporative Coolers: Coupled Heat, Mass, and Fluid-Friction Irreversibility 0 0
title_and_abstract.search:("counter-flow" OR "M-cycle" OR "dew-point") AND ("entropy generation") 78 10
~~~

مسیر پیگیری به ترتیب شامل [Wang](https://openalex.org/W2911593512)، [Li](https://openalex.org/W4405631928)، [Yang ناپایا](https://openalex.org/W4402669055) و [Yang موضعی](https://openalex.org/W4399765273) بود. cites مقاله‌های استنادکننده و cited_by منابع استنادشده را بازیابی کرد. برای نمونه [مطالعهٔ هندسه](https://doi.org/10.1016/j.applthermaleng.2024.125125) و [تحلیل موضعی](https://doi.org/10.1115/1.4065740) در شاخهٔ رو به جلوی Wang بودند. [مرور تحلیل تولید آنتروپی در طراحی](https://doi.org/10.1016/j.rser.2014.11.104) در شاخهٔ عقب‌گرد مطالعهٔ ناپایا دیده شد.

**Crossref و جست‌وجوی مستقیم** 

- Crossref، `query.bibliographic=Maisotsenko cycle indirect evaporative cooler entropy generation optimization`، تعداد تقریبی گزارش‌شده ۲۴۱۲۴۴۸ و دریافت ۶۰. این جست‌وجوی واژه‌ای فراخ است. تعداد بازگشتی شاهد تعداد آثار نزدیک نیست.
- Crossref، برای هر یک از سه عبارت title.search بالا، همان عنوان کامل به query.title داده شد. ۵ رکورد برای هر عنوان، ۱۵ در مجموع. استعلام تکی works برای هر DOI جدول منابع یک پاسخ معتبر پس از تکرار درخواست‌های محدودشده داشت. بازیابی کمکی OpenAlex با فیلتر DOI همهٔ ردیف‌های DOIدار به‌جز Buck، ۳۰ رکورد از ۳۱ شناسه بازگرداند.
- Semantic Scholar، `Maisotsenko entropy` و Google Scholar، `Maisotsenko entropy generation`، شمارش نامعلوم به‌علت محدودیت درخواست.
- استعلام مستقیم [Zenodo 3588290](https://zenodo.org/records/3588290)، یک رکورد. دسترسی کامل به PDFهای ردیف ۱۱، ۲۰ و ۳۰ برای مقایسهٔ متنی. درخواست فایل عمومی برای ۲، ۴، ۹، ۱۰، ۲۱، ۲۲، ۲۵ و ۲۶ با 403 روبه‌رو شد. برای ۱۳ اتصال کامل نشد و برای ۱۹ صفحهٔ HTML برگشت.

**عبارت‌های وب عمومی و تعداد قطعات بازگشتی** — تعداد شناسه‌های نتیجهٔ نمایان پیش از غربال، شامل نتایج نامرتبط و تکراری است. صفر دربارهٔ کل پایگاه حکمی نمی‌دهد.


- 0 | `site:sid.ir "سرمایش تبخیری" "نقطه شبنم" مایسوتسنکو`
- 3 | `site:magiran.com "سرمایش تبخیری" "نقطه شبنم" مایسوتسنکو`
- 0 | `site:civilica.com "سرمایش تبخیری" "نقطه شبنم" مایسوتسنکو`
- 0 | `site:irandoc.ac.ir "سرمایش تبخیری" "نقطه شبنم" مایسوتسنکو`
- 0 | `site:scholar.google.com "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 10 | `site:sciencedirect.com "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 3 | `site:link.springer.com "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 7 | `site:mdpi.com "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 0 | `site:asmedigitalcollection.asme.org "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 0 | `site:arxiv.org "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 3 | `site:semanticscholar.org "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 10 | `thesis dissertation "indirect evaporative" Maisotsenko "entropy generation" OR "exergy destruction" OR "friction"`
- 14 | `"Proper Evaluation of Available Energy for HVAC" Wepfer`
- 0 | `"Coupled thermal, diffusive, and frictional" "M-cycle"`
- 0 | `"cold bias across Table" "adiabatic stagnant-film model"`
- 8 | `"dew point" indirect evaporative Liu 2019 pump off 10829 pdf`

- 14 | `"Optimization of the counter-flow heat and mass exchanger" Wang entropy abstract humidity`
- 11 | `"10.1016/j.applthermaleng.2024.124443" friction entropy`
- 12 | `"10.1016/j.applthermaleng.2024.125292" NSGA`
- 15 | `"entropy generation" "heat transfer" "fluid friction" equal Bejan 1977 optimum heat exchanger`
- 2 | `"Liu" dew point "10829" evaporative cooler Table 3 2019 site:hydra.hull.ac.uk OR site:research.hull.ac.uk OR site:core.ac.uk OR site:sciencedirect.com`
- 8 | `"dew-point evaporative" "friction" "entropy generation" diffusion counter flow frictional irreversibility`
- 2 | `"counter-flow" "dew-point evaporative" "KKT" constructal design 4E`
- 14 | `"Proper evaluation of available energy for HVAC" Wepfer 214 230`
- 14 | `"Ren Chengqin" "An analytical model" indirect evaporative 2006`

- 18 | `"Bejan" "The Concept of Irreversibility in Heat Exchanger Design" minimum entropy generation optimum 1977`
- 15 | `"entropy generation due to heat transfer, mass transfer and fluid friction" inclined enclosure doi`
- 8 | `"entropy generation" "dew-point" evaporative cooler "friction" Yang pressure loss entropy components`
- 13 | `"entropy generation" "friction" "Bejan" "equal" heat exchanger optimum 0.5 irreversibility distribution ratio`
- 6 | `"Counter-flow regenerative Maisotsenko-cycle" "dew-point indirect evaporative coolers" "frictional"`

- 0 | `site:sid.ir "سرمایش تبخیری غیرمستقیم"`
- 7 | `site:magiran.com "سرمایش تبخیری" آنتروپی`
- 0 | `site:irandoc.ac.ir "سرمایش تبخیری" اگزرژی`
- 0 | `site:civilica.com "سرمایش تبخیری" اگزرژی`
- 0 | `site:asmedigitalcollection.asme.org "Local Entropy Generation Analysis" dew`
- 1 | `site:arxiv.org "evaporative cooling" "entropy generation" indirect`
- 5 | `"The nonlinear 1D BVP is discretized using second-order cell-centered finite volumes"`
- 2 | `"Counter-flow regenerative" "without vapor-compression refrigerants"`
- 4 | `"pure entropy minimization drives the design"`
- 7 | `"the capacity constraint is provably active" "cooling"`


- 13 — `"10.1016/j.energy.2019.01.099" entropy Wang`
- 14 — `"Bejan number" "0.5" optimum entropy generation heat exchanger minimum`
- 3 — `"KKT" "dew point evaporative" optimization cooler entropy`
- 10 — `"4E" M-cycle dew point evaporative cooler exergoeconomic optimization`
- 14 | `"The Concept of Irreversibility in Heat Exchanger Design" Bejan "10.1115" 1977`

برای بررسی تکمیلی، استعلام Crossref برای [10.1115/1.3450705](https://doi.org/10.1115/1.3450705) یک پاسخ با نام خانوادگی Bejan، سال ۱۹۷۷ و چکیدهٔ طراحی مبدل گاز به گاز داد.

**بازبینی مستقل تکمیلی** در همان تاریخ

- ۱ نتیجه برای `"10.1016/j.ijheatmasstransfer.2005.08.019" Ren site:polyu.edu.hk`
- ۱۵ نتیجه برای `"Principles of exergy analysis in HVAC" "Ren" Hunan University Li`
- ۱۵ نتیجه برای `"Proper Evaluation of Available Energy for HVAC" Wepfer ASHRAE 1979 pages`
- ۵ نتیجه در هر یک از دو اجرای `"Optimization of the counter-flow heat and mass exchanger" "pressure drop" Wang friction ignored`
- جست‌وجوی درون‌صفحه‌ای Ren در PolyU یک صفحه بازگرداند. بازیابی مستقیم عبارت pressure drop در ScienceDirect ناموفق بود و قطعهٔ نمایه‌شدهٔ ناشر ملاک قرار گرفت.

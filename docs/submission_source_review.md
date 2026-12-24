# Submission source review

## Access register

OpenAlex can verify bibliographic identity and point to publicly accessible copies. A metadata result or open-access label does not establish that the full article was retrieved. The Git checkout contains project manuscripts and figures as PDFs. The backup inventory below was supplied by the researcher. Private Drive links stay in the researcher's source library.

| Source | Access and evidence |
| --- | --- |
| Wang et al. (2019), [DOI](https://doi.org/10.1016/j.energy.2019.01.099) | ScienceDirect preview in the backup, 327 KB, in `benchmark_previews_NOT_FULLTEXT/`. Full equations and optimization remain pending. |
| Liu et al. (2019), [DOI](https://doi.org/10.1016/j.enbuild.2019.05.038) | Full paper in the backup as `BM5_OA`, 2.1 MB, also available from the Zenodo record below. Table 2 supports the capacity comparison. Separate nozzle and internal air-state records remain pending. |
| Yang et al. (2024a), [DOI](https://doi.org/10.1115/1.4065740) | Absent from the backup according to the researcher. |
| Yang et al. (2024b), [DOI](https://doi.org/10.1016/j.applthermaleng.2024.124443) | Absent from the backup according to the researcher. The researcher identified a [publisher accepted-manuscript route](https://www.sciencedirect.com/science/article/am/pii/S1359431124021112) reported as Bronze OA. The [university record](https://kyushu-u.elsevierpure.com/en/publications/unsteady-state-entropy-generation-analysis-of-the-counter-flow-de/) confirms the DOI and abstract. Direct retrieval of the accepted manuscript could not be verified in this review. |
| Lin workbook, [DOI](https://doi.org/10.17632/w4js8hscms.1) | Public metadata and checksum verified. Workbook content remains pending. |

The backup labels the following five files as previews. Their sizes and descriptions come from the researcher's inventory.

| Preview | Size |
| --- | --- |
| Study on dew point evaporative cooling system with counter-flow configuration | 312 KB |
| Analytical estimation of pressure drop in indirect evaporative coolers for power reduction | 362 KB |
| Experimental investigation of a super performance dew point air cooler | 240 KB |
| Comparison of 1D and 3D heat and mass transfer models of a counter flow dew point evaporative cooling system | 215 KB |
| An experimental study of a novel dew point evaporative cooling system, Reading Mode | 100 KB |

When a full text or dataset becomes accessible, record its DOI, file version and SHA-256, then inspect and cite the pages, equations, tables or worksheet rows used. Keep working copies in authorized storage.

## Wang's Energy paper

The exact article is *Energy* 171, pp. 1206–1216, DOI 10.1016/j.energy.2019.01.099. The publisher preview describes pressure drop as part of the influence assessed by its entropy production number, shows the open-system entropy balance and describes a fifty-cell finite-difference calculation. The published abstract gives recommended dry-channel air speed below 1.0 m/s, length 1–1.75 m, gap 3–5 mm and working-to-intake air ratio around 0.3–0.4. The preview leaves the local terms, normalization, exact constraints and stationarity equations unresolved. The direct repository and title searches returned the indexed abstract, the publisher's institutional and purchase options, the British Library reading-room record and the author-sharing request page. The full paper remains pending. Comparison claims in the draft should be limited to what these sources establish. [Publisher preview](https://www.sciencedirect.com/science/article/pii/S0360544219301197) · [British Library catalogue](https://eld.bl.uk/catalog/100078782893_0x000001) · [Author-sharing record](https://www.researchgate.net/publication/330536659_Optimization_of_the_Counter-flow_Heat_and_Mass_Exchanger_for_M-Cycle_Indirect_Evaporative_Cooling_Assisted_with_Entropy_Analysis)

## Experimental records

- The Lin steady-state workbook listing and its public metadata endpoint both responded. Mendeley lists a 10,600-byte XLSX and SHA-256 `2382d506f1277a5a99534db1f6f846962993cd05774a21709c4bfc1e2b52bf16`. Both file-view and file-download endpoints returned HTTP 403 with a browser challenge. The paired workbook contents remain unavailable in this run. [Dataset DOI](https://doi.org/10.17632/w4js8hscms.1) · [File metadata](https://data.mendeley.com/public-api/datasets/w4js8hscms/files?folder_id=root&version=1)
- The Liu Zenodo record supplies the article PDF as its only file. The paper's Table 2 and its airflow measurement equations remain the basis for the 17-case comparison. No separate nozzle records or paired local air states were attached. [Zenodo record](https://doi.org/10.5281/zenodo.3588290) · [File metadata](https://zenodo.org/api/records/3588290)
- Özden and Büker's Table 2 and §6.4 pair four printed cooling capacities with a reported inlet flow of 350 m³/h. At 30 °C and 9 g/kg, the reported capacities are 574.5 and 460.8 W with water at 15 and 20 °C, respectively. At 25 °C and 13 g/kg they are 245.3 and 227.4 W. The configuration and externally controlled water temperatures differ from the present core model. This controlled comparison establishes that inlet water temperature can matter in a different device and cannot quantify its contribution in the Liu rig. [Publisher full text](https://dergipark.org.tr/en/download/article-file/2136478) · [DOI](https://doi.org/10.29109/gujsc.1037675)
- Duan and coauthors measured inlet, outlet and exhaust air states and flows, water temperature and evaporation, and the publisher preview identifies Table 4 as a two-fan-speed comparison at 36 °C dry bulb and 20 °C wet bulb. The University of Hull catalogue lists a full manuscript and its download returned HTTP 403 in this run. Individual paired values remain unverified. [Publisher DOI](https://doi.org/10.1016/j.buildenv.2016.04.029) · [University of Hull record](https://hull-repository.worktribe.com/output/438363/experimental-study-of-a-counter-flow-regenerative-evaporative-cooler)
- The open polymer-membrane prototype study reports 3.31 kW at 38 °C dry bulb and 23 °C wet bulb with a nominal equal secondary-to-primary airflow. Its double-counterflow arrangement, membrane and intermittent spraying differ from the locked single-core topology. The value provides equipment context. [Publisher full text](https://doi.org/10.1093/ijlct/ctaf122)

## Additional flat-plate temperature check

A separate Lin et al. *Applied Energy* author manuscript provides local temperature readings in §4.1.1 and the inlet conditions in the Fig. 6 caption. Its two 0.8 m long flat-plate tests use a 4 mm effective gap, 0.18 m channel width, polymer partitions and cellulose wick. The reported test settings are 2.0 ± 0.1 m/s and nominal working air ratio of 0.33 ± 0.02. In this comparison we sample three equally spaced velocities and three split ratios within those intervals. We use the reported working ratio as a proxy for dry-air mass split, ambient pressure of 101,325 Pa, and the repository's polymer conductivity and water-film properties. The assumed 0.20 mm plate and 0.05 mm water film sum to the 0.25 mm nominal thickness in the paper's simulation table. The precise wall and wick properties during the tests remain unknown. [Repository author manuscript](https://pureadmin.qub.ac.uk/ws/portalfiles/portal/528317842/APEN_D_17_10684R1.pdf) · [DOI](https://doi.org/10.1016/j.apenergy.2018.02.120)

The text gives the dry inlet nearest the 80 mm probe and the dry outlet and wet inlet near the 780 mm probes. Both models use distance from dry inlet; wet air travels toward smaller x. The reported readings combine probe locations within one channel pair with end-stream temperatures. The authors treat air probe readings as bulk means in their analysis. They infer working humidity from wet temperature in the region taken to be saturated. The comparison therefore uses printed air temperatures and does not count reconstructed wet humidity as an independent measurement. No measurement was estimated from a graph.

The [script](../scripts/29_review_lin_profiles.py) records all predictions at 120 and 180 cells with residuals and peak wet humidity. Reproduce with `python scripts/29_review_lin_profiles.py --output /path/to/lin_profiles.csv`.

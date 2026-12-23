# Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment

## Abstract

We assess whether stationary designs from a linearized model satisfy the cooling demand of a nonlinear counterflow cooler. Re-evaluation of four archived designs gave capacity shortfalls of 3.42–16.45%. A separate comparison with 17 falling-film tests showed a mean supply temperature bias of −3.2234 K. We distinguish numerical closure, experimental agreement and design feasibility. Only three of the four capacity estimates passed the numerical checks. An equal split between transport and friction follows only under reciprocal quadratic scaling. At a common load, the selected candidate cost 0.3029 USD/kWh compared with 0.0657 USD/kWh for compression cooling under the stated assumptions.

## 1. Research question

The accessible description of [Wang et al.](https://doi.org/10.1016/j.energy.2019.01.099) mentions pressure drop alongside heat and mass transfer. Its full formulation was unavailable for comparison. We make no claim of priority for including friction. Building on [entropy analysis](https://doi.org/10.1115/1.4065740), we ask when the simplified balance predicts a feasible channel spacing and when nonlinear reoptimization is necessary.

## 2. Conservation and irreversibility

Parallel flat plates share a fixed frontal area. The coordinate follows dry flow. A fraction r returns through the wet channel. M denotes dry-air mass flow, and ω is water vapour mass per dry-air mass. Film evaporation e and heat rates q are per axial length.

$$
A_f=WH_{stack},\quad N_{ch}=\frac{H_{stack}}{2(H+t_w)},\quad
u_{in}=2u_f(H+t_w)/H,\quad A_fL\le V_{max}.
$$

$$
M_w=rM_d,\quad M_s=(1-r)M_d,\quad
M_d h_d'=-q_d,\quad M_w\omega_w'=-e,\quad
M_w h_w'=-(q_d+e h_l(T_\mu)).
$$

$$
(T_d,\omega_d,P_d)_0=(T_{in},\omega_{in},P_{in}),\quad
(T_w,\omega_w,P_w)_L=(T_d(L),\omega_{in},P_d(L)-\Delta P_{turn}).
$$

The dry humidity ratio is constant. The film at absolute temperature $T_f$ receives $q_d$ and supplies sensible heat $q_s$ to the wet air. Liquid enters at $T_\mu$. Constant heat capacities define caloric properties. Transport and saturation use [Tsilingiris](https://doi.org/10.1016/j.enconman.2007.09.015), [Buck](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2) and the [Lewis factor](https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004).

$$
\begin{aligned}
S_T'={}&q_d(1/T_f-1/T_d)+q_s(1/T_w-1/T_f)\\
&+e c_{p,v}[\ln(T_w/T_f)+(T_f-T_w)/T_w]\\
&+e[s_l(T_f)-s_l(T_\mu)-(h_l(T_f)-h_l(T_\mu))/T_f],\\
S_m'={}&e R_v\ln[p_{sat}(T_f)/p_{v,w}],\\
S_P'={}&\sum_{j=d,w}M_j(R_a+\omega_jR_v)|P_j'|/P_j.
\end{aligned}
$$

$$
S_i=\int_0^L S_i' dx,\quad S=S_T+S_m+S_P+S_{turn},\quad
Be_{th}=(S_T+S_m)/S,\quad \phi_m=S_m/(S_T+S_m),\quad N_s=S/(M_dc_{p,a}).
$$

S denotes an entropy rate in W/K. The thermal term includes vapour equilibration and liquid mixing. The baseline neglects minor losses. The objective uses raw local S. To test boundary closure against a constant-heat-capacity Clausius–Clapeyron reference, compare both S and the adjusted rate below. The correction is a property consistency term.

$$S_{adj}=S-\int_0^L eR_v\ln[p_{Buck}(T_f)/p_{CC}(T_f)]dx.$$

## 3. Constrained design

For design vector $(H,L,r,u_f)$, minimize linearized entropy rate F with cooling, pressure, Reynolds number and geometric constraints. A regular local minimum satisfies

$$
g_Q=Q_{req}-Q,\quad g_P=\Delta P_{branch}-\Delta P_{max},\quad g_R=Re-2300,\quad
\nabla F+\sum_i\lambda_i\nabla g_i=0,\quad g_i\le0,\quad\lambda_i\ge0,\quad\lambda_i g_i=0.
$$

Six candidate active sets combine load with respectively fixed length, pressure, Reynolds number, both flow constraints, maximum length, or maximum length and minimum gap. Other bound combinations remain possible. Stationarity alone cannot establish a global minimum.

Assume fully developed laminar flow, negligible wall thickness and resistance, matched capacity rates with $(1-\psi)N\gg1$, linearized saturation and fixed $r$ and inactive load, pressure, Reynolds and gap constraints. If the reduced objective has positive constant coefficients A and B, differentiation gives

$$F=AH^2+BH^{-2},\quad F_H=2AH-2BH^{-3}=0,\quad H^*=(B/A)^{1/4},\quad F_{HH}=2A+6BH^{-4}>0,\quad Be_{th}^*=1/2.$$

For powers p and −q the fraction becomes $q/(p+q)$ at an interior minimum. The equal split depends on matched exponents. Nonlinear evaluation checks delivered capacity before comparing entropy.

For a least-squares fit over the interval from the inlet dew point to the mean of inlet and wet-bulb temperatures, $t_{in}$ is in degrees Celsius and $\beta_\omega$ is per kelvin. Use $\alpha_\omega=\alpha_C-273.15\beta_\omega$ with absolute temperatures. The inlet pressure is 101325 Pa and makeup is at 298.15 K.

|Climate|$t_{in}$ (°C)|$\omega_{in}$|$\alpha_C$|$\beta_\omega$|
|---|---:|---:|---:|---:|
|Hot-Dry|45.0|0.0069|-0.00451576|0.00103108|
|Moderate-Dry|35.0|0.0112|-0.00634776|0.00106436|
|Humid|34.0|0.019|-0.02585258|0.00185735|
|Cool-Dry|25.0|0.0069|-0.00073380|0.00077034|

$$
\begin{aligned}
c&=c_{p,a}+\omega_{in}c_{p,v},\quad c_s=c+h_{fg,0}\beta_\omega,\quad \psi=c/c_s,\quad C=r/\psi,\\
U^{-1}&=R''_{cond}+2H(1+\psi)/(\mathrm{Nu}\,k),\quad N=UL/[r\rho_{da}c_s u_f(H+t_w)],\\
z&=\exp[-(1-C)N],\quad E=(1-z)/(1-Cz)\;(C\ne1),\quad E(1,N)=N/(1+N),\\
D&=1-\psi CE,\quad \varepsilon_{dp,l}=(1-\psi)CE/D,\\
\Phi&=\frac{(1-\psi)^2 CE[2-(1+C)E]}{2D^2},\\
F&=\rho_{da}A_f c u_f[(T_{in}-T_{dp,l})/T_{ref}]^2\Phi+
\frac{24\mu A_f u_f^2 L(H+t_w)(1+r^2)}{T_{ref}H^3}.
\end{aligned}
$$

Subscripts on $E$ denote partial derivatives. At $C=1$, $E_N=(1+N)^{-2}$ and $E_C=-N^2/[2(1+N)^2]$. Substitution gives the load gradient. For friction, the logarithmic gap derivative is $1/(H+t_w)-3/H$. At $C=1$ the transfer factor reduces exactly to $(1-\psi)^2 N/[1+(1-\psi)N]^2$. The quadratic approximation requires $(1-\psi)N\gg1$ so that $\Phi\sim1/N$ and $N\propto H^{-2}$.

## 4. Diagnostic results

The following archived candidates were evaluated using the nonlinear boundary-value model. The last column is $100(1-Q/Q_{req})$. Different historical speed bounds confound comparisons. These values diagnose the earlier design procedure.

|Climate|Qreq (W)|Q (W)|Deficit (%)|
|---|---:|---:|---:|
|Hot–dry|1800|1641.38|8.81|
|Moderate–dry|1500|1448.75|3.42|
|Humid|800|668.36|16.45|
|Cool–dry|1100|1062.05|3.45|

The hot–dry candidate also exceeded the local residual threshold of $10^{-8}$ in a 120-cell replay. Its reported capacity is provisional. Of 17 earlier trade-off designs, two failed the same test. Excluding them moved both normalized distance and chord selections from row 14 to row 10 under renormalization. This sensitivity precludes a definitive knee claim.

Across all 17 steady tests in [Liu et al., Table 2](https://doi.org/10.1016/j.enbuild.2019.05.038), predicted supply temperatures were lower than measured values. MAE was 3.2234 K and RMSE was 3.4954 K. Corrugation and circulating water differ from the flat-plate model. The 17.8 °C pump-off observation is transient and excluded. These tests do not verify pressure loss or optimal geometry.

## 5. Performance and scope

The nonlinear objectives maximize dew-point effectiveness and minimize $N_s$ at required capacity. Independent comparisons require identical bounds and feasibility checks. Four indicators are evaluated afterwards. For fully developed parallel channels at constant properties,

$$
Q=M_s(c_{p,a}+\omega_{in}c_{p,v})(T_{in}-T_{sup}),\quad
\varepsilon_{dp}=\frac{T_{in}-T_{sup}}{T_{in}-T_{dp}},\quad
\Delta P_d=12\mu Lu_{in}/H^2.
$$
$$
\Delta P_{branch}\simeq (1+r)\Delta P_d,\quad
W_{paths}\simeq \dot V_{in}(1+r^2)\Delta P_d,\quad W_{common}\simeq \dot V_{in}\Delta P_{branch}.
$$

The first power estimate assumes separate flow duties. The second assumes a common fan with balancing losses. With external pressure and auxiliary loads,

$$W_{el}=\frac{W_{hyd}+\dot V_{in}\Delta P_{ext}}{\eta_f\eta_m}+W_{aux},\quad COP=Q/W_{el}.$$

The [ambient inlet reference](https://doi.org/10.1016/j.ijrefrig.2011.02.001) sets the exergy dead state. Core stream exergies include pressure, makeup water and exhaust. Fan electricity enters the system balance once. Compare avoided grid emissions from the difference in annual electricity at equal cooling service. Unit cooling cost divides annualized capital, maintenance, electricity and water costs by delivered cooling energy. An earlier cost ratio of 6.60 relative to compression cooling is scenario-specific. Economic competitiveness requires matched duty and sensitivity to tariffs, lifetime and capital cost.

For separate fixed nonlinear designs meeting the numerical criteria, annual operation of 2000 h at 0.12 USD/kWh electricity, 1.50 USD per cubic metre of water, a 15-year lifetime and nominal capital assumptions gives split-fan cooling costs of 0.3630, 0.5181 and 0.4810 USD/kWh in moderate-dry, humid and cool-dry conditions. Compression cooling costs 0.0657 USD/kWh. Break-even electricity tariffs are approximately 1.083, 1.668 and 1.500 USD/kWh. All 486 admissible scenarios cost more than compression cooling. The hot-dry design failed the adjusted closure test. These scenario estimates do not establish market prices or a new optimum.

The comparison assumes 80 Pa external pressure, 15 W auxiliary load, fan and motor efficiencies of 0.65 and 0.85, a compression COP of 3 and a grid factor of 0.45 kg per kWh. At the reference tariffs the moderate-dry split design draws 36.73 W and avoids 416.95 kg of grid carbon dioxide annually. A common fan draws 38.05 W. Electricity savings are insufficient to recover the assumed capital premium. The scenario grid combines electricity tariffs of 0.08, 0.12 and 0.25 USD/kWh with water prices of 1.5, 5 and 10 USD per cubic metre, lifetimes of 10, 15 and 20 years and cooler capital factors of 0.5, 1 and 1.5.

Omitting one steady test at a time gives a mean absolute error range of 3.0265--3.3680 K. For the 15 retained designs the selection is unchanged when the adjusted entropy replaces the raw objective. The selected candidate has $H=1.8213$ mm, $L=0.70593$ m, $r=0.29303$ and $u_f=0.40893$ m/s. These diagnostics do not imply global optimality.

Functional exergy efficiency divides the positive supply exergy increment by makeup exergy plus electricity. The reference split cases yield 27.56, 17.09 and 23.36 percent, respectively. Exhaust exergy is retained in the balance. We assume an 8 percent discount rate, annual maintenance of 3 percent of investment, and compression equipment at 350 USD per kW. The assumed cooler cost in USD is $(45 A_s+0.8 W_{el}+150)(800/567.5)$ with area in square metres and power in watts. The index ratio and unit costs are illustrative inputs. They require independent quotations before investment decisions.

For the 15 retained moderate-dry candidates we separately rescaled annual accounts to 1.5 kW of useful cooling. Packaged COP ranged from 36.45 to 41.48, functional exergy efficiency from 27.54 to 30.02 percent, avoided emissions from 412.85 to 417.36 kg per year and cooling cost from 0.2824 to 0.4572 USD/kWh. The chord selection cost 0.3029 USD/kWh. The lowest cost occurred at a different geometry. The two thermo-hydraulic objectives therefore do not identify the least-cost design even within this small sample.

![Cooling deficits at analytical designs. The orange bar failed the numerical checks.](../figures/capacity.png)

![Supply-temperature errors for steady observations from Liu et al.](../figures/liu_errors.png)

![Cell residuals after projection. The dashed line marks the rejection threshold.](../figures/residuals.png)

![Raw and corrected entropy closure for the original design set.](../figures/closure.png)

![Replay of earlier candidates. Orange markers indicate exclusions.](../figures/archive_front.png)

![Fixed designs at equal delivered duty.](../figures/service.png)

## Nonlinear search and sensitivity

The hot--dry linear design also failed both adjusted entropy and exergy tests. The nonlinear search found no accepted solution there, but a separate feasibility check at $H=3$ mm, $L=1$ m, $r=0.3$ and $u_f=0.5$ m/s delivered 3068.50 W. Search failure therefore does not imply infeasibility.

In a separate moderate-dry search at 1500 W, we replayed 16 candidate records on 120 cells, checking both channels at their ends and cell centres for peak Reynolds number. Two records described the same design. One further design reached a dry-side relative humidity of 1.000521 at local pressure, violating the constant humidity assumption. Among the 14 remaining distinct candidates, minimum normalized distance to utopia selected effectiveness 0.9433 and maximum chord distance selected 0.9315. Their respective gaps were 2.316 and 2.351 mm. Cooling costs across the set ranged from 0.3467 to 0.4373 USD/kWh. These selections depend on the sampled range. The search does not certify global optimality.

Three scrambled Sobol batches initially failed numerical checks in 66 of 4096, 32 of 2048 and 34 of 2048 evaluations. This affected 76 sampling rows. We repeated all 132 failed evaluations at their original coordinates on the same 40-cell mesh. Increasing the Gauss--Legendre order from 4 to 16 and the Anderson history from 10 to 36 while tightening the relative film tolerance to $4\times10^{-15}$ resolved the recorded numerical failures under the historical guard accounting. Under cumulative guard tracking, one replay reproduced the residual recovery and also exposed transient humidity clamps. However, 4943 of 8192 inputs exceeded the laminar limit ($\mathrm{Re}>2300$) at the dry inlet alone. We therefore withhold sensitivity rankings for that domain. In the separate spacing sweep, 241 of 425 cases passed the original screening criteria.

The second Sobol study used independent uniform inputs. We tested all 64 corners and 1024 random interior coordinates before freezing the bounds. All 1088 qualification runs passed at 28--42 degrees Celsius, 15--50 percent inlet relative humidity, 5.5--6.5 mm channel height, 0.20--0.30 m length, 0.45--0.65 split ratio and 0.9--1.2 m/s frontal velocity. At each point, both channels had to satisfy the Reynolds limit and remain at or below saturation at all mesh faces and cell centers. All solver attempts were screened for pressure, humidity-ratio and film-temperature state clamps. Acceptance required convergence, all five local residuals below $10^{-8}$, energy closure below $10^{-12}$ and both offset-adjusted entropy and exergy closure below $10^{-11}$. The same 40-cell mesh was used for the 256- and 512-row nested designs for seeds 42, 137 and 2026. We estimated centered first-order and total-order indices for entropy generation, the entropy generation number, the Bejan number, core and packaged COP, functional exergy efficiency, annual carbon dioxide mitigation and the unit cost of cooling. We kept signed estimates and used 1000 paired row-resamples for the 95 percent intervals. Pairwise Spearman correlations compare the scrambles separately from the within-scramble intervals. Those intervals quantify empirical resampling uncertainty. This design covers short cores and does not establish sensitivities for the longer Pareto candidates. The Sobol screen establishes physical and numerical acceptance at sampled points. Pareto feasibility also requires the specified cooling capacity and allowable pressure drop.

<!-- BEGIN SOBOL RESULTS -->
All 12,288 production evaluations passed on the first attempt, with zero state clamps. From 256 to 512 rows, the largest absolute index changes were 0.03034 for first-order effects and 0.01435 for total-order effects. At 256 rows, the lowest pairwise Spearman coefficient was 0.886 for the first-order ranking of the entropy generation number. At 512 rows, every pairwise coefficient was 1. Inlet relative humidity led both index families for 7 responses, and inlet temperature led for exergy efficiency. At 512 rows, 15, 14 and 13 of the 48 first-order intervals included zero for seeds 42, 137 and 2026, respectively. The numerical supplement reports all intervals and rank comparisons.
<!-- END SOBOL RESULTS -->

![Sobol sensitivity intervals, 512 rows, seed 42](../figures/qualified_sobol.png)

![Residuals after retry, grouped by seed. Each point shows the maximum of five local residuals or of the two adjusted entropy and exergy residuals, divided by the corresponding limit.](../figures/batch_quality.png)

## Conclusions

The three numerically accepted linear designs all missed their loads under nonlinear evaluation. The reduction can supply starting points, but sizing requires a nonlinear load check. COP and functional exergy efficiency use full output. Only cost and avoided emissions credit the requested duty. The system exergy residual follows algebraically from the core balance and supplies no independent validation. The observed temperature bias and higher cooling cost limit claims of field performance.

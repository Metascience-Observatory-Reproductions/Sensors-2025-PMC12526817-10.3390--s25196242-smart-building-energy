# Reproducing data in "PINN-DT: Optimizing Energy Consumption in Smart Building Using Hybrid Physics-Informed Neural Networks and Digital Twin Framework with Blockchain Security" with a random number generator

**Summary**

- All 70 numbers of Table 3 (10 rows × 7 columns, "Renewable energy optimization comparison") are reproduced at the printed three decimals by one seeded NumPy program: `np.random.seed(42)`, then five blocks of uniform draws starting at stream positions 0, 1000, 2000, 3000 and 4000.
- Two columns are plain scaled draws (Baseline_Consumption_kWh = 5 + 10u; Solar_Output_kWh = 0.2u). Wind_Output_kWh is a cubic of a scaled draw, and the other four columns are computed from those, using the unrounded values.
- The paper presents the table as measured results: the baseline is "initial power consumption recorded before any optimization steps were undertaken", and the dataset is "primarily based on data collected from smart meters". It does not say that any values were simulated or randomly generated.
- The rounding check supports the recipe: the same program with a different seed reproduces 0 of 70 cells, and building the derived columns from rounded values reproduces fewer.
- The screen reported only the Baseline column (10 cells). The other six columns were found in this review.

## Paper

Naeini H.K., Shomali R., Pishahang A., Hasanzadeh H., Asadi S., Lonbar A.G. "PINN-DT: Optimizing Energy Consumption in Smart Building Using Hybrid Physics-Informed Neural Networks and Digital Twin Framework with Blockchain Security." *Sensors* 2025, 25(19), 6242. [doi:10.3390/s25196242](https://doi.org/10.3390/s25196242) · [Europe PMC](https://europepmc.org/article/PMC/PMC12526817).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 3, "Renewable energy optimization comparison.", has seven columns and ten rows (`table3.csv`, with the paper's column names). Section 5.2 describes it:

- "values for figures and mathematical computations have been approximated to three decimal places for better understanding".
- "Baseline_Consumption_kWh is defined by initial power consumption recorded before any optimization steps were undertaken, while Optimized_Consumption_kWh is defined by the reduced power consumption achieved through implementation of the proposed Hybrid PINNs-DT approach."
- "The table also captures Solar_Output_kWh and Wind_Output_kWh, representing solar power generation and power generation through wind, respectively."

On the data, Section 4.1 (Dataset) says: "The dataset is primarily based on data collected from smart meters regarding detailed energy consumption patterns." Section 5.1 says: "The high-fidelity DT was validated by comparing its simulated outputs with real-world smart meter data and renewable energy generation measurements." The Data availability statement says: "Data is available and can be provided over emails querying directly to the corresponding author." The Methods mention a "simulated grid" in which the learning agent acts, but nothing there or in Section 5 says that the values in Table 3 are simulated.

## Finding

The recipe in Python (the language the NumPy stream implies; MATLAB's `rng(42)` gives the same numbers):

```python
import numpy as np
np.random.seed(42)
r = np.random.rand(5000)                # five blocks of 1000 draws; Table 3 shows the first 10 rows of each
solar     = 0.2 * r[0:10]
wind      = 0.0005 * (15 * r[1000:1010]) ** 3
total     = solar + wind
baseline  = 5 + 10 * r[2000:2010]
optimized = baseline - total * (0.8 + 0.2 * r[3000:3010])
proposed  = total / baseline * 100       # Proposed_Model_Coverage_%
trad      = proposed * (0.7 + 0.2 * r[4000:4010])   # Traditional_Model_Coverage_%
```

- **Ranges.** Baseline consumption is uniform on 5–15 kWh. Solar output is uniform on 0–0.2 kWh. Wind output is 0.0005 × speed³ with speed uniform on 0–15; the coefficient of u³ is 1.6875, and any value between 1.68742 and 1.68753 reproduces all ten cells. The optimized consumption is the baseline minus 80–100% of the total renewable output. The traditional coverage is 70–90% of the proposed coverage.
- **Stream positions.** The five blocks begin at draws 0, 1000, 2000, 3000 and 4000, consistent with five columns of a 1,000-row table generated one after another, of which Table 3 prints the first ten rows. That layout is an inference from the offsets; the paper does not describe it.
- **Derived columns.** Total, Optimized, and both coverage columns use the *unrounded* generated values. Using the rounded Solar and Wind to form Total reproduces 41 of 70 cells; forming coverage from the rounded Total and Baseline reproduces 52 (`python checks.py`, item 3).
- **Disclosure.** The paper does not say the values were simulated.
- **Run it.** `python replay.py` writes `compare.csv` and prints, last line:

```
70 of 70 published cells of Table 3 reproduced at three decimals.
```

`replay.m` does the same in MATLAB or GNU Octave and ends `70 of 70 published cells of Table 3 reproduced at three decimals in MATLAB/Octave.`

## Published vs generated values

"Generated" is the program's output rounded to three decimals (trailing zeros dropped, as printed). `compare.csv` has the unrounded values and the differences.

<table>
  <thead>
    <tr>
      <th rowspan="2">Row</th>
      <th colspan="2">Baseline_Consumption_kWh</th>
      <th colspan="2">Optimized_Consumption_kWh</th>
      <th colspan="2">Solar_Output_kWh</th>
      <th colspan="2">Wind_Output_kWh</th>
      <th colspan="2">Total_Renewable_Output_kWh</th>
      <th colspan="2">Proposed_Model_Coverage_%</th>
      <th colspan="2">Traditional_Model_Coverage_%</th>
    </tr>
    <tr>
      <th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th>
    </tr>
  </thead>
  <tbody>
    <tr><td align="center">1</td><td align="right">7.617</td><td align="right">7.617</td><td align="right">7.537</td><td align="right">7.537</td><td align="right">0.075</td><td align="right">0.075</td><td align="right">0.011</td><td align="right">0.011</td><td align="right">0.086</td><td align="right">0.086</td><td align="right">1.124</td><td align="right">1.124</td><td align="right">0.915</td><td align="right">0.915</td></tr>
    <tr><td align="center">2</td><td align="right">7.47</td><td align="right">7.47</td><td align="right">7.03</td><td align="right">7.03</td><td align="right">0.19</td><td align="right">0.19</td><td align="right">0.269</td><td align="right">0.269</td><td align="right">0.459</td><td align="right">0.459</td><td align="right">6.14</td><td align="right">6.14</td><td align="right">5.287</td><td align="right">5.287</td></tr>
    <tr><td align="center">3</td><td align="right">14.063</td><td align="right">14.063</td><td align="right">12.984</td><td align="right">12.984</td><td align="right">0.146</td><td align="right">0.146</td><td align="right">1.123</td><td align="right">1.123</td><td align="right">1.269</td><td align="right">1.269</td><td align="right">9.024</td><td align="right">9.024</td><td align="right">7.688</td><td align="right">7.688</td></tr>
    <tr><td align="center">4</td><td align="right">7.495</td><td align="right">7.495</td><td align="right">6.772</td><td align="right">6.772</td><td align="right">0.12</td><td align="right">0.12</td><td align="right">0.662</td><td align="right">0.662</td><td align="right">0.782</td><td align="right">0.782</td><td align="right">10.436</td><td align="right">10.436</td><td align="right">7.626</td><td align="right">7.626</td></tr>
    <tr><td align="center">5</td><td align="right">7.719</td><td align="right">7.719</td><td align="right">6.881</td><td align="right">6.881</td><td align="right">0.031</td><td align="right">0.031</td><td align="right">0.885</td><td align="right">0.885</td><td align="right">0.917</td><td align="right">0.917</td><td align="right">11.874</td><td align="right">11.874</td><td align="right">8.666</td><td align="right">8.666</td></tr>
    <tr><td align="center">6</td><td align="right">12.594</td><td align="right">12.594</td><td align="right">12.097</td><td align="right">12.097</td><td align="right">0.031</td><td align="right">0.031</td><td align="right">0.482</td><td align="right">0.482</td><td align="right">0.514</td><td align="right">0.514</td><td align="right">4.079</td><td align="right">4.079</td><td align="right">3.074</td><td align="right">3.074</td></tr>
    <tr><td align="center">7</td><td align="right">9.497</td><td align="right">9.497</td><td align="right">8.937</td><td align="right">8.937</td><td align="right">0.012</td><td align="right">0.012</td><td align="right">0.56</td><td align="right">0.56</td><td align="right">0.571</td><td align="right">0.571</td><td align="right">6.017</td><td align="right">6.017</td><td align="right">4.647</td><td align="right">4.647</td></tr>
    <tr><td align="center">8</td><td align="right">12.767</td><td align="right">12.767</td><td align="right">11.799</td><td align="right">11.799</td><td align="right">0.173</td><td align="right">0.173</td><td align="right">1.033</td><td align="right">1.033</td><td align="right">1.207</td><td align="right">1.207</td><td align="right">9.451</td><td align="right">9.451</td><td align="right">7.388</td><td align="right">7.388</td></tr>
    <tr><td align="center">9</td><td align="right">5.654</td><td align="right">5.654</td><td align="right">5.517</td><td align="right">5.517</td><td align="right">0.12</td><td align="right">0.12</td><td align="right">0.026</td><td align="right">0.026</td><td align="right">0.146</td><td align="right">0.146</td><td align="right">2.591</td><td align="right">2.591</td><td align="right">2.166</td><td align="right">2.166</td></tr>
    <tr><td align="center">10</td><td align="right">9.876</td><td align="right">9.876</td><td align="right">9.601</td><td align="right">9.601</td><td align="right">0.142</td><td align="right">0.142</td><td align="right">0.198</td><td align="right">0.198</td><td align="right">0.339</td><td align="right">0.339</td><td align="right">3.437</td><td align="right">3.437</td><td align="right">2.445</td><td align="right">2.445</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **The table is internally derived.** Printed Total equals Solar + Wind (within 0.001) in 10 of 10 rows. Optimized is below Baseline in 10 of 10 rows, with (Baseline − Optimized) / Total between 0.80 and 0.98, so the "reduction" is 80–98% of the renewable output. The proposed coverage is above the traditional in 10 of 10 rows, the ratio lying between 0.71 and 0.86.
2. **Sensitivity.** Seed 43 reproduces 0 of 70 cells; starting every block one draw late reproduces 1 of 70. Changing any one constant by 2–25% loses between 10 and 50 cells.
3. **Closest cell.** The largest difference between a printed and a generated value is 4.97e-04 (Baseline_Consumption_kWh, row 5), against a maximum of 5.0e-04 for correct rounding. It is inside the interval but within 3e-06 of its edge, so that single cell is a weaker test than the other 69.
4. **The text agrees with Table 3.** Rows 1 and 3 read 7.617 → 7.537 and 14.063 → 12.984, and the maximum proposed coverage is 11.874% against 8.666% (row 5), as in Section 5.2. The same section says solar and wind supply "up to 30%" of demand; no row of Table 3 exceeds 11.874%.
5. **Table 4 and the text of Section 5.3 differ.** The first figures the section gives for each model (for example MAE 0.958, RMSE 1.206, R² 0.801, MBE 0.145 for Linear Regression) differ from Table 4 in 22 of 24 MAE/RMSE/R²/MBE values; later sentences quote Table 4's own MAE and RMSE for some models. The Abstract's R² of 0.978 and the text's MBE of 0.012 for the proposed model differ from Table 4 (0.9895, 0.0296), and one sentence swaps the MAE and RMSE labels. This is unrelated to the generator match.
6. **Table 4's F1 scores.** For 5 of 6 models the printed F1 equals the harmonic mean of the printed precision and recall; for Linear Regression it does not (0.9052 printed, 0.9020 computed).

## Not explained

- **Rows beyond the tenth.** Table 3 prints 10 rows. Whatever lies in draws 10–999 of each block (and any dataset the figures use) is not shown, so nothing can be said about it.
- **Tables 4 and 5 and the figures.** No values from them were matched to a generator. Their columns have six values each, too few for a coincidental match to be told from chance, and the figures' data are not published.
- **The constants are not unique.** Several parameterisations give the same printed numbers (for example `1.6875 * u**3` for wind). Why the draws are scaled this way, and why the blocks are 1,000 apart, is unknown.
- **How the values entered the paper** is not established.

## Open checks

- Ask the corresponding author for the dataset and the code behind Table 3, which the Data availability statement offers by email.
- Look for a preprint, thesis or conference version by the same authors and compare its Table 3. None was fetched here.
- Check whether the figures of Sections 5.1 and 5.2 are plotted from the same columns.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## Technical notes

- The generator is NumPy's legacy `RandomState` (MT19937) with `np.random.seed(42)`; `rand`, `random_sample` and `uniform(0, 1, n)` give the same stream, and MATLAB's `rng(42)` equals it. Each double uses two 32-bit words, so "position k" means draw k counting from 0.
- Octave has no `rng`, so `replay.m` loads the MT19937 state from `mt19937_seed42_state.txt` (624 words, then the position word 1).
- The other six columns were located by correlating each printed column with every 10-draw window of the seed-42 stream, then fitting the map exactly.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 3, column 'Baseline_Consumption_kWh' | `np.random.seed(42)`, then `5 + 10 * np.random.random_sample(2010)` | `rng(42)`, then `5 + 10 * rand(2010, 1)` | 2000–2009 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table3.csv` | Table 3 as printed, with the paper's column names |
| `replay.py` | regenerates Table 3 with NumPy and compares every cell; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed42_state.txt` | the same recipe in MATLAB or GNU Octave, with the generator state Octave needs |
| `checks.py` | consistency and sensitivity checks, and the Table 4 / text comparison |
| `compare.csv` | published, generated (exact) and diff (published − generated) for every cell, written by `replay.py` |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (funding statement). "This research received no external funding."

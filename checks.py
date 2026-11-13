"""Consistency checks on Table 3 of PMC12526817 (Sensors 2025, 25(19), 6242) and a few other
numbers in the paper. Needs only NumPy; run `python checks.py`."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table3.csv', encoding='utf-8')))
COLS = [c for c in rows[0] if c != 'Row']
P = {c: np.array([float(r[c]) for r in rows]) for c in COLS}
B, O, S, W, T, PC, TC = (P[c] for c in COLS)

print('1. Relations among the printed Table 3 values (no generator needed)')
print(f'   Total_Renewable_Output_kWh = Solar + Wind within 0.001: {int((abs(S + W - T) <= 0.001 + 1e-9).sum())} of 10 rows')
print(f'   Optimized < Baseline: {int((O < B).sum())} of 10 rows')
f = (B - O) / T
print(f'   (Baseline - Optimized) / Total renewable output: {f.min():.2f} to {f.max():.2f} (all below 1: {bool((f < 1).all())})')
print(f'   Proposed coverage > Traditional coverage: {int((PC > TC).sum())} of 10 rows')
g = TC / PC
print(f'   Traditional / Proposed coverage: {g.min():.2f} to {g.max():.2f}')
h = PC / (T / B * 100)
print(f'   Proposed coverage / (Total / Baseline * 100): {h.min():.3f} to {h.max():.3f}')
print('   So the table is internally derived: the "optimized" consumption is the baseline minus 80-100 % of')
print('   the renewable output, and coverage is the renewable output as a share of the baseline.')

print('\n2. Rounding pattern')
cells = [r[c] for r in rows for c in COLS]
dec = [len(x.split('.')[1]) if '.' in x else 0 for x in cells]
print(f'   {len(cells)} cells, at most 3 decimals: {sum(d <= 3 for d in dec)}; with fewer than 3 (trailing zero dropped): {sum(d < 3 for d in dec)}')
print('   Consistent with values rounded to three decimals and printed without trailing zeros (the paper:')
print('   "values for figures and mathematical computations have been approximated to three decimal places").')


def gen(solar_k=0.2, wind_k=0.0005, wind_speed=15.0, base=(5, 10), red=(0.8, 0.2), trad=(0.7, 0.2),
        seed=42, shift=0, rounded_total=False, rounded_inputs=False):
    """Table 3 from the recipe in replay.py, with one thing changed at a time."""
    d = np.random.RandomState(seed).random_sample(4010 + 1000)
    u = lambda b: d[1000 * b + shift:1000 * b + shift + 10]
    s = solar_k * u(0)
    w = wind_k * (wind_speed * u(1)) ** 3
    t = s + w
    if rounded_total:
        t = np.round(s, 3) + np.round(w, 3)
    b = base[0] + base[1] * u(2)
    o = b - t * (red[0] + red[1] * u(3))
    pc = t / b * 100
    if rounded_inputs:
        pc = np.round(t, 3) / np.round(b, 3) * 100
    tc = pc * (trad[0] + trad[1] * u(4))
    return [b, o, s, w, t, pc, tc]


def n_ok(G):
    return sum(int((abs(np.round(g, 3) - p) < 1e-9).sum()) for g, p in zip(G, (B, O, S, W, T, PC, TC)))


print('\n3. How sensitive the match is (cells of 70 reproduced at three decimals)')
variants = [
    ('recipe in replay.py', {}),
    ('seed 43 instead of 42', {'seed': 43}),
    ('every block starts 1 draw late', {'shift': 1}),
    ('solar coefficient 0.21 instead of 0.2', {'solar_k': 0.21}),
    ('wind coefficient 0.00051 instead of 0.0005', {'wind_k': 0.00051}),
    ('wind speed range 0-16 instead of 0-15', {'wind_speed': 16.0}),
    ('baseline 5 + 10u replaced by 5 + 11u', {'base': (5, 11)}),
    ('reduction 0.75 + 0.2u', {'red': (0.75, 0.2)}),
    ('traditional factor 0.7 + 0.25u', {'trad': (0.7, 0.25)}),
    ('Total built from the rounded Solar and Wind', {'rounded_total': True}),
    ('coverage built from the rounded Total and Baseline', {'rounded_inputs': True}),
]
for name, kw in variants:
    print(f'   {name}: {n_ok(gen(**kw))} of 70')
print('   Derived columns use the unrounded values; using the rounded printed values loses cells (last two lines).')

print('\n4. How close the generated cells come to the edge of their rounding interval')
G = gen()
worst = max(abs(p - g) for g_, p_ in zip(G, (B, O, S, W, T, PC, TC)) for g, p in zip(g_, p_))
names = COLS
where = max(((abs(p - g), names[j], i + 1) for j, (g_, p_) in enumerate(zip(G, (B, O, S, W, T, PC, TC))) for i, (g, p) in enumerate(zip(g_, p_))))
print(f'   largest |published - generated| over the 70 cells: {worst:.2e} (a printed value can differ by at most 5.0e-04); '
      f'it is {where[1]}, row {where[2]}')

print('\n5. Statements in the text that Table 3 can be checked against (5.2)')
print(f'   "7.617 kWh and 14.063 kWh were reduced to 7.537 kWh and 12.984 kWh": rows 1 and 3 read '
      f'{B[0]}->{O[0]} and {B[2]}->{O[2]}')
print(f'   "renewable coverage ... up to 11.874% ... only 8.666%": maximum proposed coverage {PC.max()} (row {PC.argmax() + 1}), '
      f'traditional in that row {TC[PC.argmax()]}')
print(f'   the text also says solar and wind supply "up to 30%" of demand; the largest coverage in Table 3 is {PC.max()} %.')

print('\n6. Table 4 against the text of section 5.3 (MAE, RMSE, R2, MBE)')
table4 = {  # as printed in Table 4: MAE, RMSE, R2, MBE
    'Proposed': (0.2369, 0.2980, 0.9895, 0.0296), 'Linear Regression': (0.9971, 1.2448, 0.8182, -0.0139),
    'Random Forest': (0.6269, 0.7859, 0.9275, -0.0508), 'SVM': (0.6973, 0.8866, 0.9077, -0.0267),
    'LSTM': (0.4987, 0.6227, 0.9545, -0.0226), 'XGBoost': (0.5921, 0.7394, 0.9358, -0.0062)}
text = {  # the first set of figures the section gives per model: MAE, RMSE, R2, MBE
    'Proposed': (0.237, 0.298, 0.978, 0.012),   # the sentence labels these RMSE and MAE "respectively", i.e. swapped
    'Linear Regression': (0.958, 1.206, 0.801, 0.145), 'Random Forest': (0.641, 0.802, 0.891, 0.068),
    'SVM': (0.707, 0.897, 0.865, 0.093), 'LSTM': (0.477, 0.612, 0.925, 0.041), 'XGBoost': (0.725, 0.832, 0.872, 0.075)}
bad = 0
for m, tv in table4.items():
    x = text[m]
    diff = [name for name, a, b in zip(('MAE', 'RMSE', 'R2', 'MBE'), tv, x) if abs(round(a, 3) - b) > 0.0005 + 1e-9]
    bad += len(diff)
    print(f'   {m}: Table 4 {tv}; text {x}; differs in {", ".join(diff) or "nothing"}')
print(f'   {bad} of 24 figures differ at three decimals between the first set of figures in the text and Table 4.')
print('   (The text later quotes MAE and RMSE for Random Forest and SVM that do match Table 4: 0.627/0.786 and 0.697/0.887.)')

print('\n7. Table 4 F1 score against precision and recall')
prec = {'Proposed': (0.9783, 0.9764, 0.9774), 'Linear Regression': (0.9204, 0.8843, 0.9052), 'Random Forest': (0.9691, 0.9235, 0.9457),
        'SVM': (0.9552, 0.9215, 0.9381), 'LSTM': (0.9626, 0.9607, 0.9617), 'XGBoost': (0.9753, 0.9313, 0.9528)}
n_f1 = 0
for m, (p, r, f1) in prec.items():
    ok = abs(2 * p * r / (p + r) - f1) < 6e-5
    n_f1 += ok
    print(f'   {m}: 2PR/(P+R) = {2 * p * r / (p + r):.4f}, printed {f1}')
print(f'   {n_f1} of 6 models: F1 equals the harmonic mean of the printed precision and recall (to 4 decimals).')

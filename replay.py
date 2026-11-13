"""Regenerate Table 3 of PMC12526817 (Sensors 2025, 25(19), 6242) from NumPy's legacy seeded stream
and compare every printed cell with the generated value.

Recipe: np.random.seed(42), then five blocks of the uniform stream, each starting at a multiple of
1000 draws (positions 0, 1000, 2000, 3000, 4000), the first 10 draws of each block used for the
10 rows of Table 3. Writes compare.csv and exits non-zero unless every cell is reproduced at the
printed precision (three decimals, as the paper states; trailing zeros are not printed).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROWS = 10


def generate():
    """The seven columns of Table 3, unrounded."""
    np.random.seed(42)
    draws = np.random.random_sample(4000 + ROWS)   # same stream as np.random.rand / uniform(0, 1)
    u = lambda block: draws[1000 * block:1000 * block + ROWS]
    solar = 0.2 * u(0)                                    # block 0: uniform on [0, 0.2)
    wind = 0.0005 * (15 * u(1)) ** 3                      # block 1: 0.0005 * speed^3, speed uniform on [0, 15)
    total = solar + wind
    baseline = 5 + 10 * u(2)                              # block 2: uniform on [5, 15)
    optimized = baseline - total * (0.8 + 0.2 * u(3))     # block 3: 80-100 % of the renewable output is subtracted
    proposed = total / baseline * 100                     # coverage = renewable output / baseline, in %
    traditional = proposed * (0.7 + 0.2 * u(4))           # block 4: 70-90 % of the proposed coverage
    return {
        'Baseline_Consumption_kWh': baseline,
        'Optimized_Consumption_kWh': optimized,
        'Solar_Output_kWh': solar,
        'Wind_Output_kWh': wind,
        'Total_Renewable_Output_kWh': total,
        'Proposed_Model_Coverage_%': proposed,
        'Traditional_Model_Coverage_%': traditional,
    }


def main():
    rows = list(csv.DictReader(open(HERE / 'table3.csv', encoding='utf-8')))
    gen = generate()
    cols = list(gen)
    header = ['Row']
    for c in cols:
        header += [f'{c}_published', f'{c}_generated', f'{c}_diff']
    out, ok, n = [], 0, 0
    per_col = {c: 0 for c in cols}
    for i, r in enumerate(rows):
        line = [r['Row']]
        for c in cols:
            pub, g = float(r[c]), float(gen[c][i])
            d = pub - g
            line += [r[c], repr(g), '0' if d == 0 else f'{d:.2e}']
            n += 1
            if abs(round(g, 3) - pub) < 1e-9:      # printed value = generated value rounded to 3 decimals
                ok += 1
                per_col[c] += 1
        out.append(line)
    with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out)
    for c in cols:
        print(f'{c}: {per_col[c]} of {len(rows)} cells reproduced')
    print(f'\n{ok} of {n} published cells of Table 3 reproduced at three decimals.')
    sys.exit(0 if ok == n else 1)


if __name__ == '__main__':
    main()

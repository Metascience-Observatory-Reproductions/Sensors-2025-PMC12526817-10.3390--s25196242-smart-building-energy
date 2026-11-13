% Regenerate Table 3 of PMC12526817 (Sensors 2025, 25(19), 6242) and compare it with table3.csv.
% Runs in MATLAB and in GNU Octave. rng(42) in MATLAB gives the same stream as NumPy's
% np.random.seed(42); Octave has no rng(), so the same Mersenne Twister state is loaded from
% mt19937_seed42_state.txt (624 state words plus the position word, as Octave expects).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed42_state.txt'));
else
  rng(42);
end
u = rand(4010, 1);
blk = @(b) u(1000*b + (1:10));          % the first 10 draws of block b (0-based)

solar     = 0.2 * blk(0);
wind      = 0.0005 * (15 * blk(1)) .^ 3;
total     = solar + wind;
baseline  = 5 + 10 * blk(2);
optimized = baseline - total .* (0.8 + 0.2 * blk(3));
proposed  = total ./ baseline * 100;
trad      = proposed .* (0.7 + 0.2 * blk(4));

G = [baseline optimized solar wind total proposed trad];
P = dlmread('table3.csv', ',', 1, 1);   % skip the header row and the Row column
names = {'Baseline_Consumption_kWh', 'Optimized_Consumption_kWh', 'Solar_Output_kWh', ...
         'Wind_Output_kWh', 'Total_Renewable_Output_kWh', 'Proposed_Model_Coverage_%', ...
         'Traditional_Model_Coverage_%'};
ok = abs(round(1000 * G) / 1000 - P) < 1e-9;
for j = 1:7
  fprintf('%s: %d of 10 cells reproduced\n', names{j}, nnz(ok(:, j)));
end
fprintf('\n%d of %d published cells of Table 3 reproduced at three decimals in MATLAB/Octave.\n', nnz(ok), numel(ok));

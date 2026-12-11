# Does subgroup recalibration help with finite calibration data?

We implemented a step-ECDF version of the residual-feature recalibration approach in Section 3.4 of Kuleshov, Fenner and Ermon (ICML 2018), then tested a simple extension: separate fits for two predefined feature groups. This is not a reproduction of the original neural-model experiments, an author's code execution or a claim of algorithmic novelty.

The registered primary result did not favor the extension. Equal weighting of four dataset means gave **+0.2676 percentage points** for group minus global worst-group absolute central-90% coverage error; positive means worse. The registered four-dataset resampling interval was **[-0.6079, +1.2272] percentage points**. It resamples only these four dataset means, not a representative population of tasks or training seeds.

| Dataset | Raw Gaussian proxy | Global residual CDF | Group residual CDF | Global normalized conformal |
|---|---:|---:|---:|---:|
| Concrete | 6.160 pp | 4.539 pp | 5.065 pp | 4.235 pp |
| Energy heating | 7.214 pp | 7.565 pp | 6.579 pp | 7.232 pp |
| Airfoil noise | 4.557 pp | 3.710 pp | 3.551 pp | 4.025 pp |
| Yacht resistance | 11.687 pp | 13.931 pp | 15.620 pp | 11.698 pp |

Entries are mean worst-group absolute central-90% coverage errors over eight fixed splits. Smaller is better; interval widths and actual group sample sizes must also be examined. The groups use the first input feature relative to its training-set median, not demographics or labels. On Yacht, at least one small calibration group triggered the prespecified global fallback in all eight splits; some other-group fits still differed from global. That limited evidence is kept rather than removing the dataset or changing the groups.

## Actual execution

32 fitted random forests, 64 trees each, on four official UCI datasets with eight fixed hash-defined feature-identity splits. A disjoint calibration partition fits the residual CDF. Exact repeated feature vectors stay in the same partition; broader building-shape, hull and experimental-campaign dependencies remain. The energy data are simulations, not measured occupied-building outcomes. Forest tree spread is a naive uncertainty proxy, not a Bayesian posterior. No settings or groups were tuned after outcomes.

Training/analysis were frozen at 6f272bb before the first execution. Protocol 778fb09 preceded acquisition and model fitting. Primary outputs, trees, residuals, all intervals and first aggregate analysis are retained and hash-bound. The step-CDF/generalized-inverse choice differs from interpolated isotonic regression; finite-sample results do not establish or contradict the paper's asymptotic i.i.d. calibration guarantee.

## Validation and one checker failure

Independent original-file parsing and SHA verification passed for all four datasets. A standalone traversal of the saved 2,048 trees checked 1,847,808 row/tree predictions, then reconstructed means, scales, exact feature-identity splits, all residual scores, quantiles, 205,596 interval cells and threshold probabilities. All 32 four-arm interval metric records, primary paired differences, dataset averages and registered resampling interval matched independent calculations.

The first independent checker failed because NumPy compared float32 feature arrays against scalars after downcasting thresholds. Scikit-learn stores thresholds as float64 and compares them with float32 inputs promoted to double. Correcting the checker's comparison precision made the replay pass. The original failed log is retained. No training outputs, model settings or scientific results were changed to fix this checker.

## Application and limits

The coverage review desk exposes nominal versus observed coverage, both predefined groups, interval width and the calibration data behind each fit. A threshold replay lets a reader choose a proposed outcome threshold and model probability cutoff, then inspect the accepted set and its observed frequency in the same held-out sample. This is exploratory replay, not a separately validated acceptance policy or certification of engineering safety. A saved case can be exported with its split, source attribution, model settings and numerical bounds.

More calibration data, alternative prespecified groups and matched-width comparisons would be reasonable future tests. They have not been run. No direct outreach was sent.

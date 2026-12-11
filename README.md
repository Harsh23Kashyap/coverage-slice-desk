# Coverage Slice Desk

A finite-data subgroup recalibration study related to Kuleshov, Fenner and Ermon's calibrated regression work. Explore actual interval coverage, group sample sizes and held-out decision replays.

[Interactive desk](https://harsh23kashyap.github.io/coverage-slice-desk/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md)

The proposed group-specific residual CDF did not improve the registered worst-group coverage metric overall. Global recalibration, raw forest-spread and normalized conformal controls remain visible. The +0.2676 percentage-point primary difference and uncertainty are reported without turning the null result into an improvement claim.

## Actual work

All nine pages of the 2018 paper were read. This implements its residual-feature idea with a step empirical CDF; it does not run the original author's code or reproduce the neural-model results. 32 actual random forests were fitted on four official UCI datasets, eight frozen feature-identity splits each. Every tree, calibration score, interval and first aggregate output is retained. Training and analysis code were frozen at 6f272bb before outcomes; protocol 778fb09 preceded fitting.

Independent source-file parsing, feature-identity split checks, standalone saved-tree traversal (1,847,808 row/tree predictions), interval reconstruction (205,596 cells), threshold probabilities and the registered primary analysis passed. The first checker failed due to scalar comparison precision; the original failed log and checker-only correction are preserved. No models or outcomes were changed.

## Application

Select any of 32 dataset/split conditions, compare nine central interval levels, inspect individual held-out rows and export exact bounds. The threshold replay uses saved means/scales and calibration residuals, with an explicit same-test-sample caveat. It does not refit forests, certify engineering safety or establish a validated decision policy. Run data load separately and are SHA-256 checked against the index. There are no remote fonts or runtime libraries.

## Reproduction and checks

Python 3.11 with requirements.txt. In a separate empty execution directory, copy study/, SOURCE_MANIFEST.json, PROTOCOL.md and requirements.txt, create results/ and a virtual environment, and run `python study/acquire.py`. Acquisition verifies the recorded source manifest. `python study/run.py` refuses to replace a first execution. Run `study/validate.py`, `study/analyze.py` and `study/validate_analysis.py` in that order. The original source datasets remain in local sources/ and are not required merely to inspect saved results.

`python study/build_site.py` builds the static projection. `python study/check_release.py` binds every website run to saved science and verifies original terminal hashes; it does not retrain. `node study/check_browser.mjs` exercises the actual browser probability/decision functions against saved SciPy/ECDF gold. Serve website/ with a standard HTTP server. CI checks saved release evidence and browser functions, not cloud retraining.

Sources and transformed data attribution are in ATTRIBUTION.md. The paper's i.i.d./sufficient-data qualifications remain; feature duplicates are isolated across partitions but broader experimental dependencies can remain. Energy targets are building simulations. Manual VoiceOver speech, full contrast, OS reduced-motion and Lighthouse checks remain uncompleted.

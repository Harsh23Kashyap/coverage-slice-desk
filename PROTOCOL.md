# Frozen subgroup calibration experiment

Freeze this document before model fitting or inspecting test outcomes. No outcome-directed settings, subgroup changes or reruns.

## Data

Official UCI Concrete Compressive Strength (165, 1,030 rows, 8 features; target strength), Energy Efficiency (242, 768 rows, 8 features; heating target only), Airfoil Self-Noise (291, 1,503 rows, 5 features) and Yacht Hydrodynamics (243, 308 rows, 6 features). Energy consists of building simulations; the others are released experimental measurements. All CC BY 4.0; preserve creators, DOI and transformation attribution. Acquire originals and bind hashes before execution. No performance outcomes inspected during acquisition.

Eight predetermined split seeds 0..7. Canonical float64 feature vectors serialized with .17g comma format identify exact duplicates. Assign each feature identity by first 8 SHA256 bytes of `seed|feature-key`, divided by 2^64: <.6 train, <.8 calibration, otherwise test. No exact feature vector crosses partitions. Preserve original rows/duplicate weights. This does not isolate entire building geometries, yacht hulls or collection campaigns.

Each dataset/seed fits one RandomForestRegressor: 64 estimators, min_samples_leaf=5, max_features=1.0, bootstrap=True, random_state=seed, n_jobs=1. No tuning. Predict mean and population standard deviation of the 64 tree predictions. Floor scale at max(.05*training-target population standard deviation,1e-6). This forest spread is a naive uncertainty proxy, not a Bayesian posterior. Group by first feature <= training median vs > training median. Labels/test outcomes do not define the partition.

## Four fixed treatments

1. Raw Gaussian proxy: location/scale from the same forest.
2. Global residual ECDF: standardized calibration residuals z=(y-mu)/sigma, directly estimating the paper's Section 3.4 recalibration feature distribution.
3. Group residual ECDF: separate calibration residual distribution per predefined feature bin; if a group has fewer than 20 calibration rows use the global ECDF, recording fallback. This is an authored subgroup extension, not a new algorithmic novelty claim.
4. Global normalized split conformal: absolute standardized residuals, rank ceil((n+1)*coverage), symmetric interval. Rank beyond n gives infinite interval and must not be silently capped.

Step ECDF (right-inclusive) and order statistic generalized inverse are an explicit finite-sample implementation choice, not the paper's interpolated isotonic-regression implementation. Quantile q uses sorted residual index ceil(n*q)-1, bounded to support for 0<q<1. Raw Gaussian uses standard normal quantiles. Inspect q=.05,.10,...,.95 (19 levels). Central intervals have nominal coverage .1,.2,...,.9. No 0/1 endpoint quantiles.

## Primary and secondary outcomes

Primary per fitted model: max over the two predefined test groups of abs(observed central-90% coverage minus .9), group ECDF minus global ECDF (negative favors groups). If any test group is empty mark primary incomplete; do not discard/refit/redefine it. Report all 32 paired differences, means per dataset and equal-dataset-weighted mean. Bootstrap the four dataset means 2,000 times, seed 7139; describe it as resampling only these four datasets, not evidence of a population of tasks or training-seed uncertainty. Also show raw and conformal primary metrics, total coverage, both-group coverage and interval width (raw units and normalized by train target standard deviation). No best-performing seed selection.

Secondary: marginal 19-level quantile calibration error (mean squared frequency gap), central interval coverage/width curves and group gaps. Do not equate coverage with sharpness or accuracy. Keep base prediction error unchanged across arms. All test and calibration predictions, scores, row identities, forest trees and fitted constants are saved.

## Useful application

A saved prediction review desk: choose dataset/split/group/interval level, inspect actual intervals and outcomes, inspect calibration sample sizes/fallbacks, and export a source-bound case. A threshold probability calculator uses the saved model mu/sigma and global/group ECDFs; threshold/user confidence are exploratory and never refit the model or change the registered analysis. This is decision support demonstration, not certification of concrete strength, noise safety, building use or ship performance.

## Execution and validation

32 actual forests, one run, CPU only. Record environment/code commit before fitting. Failures retained, stop rather than replace seeds. Independently parse official data and reconstruct hashes/splits/group thresholds; replay every saved forest tree in standalone NumPy/Python traversal, independently reconstruct scales/ECDF quantiles/conformal ranks, every reported interval/coverage/width and the primary analysis. This is independent saved-model replay, not independent retraining. No author-source execution claim. Native desktop/phone interactions, error handling and real exports must be checked before deployment completion; exact-head CI, downloaded Pages artifact, committed and served bodies must agree.

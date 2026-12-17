# Xplore: RF vs LightGBM, first AlphaEarth experiment

Run date: 2026-11-18 (Pacific). Input files are the user-provided `features_train_ae_25.parquet` and `make_splits.py` (not duplicated in this bundle).

## Reproduce

Place the two input files in a directory named `upload/` alongside `xplore_model_comparison.py` and run:

```bash
pip install pandas pyarrow numpy scikit-learn lightgbm
python xplore_model_comparison.py --data-dir upload --output-dir experiment_results
```

## Design

- 2020 AlphaEarth A00-A63; missingness indicator and zero-filled missing values.
- Training labels: 0 and 1; label 4 (pond edge ring) relabeled 0; drop Central & West Asia Wang-only pond positives.
- Only `split == train` rows used for fitting and threshold tuning; `split == test` used for development evaluation. Excluded and buffer rows never train. `make_splits.cv_splits` implements buffered spatial validation.
- Five buffered spatial CV folds, pooled out-of-fold F1-optimal threshold, final fit on train, evaluation on untouched dev split.
- RF: 200 trees, 50% bootstrap sampling per tree, sqrt features, min leaf 2, seed 7.
- LightGBM: 300 estimators, learning rate .05, 31 leaves, min child samples 20, seed 7. These are provisional defaults, not tuned hyperparameters.

## Results

| Model | CV F1 | Dev F1 | Dev precision | Dev recall | Dev PR-AUC | CV-selected threshold |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RF | .9300 | .9509 | .9437 | .9582 | .9876 | .4010 |
| LightGBM | .9335 | .9525 | .9441 | .9612 | .9878 | .2642 |

LightGBM dev F1 improves by **0.0016** absolute; the modest improvement does **not** yet establish a meaningful generalization advantage. RF dev F1 is close to the collaborator's reported .951, providing a useful sanity check, though exact original script details remain unverified.

## Files

- `xplore_model_comparison.py`: runnable comparison.
- `experiment_results/model_comparison.csv`: model-level metrics.
- `experiment_results/{rf,lightgbm}_cv_folds.csv`: per-fold diagnostic metrics at threshold .5.
- `experiment_results/{rf,lightgbm}_dev_predictions.csv`: per-row dev probabilities and labels; `row_index` refers to the prepared DataFrame after filtering and index reset.
- `experiment_results/experiment_metadata.json`: configuration and limitations.

## Next experiments

1. Leave-one-region-out evaluation with matching label/filter rules, so geographic generalization can be compared.
2. Water-negative experiments, especially 10% river negatives; evaluate pond recall versus river specificity.
3. Obtain the two final-test feature Parquets to evaluate the 12 manual tiles and Rondônia only after methods are fixed.

Avoid tuning any model or post-processing on the 12 manual final-test tiles.

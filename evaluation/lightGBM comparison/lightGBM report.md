# Xplore: complete first-round classifier comparison

## Objective

Compare Random Forest (RF) and LightGBM on AlphaEarth 2020 pixel embeddings under the same spatial splitting and label rules, including optional 10% river-negative augmentation. This is an **initial model comparison**, not hyperparameter optimization.

## Experimental design

- Pixel features: A00-A63 plus missingness flag. No geographic IDs or coordinates are predictors.
- Training labels: `label==4` becomes non-pond; positive Wang-only examples from Central & West Asia are excluded; unresolved labels 2 and 3 are excluded.
- 108,305 training rows after filtering; 46,769 untouched dev-test rows after filtering.
- The same RF and LightGBM architectures and seeds as `xplore_model_comparison.py`.
- Each model's threshold is chosen on pooled 5-fold out-of-fold predictions from the **training portion only**, using the original spatial CV with buffers.
- Final test: 12 manually labeled tiles plus 1,689 Rondônia points; evaluation only. Predictions and all per-tile metrics are saved.
- LORO: `make_splits.loro_splits` with 10-km buffer, independently retraining the model for each left-out region; the threshold is the training-CV-selected fixed value.
- `rivers10`: append a seeded 10% sample of river + tidal river negatives stratified by region and water type to model training; restrict them to training folds in CV and exclude held-out regions during LORO.

## Validation summary

| Model | Spatial CV F1 | Dev F1 | Dev PR-AUC |
| --- | ---: | ---: | ---: |
| RF baseline | 0.9300 | 0.9509 | 0.9876 |
| LightGBM baseline | 0.9335 | 0.9525 | 0.9878 |

The improvement on the dev split is very small and does not predict a consistent final-test advantage.

## Out-of-geography results

| Experiment | LORO macro F1 (9 eligible regions) | 12-tile macro IoU | Rondônia pond recall | Rondônia river specificity | US LORO F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| RF baseline | 0.8749 | 0.4313 | 0.8596 | 0.3959 | 0.3577 |
| LightGBM baseline | 0.8644 | 0.4137 | 0.6693 | 0.7491 | 0.3398 |
| RF + 10% rivers | 0.8842 | 0.4259 | 0.8254 | 0.6041 | 0.4428 |
| LightGBM + 10% rivers | 0.8573 | 0.4087 | 0.3763 | 0.9461 | 0.2985 |

**Caution:** Central & West Asia is excluded from the LORO macro F1 because after the `nocwa` training-label rule its held-out examples have no positive class, making pond F1 non-informative. The raw file retains its zero F1 for auditing.

### Main findings

1. LightGBM yields marginally stronger development scores but weaker average manual-tile IoU and macro LORO F1 than RF.
2. LightGBM is more conservative on inland freshwater ponds: Rondônia baseline pond recall drops from 0.860 (RF) to 0.669 while river specificity increases from 0.396 to 0.749.
3. River-negative augmentation leads to a moderate RF trade-off (pond recall 0.825, river specificity 0.604) but a severe LightGBM trade-off (pond recall 0.376, river specificity 0.946).
4. RF + 10% rivers improves United States LORO F1 from 0.358 to 0.443, while LightGBM + rivers does not.
5. Large geographic variation remains. For example the baseline LightGBM IoU exceeds RF in Ecuador (0.615 vs 0.550), but is worse in Italy (0.399 vs 0.483) and France (0.295 vs 0.356).

## Reproducibility and interpretation limits

- RF dev F1 reproduces the collaborator's rounded .951, and training count matches 108,305, but our RF ground-truth results do not match all collaborator values. Our RF CV threshold is .401, versus .43 in the collaborator's report. Missing details of original implementation or seeds may explain some discrepancies. All comparative claims above are **within our matched pipeline**, not exact reproductions of their report.
- Hyperparameters were selected as reasonable starting values; no parameter search, multiple seeds, or bootstrap uncertainty estimates have yet been performed.
- Test tiles were selected in pond-dense regions. Macro tile IoU is descriptive for these sites, not an unbiased global accuracy estimate.
- The Rondônia point set is not a full segmentation mask; report pond recall and river specificity, not tile IoU.
- We have now inspected final-test performance. Do not tune models, choose decision thresholds, or optimize features based on these 12 tiles. Prefer training spatial CV; reserve any new untouched manual sites for later validation of decisions driven by this report.
- These experiments used AlphaEarth only. The uploaded v1 features have not yet been compared in this full workflow.

## Included outputs

- `experiment_results/model_comparison.csv`: baseline CV and dev metrics.
- `full_results/loro.csv`: per-region F1, precision, recall, PR-AUC and ROC-AUC (undefined in a one-class region).
- `full_results/per_tile.csv`: individual IoU, recall, specificity, precision, and confusion matrices for all 12 tiles.
- `full_results/rondonia.csv`: water-type specificity and pond recall.
- `full_results/*_test_predictions.parquet`: each model variant's probabilities, tile IDs and labels, suitable for mapping and later spatial post-processing.
- `xplore_model_comparison.py` and `xplore_full_evaluation.py`: reproducible scripts.

## Recommended next steps

1. Confirm exact RF threshold and preprocessing choices with the collaborator; use our matched RF as the comparison baseline until then.
2. Tune LightGBM using *training spatial CV only* (small and predeclared grid), then compare regional stability and a spatially independent dev holdout.
3. Add traditional Sentinel feature set, and consider nonlinear MLP or linear probe controls.
4. If river-vs-pond confusion remains, test connected-component/context methods using training/dev spatial folds, then validate on **new** untouched labeled geography.

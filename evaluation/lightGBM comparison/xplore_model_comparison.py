"""Fair RF vs LightGBM comparison on Xplore's AlphaEarth pixel data.

Run from the directory containing upload/ and make_splits.py:
  python xplore_model_comparison.py --data-dir upload --output-dir experiment_results

The manual final-test tiles are deliberately not used here.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from lightgbm import LGBMClassifier

import sys


FEATURES = [f"A{i:02d}" for i in range(64)] + ["ae_missing"]


def prepare(path):
    d = pd.read_parquet(path).copy()
    # README: ring0 + nocwa; the C&W Asia pond positives here are Wang-only.
    remove_cwa_wang = (
        (d.region == "Central & West Asia") & (d.label == 1)
        & (d.wang == 1) & (d.n_sources_pond == 1)
    )
    d = d.loc[~remove_cwa_wang & d.label.isin([0, 1, 4])].copy()
    d.loc[d.label == 4, "label"] = 0
    d["ae_missing"] = d[[f"A{i:02d}" for i in range(64)]].isna().any(axis=1).astype("int8")
    d[FEATURES] = d[FEATURES].fillna(0)
    d = d.reset_index(drop=True)
    return d


def build_model(name):
    if name == "rf":
        return RandomForestClassifier(
            n_estimators=200, max_samples=0.5, max_features="sqrt",
            min_samples_leaf=2, bootstrap=True, random_state=7, n_jobs=-1,
        )
    return LGBMClassifier(
        n_estimators=300, learning_rate=0.05, num_leaves=31,
        min_child_samples=20, random_state=7, n_jobs=-1, verbosity=-1,
    )


def scores(y, p, threshold):
    pred = p >= threshold
    return {
        "f1": float(f1_score(y, pred, zero_division=0)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "pr_auc": float(average_precision_score(y, p)),
        "roc_auc": float(roc_auc_score(y, p)),
    }


def select_threshold(y, p):
    # Out-of-fold spatial CV only; no dev-test threshold fitting.
    from sklearn.metrics import precision_recall_curve
    prec, rec, thresholds = precision_recall_curve(y, p)
    f1s = 2 * prec[:-1] * rec[:-1] / np.maximum(prec[:-1] + rec[:-1], 1e-12)
    best = np.flatnonzero(f1s == f1s.max())
    # Highest threshold in a tie = conservative tie-breaking.
    return float(thresholds[best[-1]])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path("upload"))
    parser.add_argument("--output-dir", type=Path, default=Path("experiment_results"))
    args = parser.parse_args()
    sys.path.insert(0, str(args.data_dir.resolve()))
    import make_splits as ms

    args.output_dir.mkdir(parents=True, exist_ok=True)
    d = prepare(args.data_dir / "features_train_ae_25.parquet")
    train = d[d.split == "train"]
    dev = d[d.split == "test"]
    print(f"Prepared {len(train):,} train rows, {len(dev):,} dev rows; {len(d):,} rows total", flush=True)
    results = []

    for name in ["rf", "lightgbm"]:
        print(f"\n{name}: five spatial CV folds", flush=True)
        oof = np.full(len(d), np.nan)
        fold_rows = []
        for fold, (tr, va) in enumerate(ms.cv_splits(d)):
            model = build_model(name)
            model.fit(d.loc[tr, FEATURES], d.loc[tr, "label"])
            p = model.predict_proba(d.loc[va, FEATURES])[:, 1]
            oof[va] = p
            fold_rows.append({"fold": fold, "train_rows": len(tr), "val_rows": len(va), **scores(d.loc[va, "label"], p, 0.5)})
            print(f"  fold {fold}: n_train={len(tr):,}, n_val={len(va):,}, F1@0.5={fold_rows[-1]['f1']:.4f}", flush=True)

        idx = train.index.to_numpy()
        assert np.isfinite(oof[idx]).all(), "Training rows missing OOF predictions"
        threshold = select_threshold(d.loc[idx, "label"].to_numpy(), oof[idx])
        cv_scores = scores(d.loc[idx, "label"], oof[idx], threshold)

        model = build_model(name)
        model.fit(train[FEATURES], train.label)
        pdev = model.predict_proba(dev[FEATURES])[:, 1]
        dev_scores = scores(dev.label, pdev, threshold)
        result = {"model": name, "threshold": threshold, "train_rows": len(train), "dev_rows": len(dev),
                  **{f"cv_{k}": v for k, v in cv_scores.items()},
                  **{f"dev_{k}": v for k, v in dev_scores.items()}}
        results.append(result)
        pd.DataFrame(fold_rows).to_csv(args.output_dir / f"{name}_cv_folds.csv", index=False)
        pd.DataFrame({"row_index": dev.index, "label": dev.label.to_numpy(), "probability": pdev}).to_csv(
            args.output_dir / f"{name}_dev_predictions.csv", index=False
        )
        print(f"  CV threshold={threshold:.4f}, CV F1={cv_scores['f1']:.4f}, dev F1={dev_scores['f1']:.4f}, dev PR-AUC={dev_scores['pr_auc']:.4f}", flush=True)

    pd.DataFrame(results).to_csv(args.output_dir / "model_comparison.csv", index=False)
    (args.output_dir / "experiment_metadata.json").write_text(json.dumps({
        "features": FEATURES,
        "label_rule": "label 4 -> 0; drop C&W Asia Wang-only positive; keep original label 0/1",
        "validation": "5-fold spatial CV with 10km buffer, threshold from pooled train OOF; untouched spatial dev test",
        "seed": 7,
        "limitations": "No manual final-test tile or LORO evaluation in this first run. RF hyperparameters from README; exact original preprocessing unverified.",
    }, indent=2))
    print("\nSaved", args.output_dir / "model_comparison.csv", flush=True)


if __name__ == "__main__":
    main()

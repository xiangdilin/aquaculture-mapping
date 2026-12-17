"""LORO and untouched ground-truth test evaluation of RF and LightGBM.

Requires xplore_model_comparison.py and uploaded input Parquets.
Runs two baseline models and optional river-negative variants.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score, jaccard_score

from xplore_model_comparison import FEATURES, prepare, build_model, select_threshold, scores


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=Path("upload"))
    p.add_argument("--output-dir", type=Path, default=Path("full_results"))
    p.add_argument("--water-negative", action="store_true", help="also run 10 percent river-negative variants")
    p.add_argument("--water-negative-only", action="store_true", help="run only river-negative variants, preserving existing baseline CSVs")
    return p.parse_args()


def get_negatives(data_dir):
    n = pd.read_parquet(data_dir / "features_waterneg_ae.parquet")
    n = n[n.water_type.isin(["river", "tidal_river"])].copy()
    # Fixed random sample of 10% within each region / water type.
    n = n.groupby(["region", "water_type"], group_keys=False).sample(frac=.10, random_state=7)
    n["ae_missing"] = n[FEATURES[:-1]].isna().any(axis=1).astype("int8")
    n[FEATURES] = n[FEATURES].fillna(0)
    return n.reset_index(drop=True)


def negative_training_rows(neg, selected_training, val=None, ms=None):
    nn = neg[neg.split == "train"].copy()
    if val is not None:
        near = ms.neighbour_mask(
            nn.zone.values, nn.bx.values, nn.by.values,
            val.zone.values, val.bx.values, val.by.values, 1,
        )
        # Exclude validation superblocks as well as the surrounding 10km buffer.
        nn = nn[(nn.cv_fold != val.cv_fold.iloc[0]) & ~near]
    return nn


def fit_model(name, tr, neg=None):
    model = build_model(name)
    fit = pd.concat([tr, neg], ignore_index=True) if neg is not None and len(neg) else tr
    model.fit(fit[FEATURES], fit.label)
    return model


def threshold_from_cv(d, name, ms, neg=None):
    oof = np.full(len(d), np.nan)
    for k, (tr, va) in enumerate(ms.cv_splits(d)):
        extra = negative_training_rows(neg, d.loc[tr], d.loc[va], ms) if neg is not None else None
        model = fit_model(name, d.loc[tr], extra)
        oof[va] = model.predict_proba(d.loc[va, FEATURES])[:, 1]
        print(f"    threshold fold {k} complete", flush=True)
    ix = d.index[d.split == "train"]
    return select_threshold(d.loc[ix, "label"].to_numpy(), oof[ix])


def full_test_results(test, p, threshold, experiment):
    pred = p >= threshold
    per_tile = []
    for tile, g in test[test.source == "manual"].groupby("tile", sort=True):
        ix = g.index.to_numpy()
        y = g.label.to_numpy(dtype=int)
        pred_tile = pred[ix]
        tp = np.sum((y == 1) & pred_tile)
        tn = np.sum((y == 0) & ~pred_tile)
        fp = np.sum((y == 0) & pred_tile)
        fn = np.sum((y == 1) & ~pred_tile)
        per_tile.append(dict(experiment=experiment, tile=tile, n=len(g), n_pond=int(sum(y)),
                             tp=int(tp), tn=int(tn), fp=int(fp), fn=int(fn),
                             iou=float(jaccard_score(y, pred_tile, zero_division=0)),
                             recall=float(recall_score(y, pred_tile, zero_division=0)),
                             specificity=float(tn/(tn+fp)) if (tn+fp) else np.nan,
                             precision=float(precision_score(y, pred_tile, zero_division=0))))
    r = test.source == "rondonia"
    rd = test[r].copy()
    rd["pred"] = pred[r.to_numpy()]
    ponds = rd[rd.class_name == "aquaculture"]
    river = rd[rd.class_name == "river_reservoir"]
    return per_tile, dict(experiment=experiment,
                          rond_pond_recall=float(ponds.pred.mean()),
                          rond_river_specificity=float((~river.pred).mean()),
                          rond_land_specificity=float((~rd.loc[rd.class_name == "land", "pred"]).mean()))


def main():
    args = parse_args()
    sys.path.insert(0, str(args.data_dir.resolve()))
    import make_splits as ms
    args.output_dir.mkdir(exist_ok=True, parents=True)
    d = prepare(args.data_dir / "features_train_ae_25.parquet")
    test = pd.read_parquet(args.data_dir / "features_test_v2_ae.parquet").reset_index(drop=True)
    assert set(test.label.unique()) <= {0, 1}
    test["ae_missing"] = test[FEATURES[:-1]].isna().any(axis=1).astype("int8")
    test[FEATURES] = test[FEATURES].fillna(0)
    neg = get_negatives(args.data_dir) if (args.water_negative or args.water_negative_only) else None
    baseline = pd.read_csv("experiment_results/model_comparison.csv").set_index("model")

    def previous(file):
        path = args.output_dir / file
        return pd.read_csv(path).to_dict("records") if args.water_negative_only and path.exists() else []
    tiles, rond, loro = previous("per_tile.csv"), previous("rondonia.csv"), previous("loro.csv")
    for model_name in ["rf", "lightgbm"]:
        variants = ["rivers10"] if args.water_negative_only else (["baseline", "rivers10"] if args.water_negative else ["baseline"])
        for variant in variants:
            experiment = f"{model_name}_{variant}"
            extra = neg if variant == "rivers10" else None
            print(f"\n{experiment}", flush=True)
            threshold = (float(baseline.loc[model_name, "threshold"]) if extra is None
                         else threshold_from_cv(d, model_name, ms, extra))
            train = d[d.split == "train"]
            extra_train = negative_training_rows(extra, train) if extra is not None else None
            model = fit_model(model_name, train, extra_train)
            p = model.predict_proba(test[FEATURES])[:, 1]
            tr, rr = full_test_results(test, p, threshold, experiment)
            tiles.extend(tr)
            rr["threshold"] = threshold
            rond.append(rr)
            predout = test[["source", "tile", "point_id", "row", "col", "label", "class_name"]].copy()
            predout["probability"] = p
            predout.to_parquet(args.output_dir / f"{experiment}_test_predictions.parquet", index=False)
            print(f"  test complete; threshold={threshold:.4f}; Rondônia pond recall={rr['rond_pond_recall']:.3f}, river spec={rr['rond_river_specificity']:.3f}", flush=True)

            for region, tridx, teidx in ms.loro_splits(d):
                # All nonexcluded regions participate in LORO, matching make_splits.py.
                # Negatives from the held-out region are prohibited from training.
                extra_region = None
                if extra is not None:
                    extra_region = extra[(extra.region != region) & (extra.split != "excluded")].copy()
                    held = d.loc[teidx]
                    near = ms.neighbour_mask(extra_region.zone.values, extra_region.bx.values,
                                             extra_region.by.values, held.zone.values,
                                             held.bx.values, held.by.values, 1)
                    extra_region = extra_region[~near]
                m = fit_model(model_name, d.loc[tridx], extra_region)
                pp = m.predict_proba(d.loc[teidx, FEATURES])[:, 1]
                sc = scores(d.loc[teidx, "label"], pp, threshold)
                loro.append(dict(experiment=experiment, region=region, n=len(teidx),
                                 threshold=threshold, **sc))
                print(f"  LORO {region}: F1={sc['f1']:.3f}", flush=True)

            pd.DataFrame(tiles).to_csv(args.output_dir / "per_tile.csv", index=False)
            pd.DataFrame(rond).to_csv(args.output_dir / "rondonia.csv", index=False)
            pd.DataFrame(loro).to_csv(args.output_dir / "loro.csv", index=False)

    print("\nAll evaluations saved", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Верифікація saliency predictions відносно UEyes ground truth.
Використання:
  python src/verify.py                          # SUM (за замовчуванням)
  python src/verify.py --model msinet          # MSI-Net
  python src/verify.py --pred_dir path/to/dir  # будь-яка директорія
"""
import sys
import os
import argparse
import warnings
import numpy as np
import cv2
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GT_DIR = ROOT / "UEyes_dataset" / "saliency_maps" / "heatmaps_3s"

sys.path.insert(0, str(ROOT / "UEyes-CHI2023" / "evaluation"))
import eval_heatmaps as heat

EPS = np.finfo(np.float32).eps


def load_gray(path: Path) -> np.ndarray:
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(path)
    return img.astype(np.float32)


def normalize01(m: np.ndarray) -> np.ndarray:
    mn, mx = m.min(), m.max()
    return (m - mn) / (EPS + mx - mn)


def run_verification(pred_dir: Path, out_csv: Path, model_name: str):
    pred_files = sorted(pred_dir.glob("*_saliencymap.png"))
    if not pred_files:
        print(f"No predictions in {pred_dir}.")
        sys.exit(1)

    records = []
    missing_gt = []

    for pred_path in pred_files:
        stem = pred_path.stem.replace("_saliencymap", "")
        gt_path = None
        for ext in (".png", ".jpg"):
            p = GT_DIR / (stem + ext)
            if p.exists():
                gt_path = p
                break

        if gt_path is None:
            missing_gt.append(stem)
            continue

        sal = load_gray(pred_path)
        gt = load_gray(gt_path)

        if sal.shape != gt.shape:
            sal = cv2.resize(sal, (gt.shape[1], gt.shape[0]), interpolation=cv2.INTER_LINEAR)

        sal_n = normalize01(sal)
        gt_n = normalize01(gt)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            auc_val = heat.auc(sal_n, gt_n)
            nss_val = heat.nss(sal_n, gt_n)
            cc_val = heat.cc(sal_n, gt_n)
            sim_val = heat.similarity(sal_n, gt_n)
            kld_val = heat.kldiv(sal_n, gt_n)

        records.append({
            "image": stem,
            "model": model_name,
            "auc": round(auc_val, 4),
            "nss": round(nss_val, 4),
            "cc": round(cc_val, 4),
            "sim": round(sim_val, 4),
            "kld": round(kld_val, 4),
        })

    if missing_gt:
        print(f"Warning: no GT for {len(missing_gt)} images: {missing_gt[:3]}")

    if not records:
        print("No results computed.")
        sys.exit(1)

    df = pd.DataFrame(records)
    df.to_csv(out_csv, index=False)

    print(f"\n=== {model_name} verification (N={len(df)}) ===")
    for col in ["auc", "nss", "cc", "sim", "kld"]:
        m, s = df[col].mean(), df[col].std()
        print(f"  {col.upper():>4}: {m:.4f} ± {s:.4f}")
    print(f"\nSaved to {out_csv}")
    print(f"\n{'PASS' if df['auc'].mean() > 0.80 else 'FAIL'} AUC > 0.80: {df['auc'].mean():.4f}")
    print(f"{'PASS' if df['nss'].mean() > 0.90 else 'FAIL'} NSS > 0.90: {df['nss'].mean():.4f}")

    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="SUM", help="Model name (SUM or msinet)")
    parser.add_argument("--pred_dir", default=None, help="Path to predictions directory")
    args = parser.parse_args()

    model_name = args.model.upper()
    if args.pred_dir:
        pred_dir = Path(args.pred_dir)
    elif model_name == "MSINET":
        pred_dir = ROOT / "data" / "msinet_predictions"
    else:
        pred_dir = ROOT / "data" / "ueyes_predictions"
        model_name = "SUM"

    out_csv = ROOT / "data" / "results" / f"verification_{model_name.lower()}.csv"
    run_verification(pred_dir, out_csv, model_name)


if __name__ == "__main__":
    main()

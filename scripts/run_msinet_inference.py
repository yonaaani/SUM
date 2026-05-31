#!/usr/bin/env python3
"""
MSI-Net inference на UEyes зображеннях через TF2 HuggingFace Hub версію.
Використовує SALICON-trained модель (input 240x320).
Зберігає saliency maps у data/msinet_predictions/<stem>_saliencymap.png
"""
import os
import sys
import numpy as np
from pathlib import Path

# Вимкнути зайві TF логи
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["CUDA_VISIBLE_DEVICES"] = ""  # CPU inference (надійніше для TF2+CUDA12)

import tensorflow as tf
from huggingface_hub import snapshot_download
import cv2

MODEL_INPUT_H = 240
MODEL_INPUT_W = 320

IMAGES = [
    "8740d9.png", "4571a8.png", "f04d2e.png", "feec80.png", "f7344c.png",
    "fb6dd3.png", "f4a513.png", "5a64a8.png", "7c98c6.png", "57bb95.png",
    "483fb9.png", "e9b913.png", "52a3d2.png", "d8d582.png", "d88d22.png",
    "82361c.png", "a7ac1b.png", "0529f2.png", "33c037.png", "6f11a2.png",
    "00b8f8.png", "b9bf42.png", "3a8c09.png", "1b436f.png", "d60e75.png",
    "387531.png", "fdba74.png", "290bcd.png", "b47f5a.png", "4f9082.png",
]

ROOT = Path("/mnt/d/yonaaani/Course-work")
IMG_DIR = ROOT / "UEyes_dataset" / "images"
OUT_DIR = ROOT / "data" / "msinet_predictions"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def preprocess(img_path: Path) -> np.ndarray:
    img = cv2.imread(str(img_path))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (MODEL_INPUT_W, MODEL_INPUT_H))
    img = img.astype(np.float32) / 255.0
    return img[np.newaxis, ...]  # (1, H, W, 3)


def postprocess(pred: np.ndarray, orig_h: int, orig_w: int) -> np.ndarray:
    sal = pred.squeeze()
    sal = (sal - sal.min()) / (sal.max() - sal.min() + 1e-7)
    sal = cv2.resize(sal, (orig_w, orig_h), interpolation=cv2.INTER_LINEAR)
    return (sal * 255).astype(np.uint8)


def main():
    print("Downloading MSI-Net from HuggingFace Hub...")
    model_path = snapshot_download("alexanderkroner/MSI-Net")
    print(f"Model at {model_path}, loading...")
    model = tf.keras.models.load_model(model_path)
    print("Model loaded.")

    total = len(IMAGES)
    for i, img_name in enumerate(IMAGES, 1):
        stem = Path(img_name).stem
        out_path = OUT_DIR / f"{stem}_saliencymap.png"
        if out_path.exists():
            print(f"[{i}/{total}] {img_name} — skip")
            continue

        img_path = IMG_DIR / img_name
        if not img_path.exists():
            print(f"[{i}/{total}] {img_name} — NOT FOUND, skip")
            continue

        orig = cv2.imread(str(img_path))
        orig_h, orig_w = orig.shape[:2]

        inp = preprocess(img_path)
        pred = model(inp)
        if isinstance(pred, dict):
            pred = list(pred.values())[0]
        pred = pred.numpy()

        sal_map = postprocess(pred, orig_h, orig_w)
        cv2.imwrite(str(out_path), sal_map)
        print(f"[{i}/{total}] {img_name} — saved {sal_map.shape}")

    done = len(list(OUT_DIR.glob("*_saliencymap.png")))
    print(f"\nDone: {done}/{total} in {OUT_DIR}")


if __name__ == "__main__":
    main()

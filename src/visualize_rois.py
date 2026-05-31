"""
Накладає кольорові ROI-рамки на скріншоти.
Колір = фактичний рівень уваги (density):
  RED    = high  (density ≥ 1.5×)
  YELLOW = medium (density 0.8–1.5×)
  CYAN   = low   (density < 0.8×)
Суцільна рамка = MATCH з очікуванням, пунктир = MISMATCH.
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS = ROOT / "data" / "screenshots"
ROIS_DIR = ROOT / "data" / "rois"
SCORES_DIR = ROOT / "data" / "results"
OUT_DIR = ROOT / "data" / "results" / "annotated"

# BGR кольори
COLOR_HIGH   = (0,   60, 220)   # червоний
COLOR_MEDIUM = (0,  200, 255)   # жовтий
COLOR_LOW    = (200, 180,  0)   # блакитний
COLOR_TEXT_BG = (30, 30, 30)

FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.52
THICKNESS_MATCH = 3
THICKNESS_MISMATCH = 2


def actual_level(density: float) -> str:
    if density >= 1.5:
        return "high"
    if density >= 0.8:
        return "medium"
    return "low"


def level_color(level: str):
    return {"high": COLOR_HIGH, "medium": COLOR_MEDIUM, "low": COLOR_LOW}[level]


def draw_dashed_rect(img, pt1, pt2, color, thickness=2, dash=12):
    x1, y1 = pt1
    x2, y2 = pt2
    pts = [
        ((x1, y1), (x2, y1)),
        ((x2, y1), (x2, y2)),
        ((x2, y2), (x1, y2)),
        ((x1, y2), (x1, y1)),
    ]
    for (sx, sy), (ex, ey) in pts:
        dx, dy = ex - sx, ey - sy
        length = max(abs(dx), abs(dy))
        steps = length // dash
        for i in range(0, int(steps), 2):
            t0, t1 = i / steps, min((i + 1) / steps, 1)
            p0 = (int(sx + dx * t0), int(sy + dy * t0))
            p1 = (int(sx + dx * t1), int(sy + dy * t1))
            cv2.line(img, p0, p1, color, thickness)


def put_label(img, text, x, y, color):
    (tw, th), _ = cv2.getTextSize(text, FONT, FONT_SCALE, 1)
    # тінь
    cv2.rectangle(img, (x, y - th - 4), (x + tw + 4, y + 2), COLOR_TEXT_BG, -1)
    cv2.putText(img, text, (x + 2, y), FONT, FONT_SCALE, (255, 255, 255), 1, cv2.LINE_AA)


def annotate_ui(name: str, show: bool = False) -> bool:
    img_path = SCREENSHOTS / f"{name}.png"
    if not img_path.exists():
        for ext in (".jpg", ".jpeg"):
            p = SCREENSHOTS / (name + ext)
            if p.exists():
                img_path = p
                break
    if not img_path.exists():
        print(f"  Screenshot not found: {name}")
        return False

    rois_path = ROIS_DIR / f"{name}_rois.json"
    scores_path = SCORES_DIR / f"{name}_scores.csv"
    if not rois_path.exists() or not scores_path.exists():
        print(f"  Missing ROI or scores for {name}")
        return False

    img = cv2.imread(str(img_path))
    rois = json.load(open(rois_path))
    df = pd.read_csv(scores_path)
    # індекс по name для швидкого доступу
    df_idx = {row["name"]: row for _, row in df.iterrows()}

    for roi in rois:
        rname = roi["name"]
        x1, y1, x2, y2 = roi["x1"], roi["y1"], roi["x2"], roi["y2"]
        expected = roi.get("expected", "?")

        if rname not in df_idx:
            continue
        row = df_idx[rname]
        density = float(row["density"])
        score = float(row["score"])
        match = str(row["match_density"]) == "OK"
        level = actual_level(density)
        color = level_color(level)

        if match:
            cv2.rectangle(img, (x1, y1), (x2, y2), color, THICKNESS_MATCH)
        else:
            draw_dashed_rect(img, (x1, y1), (x2, y2), color, THICKNESS_MISMATCH)

        label = f"{rname} | {level} | d={density:.1f}x | s={score:.1f}%"
        put_label(img, label, x1, max(y1 - 2, 14), color)

    # Легенда
    lx, ly = 10, img.shape[0] - 70
    cv2.rectangle(img, (lx, ly), (lx + 340, ly + 65), (20, 20, 20), -1)
    cv2.putText(img, "HIGH (>=1.5x)   MEDIUM (0.8-1.5x)   LOW (<0.8x)", (lx+5, ly+18), FONT, 0.45, (200,200,200), 1)
    cv2.rectangle(img, (lx+5,  ly+25), (lx+20, ly+38), COLOR_HIGH,   -1)
    cv2.rectangle(img, (lx+80, ly+25), (lx+95, ly+38), COLOR_MEDIUM, -1)
    cv2.rectangle(img, (lx+200,ly+25), (lx+215,ly+38), COLOR_LOW,    -1)
    cv2.putText(img, "solid=MATCH  dashed=MISMATCH", (lx+5, ly+58), FONT, 0.42, (180,180,180), 1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"{name}_annotated.jpg"
    cv2.imwrite(str(out_path), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"  Saved: {out_path.name}")

    if show:
        cv2.imshow(name, cv2.resize(img, (1280, int(img.shape[0] * 1280 / img.shape[1]))))
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ui", default="all", help="UI name (e.g. airbnb) or 'all'")
    parser.add_argument("--show", action="store_true", help="show window")
    args = parser.parse_args()

    if args.ui == "all":
        names = sorted(p.stem.replace("_rois", "") for p in ROIS_DIR.glob("*_rois.json"))
        print(f"Annotating {len(names)} UIs...")
        ok = sum(annotate_ui(n) for n in names)
        print(f"\nDone: {ok}/{len(names)} annotated → data/results/annotated/")
    else:
        annotate_ui(args.ui, show=args.show)


if __name__ == "__main__":
    main()

"""Full pipeline: screenshots folder → heatmaps → scores CSV files."""
import argparse
import json
import subprocess
from pathlib import Path

from attention_score import load_heatmap, compute_scores, save_csv


def run_sum(img_path: Path, output_path: Path, sum_dir: str = "SUM", condition: int = 3) -> None:
    cmd = [
        "python", f"{sum_dir}/inference.py",
        "--img_path", str(img_path),
        "--condition", str(condition),
        "--output_path", str(output_path),
        "--heat_map_type", "HOT",
    ]
    subprocess.run(cmd, check=True)


def process_ui(
    screenshot: Path,
    rois_dir: Path,
    heatmaps_dir: Path,
    results_dir: Path,
    sum_dir: str,
) -> None:
    stem = screenshot.stem
    rois_file = rois_dir / f"{stem}_rois.json"
    heatmap_file = heatmaps_dir / f"{stem}_heatmap.png"
    scores_file = results_dir / f"{stem}_scores.csv"

    if not rois_file.exists():
        print(f"[SKIP] No ROI file for {stem}")
        return

    print(f"[{stem}] Generating heatmap...")
    run_sum(screenshot, heatmap_file, sum_dir)

    print(f"[{stem}] Computing Attention Scores...")
    heatmap = load_heatmap(str(heatmap_file))
    with open(rois_file, encoding="utf-8") as f:
        rois = json.load(f)

    results = compute_scores(heatmap, rois)
    save_csv(results, str(scores_file))
    print(f"[{stem}] Done → {scores_file}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Directory with screenshots")
    parser.add_argument("--rois", required=True, help="Directory with rois JSON files")
    parser.add_argument("--output", required=True, help="Directory for results CSV")
    parser.add_argument("--heatmaps", default="data/heatmaps")
    parser.add_argument("--sum_dir", default="SUM")
    args = parser.parse_args()

    screenshots_dir = Path(args.input)
    rois_dir = Path(args.rois)
    heatmaps_dir = Path(args.heatmaps)
    results_dir = Path(args.output)

    heatmaps_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    screenshots = sorted(screenshots_dir.glob("*.png")) + sorted(screenshots_dir.glob("*.jpg"))
    print(f"Found {len(screenshots)} screenshots")

    for screenshot in screenshots:
        process_ui(screenshot, rois_dir, heatmaps_dir, results_dir, args.sum_dir)


if __name__ == "__main__":
    main()

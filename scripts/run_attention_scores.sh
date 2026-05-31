#!/bin/bash
set -e
source ~/miniconda3/etc/profile.d/conda.sh
conda activate sum

ROOT=/mnt/d/yonaaani/Course-work
ROIS="$ROOT/data/rois"
HEATMAPS="$ROOT/data/heatmaps"
RESULTS="$ROOT/data/results"
mkdir -p "$RESULTS"

count=0
for roi_file in "$ROIS"/*_rois.json; do
    name=$(basename "$roi_file" _rois.json)
    heatmap="$HEATMAPS/${name}_saliencymap.png"
    out="$RESULTS/${name}_scores.csv"

    if [ ! -f "$heatmap" ]; then
        echo "[$name] SKIP — no heatmap"
        continue
    fi

    count=$((count + 1))
    echo "=== [$count] $name ==="
    python "$ROOT/src/attention_score.py" \
        --heatmap "$heatmap" \
        --rois "$roi_file" \
        --output "$out"
done

echo ""
echo "DONE. Score files: $(ls -1 $RESULTS | wc -l)"

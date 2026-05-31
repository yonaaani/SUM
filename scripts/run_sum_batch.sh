#!/bin/bash
set -e
source ~/miniconda3/etc/profile.d/conda.sh
conda activate sum
cd /mnt/d/yonaaani/Course-work/SUM

SCREENSHOTS=/mnt/d/yonaaani/Course-work/data/screenshots
HEATMAPS=/mnt/d/yonaaani/Course-work/data/heatmaps
mkdir -p "$HEATMAPS"

count=0
total=$(ls "$SCREENSHOTS"/*.png 2>/dev/null | wc -l)

for img in "$SCREENSHOTS"/*.png; do
    name=$(basename "$img" .png)
    count=$((count + 1))
    out="$HEATMAPS/${name}_saliencymap.png"
    if [ -f "$out" ]; then
        echo "[$count/$total] $name — skip (exists)"
        continue
    fi
    echo "[$count/$total] $name — running..."
    python inference.py --img_path "$img" --condition 3 --output_path "$HEATMAPS" 2>&1 | grep -E "Saved|Error" || true
done

echo ""
echo "DONE. Heatmaps:"
ls -1 "$HEATMAPS" | wc -l

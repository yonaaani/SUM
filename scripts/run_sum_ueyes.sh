#!/usr/bin/env bash
# Запускає SUM inference на підвибірці UEyes зображень для верифікації.
# Вихід: data/ueyes_predictions/<name>_saliencymap.png

set -e

PROJ=/mnt/d/yonaaani/Course-work
CONDA_BASE=/home/koval/miniconda3
ENV_NAME=sum
IMAGES="8740d9.png 4571a8.png f04d2e.png feec80.png f7344c.png fb6dd3.png f4a513.png 5a64a8.png 7c98c6.png 57bb95.png 483fb9.png e9b913.png 52a3d2.png d8d582.png d88d22.png 82361c.png a7ac1b.png 0529f2.png 33c037.png 6f11a2.png 00b8f8.png b9bf42.png 3a8c09.png 1b436f.png d60e75.png 387531.png fdba74.png 290bcd.png b47f5a.png 4f9082.png"

source "$CONDA_BASE/etc/profile.d/conda.sh"
conda activate "$ENV_NAME"

cd "$PROJ/SUM"
mkdir -p "$PROJ/data/ueyes_predictions"

TOTAL=30
DONE=0
for IMG in $IMAGES; do
    STEM="${IMG%.*}"
    OUT="$PROJ/data/ueyes_predictions/${STEM}_saliencymap.png"
    if [ -f "$OUT" ]; then
        echo "skip $IMG (exists)"
        DONE=$((DONE + 1))
        continue
    fi
    echo "[$((DONE+1))/$TOTAL] $IMG"
    python inference.py \
        --img_path "$PROJ/UEyes_dataset/images/$IMG" \
        --condition 3 \
        --output_path "$PROJ/data/ueyes_predictions"
    # inference.py зберігає як <input_stem>_saliencymap.png в output_dir
    # якщо вихідний файл має інше ім'я — перейменуємо
    GENERATED="$PROJ/data/ueyes_predictions/${STEM}_saliencymap.png"
    [ -f "$GENERATED" ] || echo "WARNING: expected $GENERATED not found"
    DONE=$((DONE + 1))
done

echo "Done: $DONE/$TOTAL heatmaps in data/ueyes_predictions/"

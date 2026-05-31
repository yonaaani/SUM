#!/usr/bin/env bash
# Запуск Flask saliency сервера в WSL
# Виклик з Windows: wsl -d Ubuntu -- bash /mnt/d/yonaaani/Course-work/scripts/start_server.sh
source /home/koval/miniconda3/etc/profile.d/conda.sh
conda activate sum
cd /mnt/d/yonaaani/Course-work
echo "Starting SUM server on http://localhost:5000 ..."
python src/server.py

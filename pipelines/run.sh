#!/bin/bash
# Chạy một bước của pipeline, ví dụ:
#   pipelines/run.sh pipelines/01_cleaning/normalize.py 2022
#   T=170 pipelines/run.sh pipelines/03_skills/rule_a_extract.py tong_hop   # T = giới hạn thời gian (giây), tuỳ chọn
# Thứ tự đầy đủ: xem pipelines/README.md
export SPARK_LOCAL_IP=127.0.0.1 SPARK_LOCAL_HOSTNAME=localhost PYSPARK_PYTHON=python3
${T:+timeout $T} python3 "$@" 2>&1 | grep -v -E "WARN|Picked up|^\s*$|NativeCodeLoader|StatusLogger"

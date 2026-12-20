#!/bin/bash
export SPARK_LOCAL_IP=127.0.0.1 SPARK_LOCAL_HOSTNAME=localhost PYSPARK_PYTHON=python3
cd "$(dirname "$0")"; rm -f "${BD_OUT:-../../data/processed}/bang/b6_hieu_nang_lap.csv"
for lan in 1 2 3; do for pp in A B; do for n in 1 2 4; do
  python3 benchmark_repeat.py $pp $n $lan 2>/dev/null | grep '^{' >> benchmark.log
done; done; done
echo XONG >> benchmark.log

#!/usr/bin/env bash
# run_ladder.sh —— 10/50/100 × 2 轮；输出按「当天日期」分目录
set -uo pipefail

cd /d/work/qa-learning/week07/day46

JMETER="/d/apache-jmeter-5.6.3/bin/ApacheJMeter.jar"
JAVA="/c/Program Files/Java/jdk-17/bin/java"

DAY="$(date +%m%d)"        # 1212
OUT="result/$DAY"          # result/1212
mkdir -p "$OUT"            # 必须先建：-l 和 mv 都不会替你建目录

[ -f ladder.jmx ] || { echo "错误：ladder.jmx 不存在"; exit 1; }

for n in 10 50 100; do
  for r in 1 2; do
    jtl="$OUT/ladder-$n-r$r.jtl"
    rm -f "$jtl"                                  # -l 是追加，先删
    echo "===== ${n} threads / round $r → $jtl ====="
    timeout -k 5 75 "$JAVA" -jar "$JMETER" -n -t ladder.jmx \
      -Jthreads=$n -Jramp=5 -Jduration=30 \
      -l "$jtl" -j "$OUT/jm-$n-r$r.log"
    rc=$?
    echo "    exit=$rc   $([ $rc -eq 124 ] && echo '← 被 timeout 强杀，正常')"
  done
done

echo "===== all done ====="
ls -l "$OUT"/*.jtl
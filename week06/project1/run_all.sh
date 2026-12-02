#!/usr/bin/env bash
cd "$(dirname "$0")/../.." || exit 1

fail=0
for env in test prod; do
    out=$(python -m pytest --env=$env --alluredir=reports/allure-$env 2>&1)
    code=$?
    echo "$env: $(echo "$out" | tail -1) (exit=$code)"
    [ $code -ne 0 ] && fail=1
done

# 出两份可以拿走的报告
for env in test prod; do
    allure generate reports/allure-$env -o reports/report-$env --clean
done

exit $fail
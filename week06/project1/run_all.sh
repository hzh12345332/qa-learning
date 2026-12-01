#!/usr/bin/env bash
cd "$(dirname "$0")/../.." || exit 1

fail=0
for env in test prod; do
    out=$(python -m pytest --env=$env 2>&1)
    code=$?
    echo "$env: $(echo "$out" | tail -1) (exit=$code)"
    [ $code -ne 0 ] && fail=1
done
exit $fail

echo "$env: $(echo "$out" | tail -1)"
if [ $code -ne 0 ]; then
    echo "$out" | tail -20          # 失败了才把尾巴露出来
    fail=1
fi
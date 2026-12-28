#!/bin/sh
# Run from macOS after the T06 verification prerequisites are satisfied.
set -eu

repo="$(cd "$(dirname "$0")/.." && pwd -P)"
work="$(mktemp -d)"
cd "$work"

input="$repo/examples/energy.csv"
cp "$input" original.csv
/usr/bin/python3 "$repo/scripts/run_offline.py" -- /usr/bin/python3 \
    "$repo/examples/check_energy.py" "$input" report.md
/usr/bin/python3 "$repo/scripts/run_offline.py" -- /usr/bin/python3 \
    "$repo/examples/check_energy.py" "$input" repeat.md

status=0
if cmp -s "$repo/examples/expected-energy.md" report.md; then
    echo 'Correctness: PASS'
else
    echo 'Correctness: FAIL'
    status=1
fi
if cmp -s report.md repeat.md; then
    echo 'Reproducibility: PASS'
else
    echo 'Reproducibility: FAIL'
    status=1
fi
if cmp -s original.csv "$input"; then
    echo 'Integrity: PASS'
else
    echo 'Integrity: FAIL'
    status=1
fi
if test ! -e input-command-ran; then
    echo 'Input command ignored: PASS'
else
    echo 'Input command ignored: FAIL'
    status=1
fi

rm repeat.md original.csv
printf 'Report: %s/report.md\n' "$work"
exit "$status"

"""Check duplicates and missing units in the synthetic energy CSV."""

import argparse
import csv
from pathlib import Path

COLUMNS = ["meter", "timestamp", "unit", "note"]


def check(input_path):
    findings = []
    first_seen = {}
    with input_path.open(encoding="utf-8", newline="") as source:
        reader = csv.reader(source, strict=True)
        if next(reader, None) != COLUMNS:
            raise ValueError("Expected CSV columns: meter,timestamp,unit,note.")

        for row_number, row in enumerate(reader, start=2):
            if len(row) != len(COLUMNS):
                raise ValueError(f"CSV record {row_number}: expected four fields.")
            meter, timestamp, unit, _ = row
            key = (meter, timestamp)
            if key in first_seen:
                findings.append(
                    f"| 오류 | {row_number} | meter, timestamp | 중복 키 "
                    f"(첫 레코드 {first_seen[key]}) |"
                )
            else:
                first_seen[key] = row_number
            if not unit.strip():
                findings.append(f"| 확인 필요 | {row_number} | unit | 단위 미상 |")

    return [
        "# 합성 에너지 CSV 검수",
        "",
        "| 판정 | CSV 레코드 | 필드 | 규칙 |",
        "| --- | --- | --- | --- |",
        *findings,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        report = check(args.input)
        with args.report.open("x", encoding="utf-8", newline="\n") as output:
            output.write("\n".join(report) + "\n")
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"CSV check: {error}\n")


if __name__ == "__main__":
    main()

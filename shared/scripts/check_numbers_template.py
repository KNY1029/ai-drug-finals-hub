"""
공통 보고서 수치 자동 검산 템플릿 (check_numbers_template.py)

보고서(.md)에 등장하는 주요 수치(소수점 포함 숫자, 정수 등)가
지정된 결과 폴더의 원본 CSV/JSON 파일에 실제로 존재하는지 대조합니다.
"""
from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
# Reproduction runs must not die on a print(). Consoles whose default encoding
# is not UTF-8 (e.g. Korean Windows cp949) cannot encode characters such as the
# em dash, so stdout/stderr are re-encoded here before any output happens.
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # non-reconfigurable stream (e.g. piped buffer)
        pass
# ---------------------------------------------------------------------------

import argparse
import json
import re
from pathlib import Path


NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_.-])(-?\d+(?:,\d{3})*(?:\.\d+)?)(?![A-Za-z0-9_.-])")


def extract_numbers(text: str) -> set[str]:
    nums: set[str] = set()
    for m in NUMBER_RE.findall(text):
        cleaned = m.replace(",", "")
        nums.add(cleaned)
        try:
            val = float(cleaned)
            nums.add(f"{val:.2f}")
            nums.add(f"{val:.1f}")
            if val.is_integer():
                nums.add(str(int(val)))
        except ValueError:
            pass
    return nums


def collect_source_numbers(data_dir: Path) -> set[str]:
    source_nums: set[str] = set()
    for ext in ("*.json", "*.csv", "*.tsv"):
        for path in data_dir.rglob(ext):
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
                source_nums |= extract_numbers(text)
            except OSError:
                continue
    return source_nums


def main() -> int:
    parser = argparse.ArgumentParser(description="Check report numbers against source CSV/JSON files.")
    parser.add_argument("--report", required=True, type=Path, help="Path to report markdown file")
    parser.add_argument("--data", required=True, type=Path, help="Directory containing source CSV/JSON files")
    parser.add_argument("--ignore-small-ints", action="store_true", help="Ignore integers 0..20 (section/step numbers)")
    args = parser.parse_args()

    report_text = args.report.read_text(encoding="utf-8")
    source_nums = collect_source_numbers(args.data)

    report_raw = sorted(set(NUMBER_RE.findall(report_text)))
    unmatched: list[str] = []
    for raw in report_raw:
        cleaned = raw.replace(",", "")
        if args.ignore_small_ints and cleaned.isdigit() and 0 <= int(cleaned) <= 20:
            continue
        if cleaned not in source_nums:
            unmatched.append(raw)

    print(f"[check_numbers] Source numbers indexed: {len(source_nums)}")
    print(f"[check_numbers] Unique numbers in report: {len(report_raw)}")
    print(f"[check_numbers] Unmatched candidates: {len(unmatched)}")
    if unmatched:
        print("  -> Review these numbers:", ", ".join(unmatched[:50]))
        return 1
    print("[check_numbers] PASS: All checked numbers matched source files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""
공통 실행 전 점검 및 환경 스냅샷 기록 템플릿 (preflight_snapshot_template.py)

과목 프로젝트 실행 전 필수 파일/폴더 존재 여부를 확인하고,
재현성 증빙용 환경 스냅샷(JSON)을 저장합니다.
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
import datetime as dt
import json
import platform
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd: list[str]) -> str | None:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=10)
        return out.strip()
    except Exception:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight check & environment snapshot.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Project root directory")
    parser.add_argument("--require", nargs="*", default=[], help="Required relative paths")
    parser.add_argument("--out", type=Path, default=Path("env_snapshot.json"), help="Output snapshot JSON")
    args = parser.parse_args()

    missing = [rel for rel in args.require if not (args.root / rel).exists()]
    snapshot = {
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "os": platform.platform(),
        "python": sys.version,
        "git_head": run_cmd(["git", "-C", str(args.root), "rev-parse", "--short", "HEAD"]),
        "git_branch": run_cmd(["git", "-C", str(args.root), "rev-parse", "--abbrev-ref", "HEAD"]),
        "required_paths": args.require,
        "missing_paths": missing,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[preflight] Snapshot written to {args.out}")
    if missing:
        print(f"[preflight] FAIL - Missing required paths: {missing}")
        return 1
    print("[preflight] PASS - All required paths exist.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

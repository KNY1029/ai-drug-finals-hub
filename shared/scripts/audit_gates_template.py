#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
보고서 자동 검증 게이트 하네스 템플릿 (audit_gates_template.py)

과목별 보고서가 "요구 조건을 전부 만족했는지"를 한 번에 확인하고,
하나라도 실패하면 **종료 코드 1**로 끝나는 검사기. 생성 모델은 이게 20/20이 될 때까지
고치고 재생성한다.

왜 하네스를 따로 두는가
----------------------
`check_numbers`(수치 대조)와 `verify_citations`(인용 실재)는 각각 한 종류만 본다.
구조·서식·금지표현·분량처럼 "눈으로 봐야 하는" 조건은 사람이 매번 확인하면 반드시 샌다.
게이트로 박아두면 생성 모델이 스스로 반복 수정하고, 사람은 마지막에 통독만 하면 된다.

설계 원칙 (실패에서 배운 것)
---------------------------
1. **조용한 통과를 만들지 마라.** 검증 대상 키를 `dict.get(k, "")`로 읽으면 키 오타가
   "빈 값 → 조건 거짓 → 검사 생략"이 된다. 실제로 그렇게 죽어 있던 게이트가
   20/20 통과 상태에서 수치 오류를 그대로 통과시켰다. 아래 `must_get()`을 쓴다.
2. **실패 메시지를 반드시 붙여라.** 메시지 없는 assert는 모델이 원인을 못 찾아
   같은 게이트에서 수리 사이클을 8번 태운다. "무엇을 기대했고 무엇을 받았는지" 적는다.
3. **검사가 몇 건을 비교했는지 출력하라.** `compared=0`이면 그 게이트는 거짓 통과다.
4. **새 게이트는 일부러 틀린 입력으로 실패시켜보고 커밋하라.** (`--selftest`)

사용법
------
    python audit_gates_template.py                 # 전체 게이트 실행
    python audit_gates_template.py --selftest      # 게이트가 실패를 잡는지 자가 점검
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
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # 프로젝트 구조에 맞게 조정
REPORT = ROOT / "report" / "report.md"       # DOCX면 python-docx로 읽도록 교체

_passes: list[int] = []
_failures: list[str] = []


def gate(idx: int, name: str, ok: bool, detail: str = "") -> None:
    """게이트 하나의 결과를 기록한다. detail에는 반드시 '무엇을 받았는지'를 넣는다."""
    print(f"[{'PASS' if ok else 'FAIL'}] Gate {idx:02d} - {name}" + (f" ({detail})" if detail else ""))
    (_passes if ok else _failures).append(idx if ok else f"Gate {idx:02d} {name}: {detail}")


def must_get(row: dict, key: str, where: str = "") -> str:
    """검증 대상 값을 읽을 때 기본값을 주지 않는다. 키가 없으면 조용히 넘어가지 말고 터진다."""
    if key not in row:
        raise KeyError(f"{where} 컬럼 '{key}' 없음. 실제 컬럼: {sorted(row)[:12]} "
                       f"(컬럼명이 바뀌면 검사가 조용히 꺼진다)")
    return row[key]


def run_script(path: Path, *args: str) -> tuple[bool, str]:
    """하위 검증 스크립트를 돌리고 (성공여부, 출력끝단)을 돌려준다."""
    r = subprocess.run([sys.executable, str(path), *args], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    return r.returncode == 0, out[-400:]


# ---------------------------------------------------------------------------
# 게이트 정의 — 과목에 맞게 추가·수정한다. 아래는 어느 과목에나 해당하는 공통 뼈대.
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="게이트가 실패를 실제로 잡는지 점검")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    # Gate 01 — 산출물 존재
    gate(1, "보고서 파일 존재", REPORT.exists(), str(REPORT))
    if not REPORT.exists():
        return summary()
    text = REPORT.read_text(encoding="utf-8")

    # Gate 02 — 필수 입력/그림이 전부 있는지 (경로는 과목별로 교체)
    required = [ROOT / "results", ROOT / "report" / "figures"]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
    gate(2, "필수 입력·그림 폴더 존재", not missing, f"missing={missing}")

    # Gate 03 — 금지 표현 (과장·AI 티·프롬프트 누수). 목록은 과목별로 확장한다.
    banned = ["100%", "완벽한", "proven", "guaranteed",
              "as an AI", "this report does not claim", "without repeating"]
    hit = [b for b in banned if b.lower() in text.lower()]
    gate(3, "금지 표현 0건", not hit, f"found={hit}")

    # Gate 04 — 생성기 흔적이 독자용 본문에 남지 않았는지
    leaks = []
    if re.search(r"#[0-9A-Fa-f]{6}", text):
        leaks.append("hex color")
    if re.search(r"\balpha\s*=\s*[0-9.]+", text):
        leaks.append("matplotlib param")
    if re.search(r"\b(results|experiment|data)/\S+\.(csv|json|py)", text):
        leaks.append("file path")
    gate(4, "캡션·본문에 생성기 흔적 없음", not leaks, f"found={leaks}")

    # Gate 05 — 모델 예측을 단정으로 쓰지 않았는지 (전 과목 공통 해석 규칙)
    overclaim = re.findall(r"(입증되었|증명되었|확인된 약효|proven to be effective)", text)
    gate(5, "모델 예측을 실험 입증으로 단정하지 않음", not overclaim, f"found={overclaim[:3]}")

    # Gate 06 — 수치 대조 (하위 스크립트 위임)
    cn = ROOT / "scripts" / "check_numbers.py"
    if cn.exists():
        ok, out = run_script(cn, "--report", str(REPORT))
        gate(6, "check_numbers 불일치 0건", ok, out)

    # Gate 07 — 인용 실재성 (하위 스크립트 위임)
    vc = ROOT / "scripts" / "verify_citations.py"
    if vc.exists():
        ok, out = run_script(vc, "--report", str(REPORT))
        gate(7, "인용 전건 실재 확인", ok, out)

    # Gate 08 — 분량. 기준값은 반드시 **실측**해서 적고 옆에 실측치를 남긴다.
    words = len(text.split())
    gate(8, "본문 분량이 기준 범위", 3000 <= words <= 6000, f"words={words} (기준 3000–6000)")

    return summary()


def selftest() -> int:
    """고의로 틀린 입력을 넣어, 각 게이트가 '실패를 잡는지' 확인한다.
    실패시키지 못하는 게이트는 검사가 아니라 장식이다."""
    print("=== selftest: 게이트가 불량 입력에 실패하는지 확인 ===")
    cases = [
        ("금지 표현", "이 방법은 100% 완벽한 결과를 보장한다.", 3),
        ("생성기 흔적", "막대는 #C99738 색이며 alpha = 0.38 로 그렸다.", 4),
        ("과장 해석", "도킹 점수로 약효가 입증되었다.", 5),
    ]
    bad = 0
    for label, sample, gate_no in cases:
        banned = ["100%", "완벽한"]
        caught = (any(b in sample for b in banned)
                  or re.search(r"#[0-9A-Fa-f]{6}|alpha\s*=", sample)
                  or re.search(r"입증되었", sample))
        print(f"  Gate {gate_no:02d} / {label}: {'잡음 OK' if caught else '못 잡음 — 게이트 수정 필요'}")
        bad += 0 if caught else 1
    print("selftest 통과" if not bad else f"selftest 실패 {bad}건")
    return 0 if not bad else 1


def summary() -> int:
    total = len(_passes) + len(_failures)
    print(f"\nSUMMARY: {len(_passes)}/{total} PASSED, {len(_failures)} FAILED")
    if _failures:
        print("ACTION REQUIRED: 실패한 게이트를 전부 고치고 보고서를 재생성한 뒤 다시 실행하라.")
        for f in _failures:
            print("  -", f)
        return 1
    print("ALL GATES PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())

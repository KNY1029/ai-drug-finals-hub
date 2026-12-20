#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
인용 실재성 자동 검증 템플릿 (verify_citations_template.py)

보고서에 적힌 PMID / DOI / DailyMed SETID가 **실제로 존재하는 문헌인지**,
그리고 보고서가 주장하는 저자·연도·학술지와 **일치하는지** 조회해 대조한다.

왜 필요한가
-----------
생성 모델은 문단을 "줄이라"고 시켰을 때 그럴듯한 가짜 인용을 만들어내는 경향이 있다.
실제로 한 번의 축약 요청에서 존재하지 않는 논문 3건(저자·연도·PMID까지)이 생성됐다.
자동 수치 검산(check_numbers)은 이걸 잡지 못한다. 인용은 따로 검증해야 한다.

사용법
------
    # 1) 보고서에서 인용을 자동 추출해 전부 조회
    python verify_citations_template.py --report report/report.md

    # 2) 주장과 대조까지 하려면 claims JSON을 준다
    python verify_citations_template.py --report report/report.md --claims claims.json

claims.json 형식 (선택):
    {"21710279": {"author": "Soderlund", "year": "2012", "journal": "Arch Toxicol"}}

출력
----
각 인용에 대해 OK / MISMATCH / NOT FOUND 를 출력하고,
하나라도 실패하면 종료 코드 1을 반환한다 (CI/게이트에 물리기 좋음).

의존성: 표준 라이브러리만 사용 (urllib). 네트워크 필요.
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
import sys
import time
import urllib.parse
import urllib.request

UA = "citation-check/1.0"
TIMEOUT = 45


def _get_json(url: str) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def _head_ok(url: str) -> int:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status
    except Exception as e:
        return getattr(e, "code", 0)


def extract(text: str) -> dict[str, list[str]]:
    """보고서 본문에서 PMID / DOI / SETID 를 뽑는다.

    PDF에서 추출한 텍스트는 식별자 한가운데서 줄이 바뀌는 일이 잦다. 예를 들어
    `PMID:29392710`이 `PMID:29392` + 개행 + `710`으로 끊기면, 정리하지 않은 정규식은
    존재하는 다른 논문(PMID:29392)을 잡아 'OK'로 통과시켜 버린다. 그래서 먼저
    숫자 사이의 개행을 붙이고 공백을 정규화한다.
    """
    text = re.sub(r"(?<=\d)[ \t]*\r?\n[ \t]*(?=\d)", "", text)   # 숫자 중간 줄바꿈 복원
    text = re.sub(r"[ \t]*\r?\n[ \t]*", " ", text)               # 나머지 줄바꿈은 공백으로
    dois = {d.rstrip(".,;:)]}") for d in re.findall(r"\b(10\.\d{4,9}/[^\s,;)\]]+)", text)}
    return {
        "pmid": sorted(set(re.findall(r"PMID[:\s]\s*(\d{4,9})\b", text))),
        "doi": sorted(dois),                                      # 문장 끝 마침표 제거
        "setid": sorted(set(re.findall(r"SETID[:\s]\s*([0-9a-f-]{36})", text, re.I))),
    }


def check_pmids(pmids: list[str], claims: dict) -> list[tuple[str, str, str]]:
    """NCBI E-utilities esummary 로 한 번에 조회."""
    out: list[tuple[str, str, str]] = []
    if not pmids:
        return out
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
           f"?db=pubmed&retmode=json&tool=citation-check&id={','.join(pmids)}")
    data = (_get_json(url) or {}).get("result", {})
    for pid in pmids:
        rec = data.get(pid)
        if not rec or rec.get("error"):
            out.append(("NOT FOUND", f"PMID:{pid}", "PubMed에 없음 — 날조 의심"))
            continue
        got = f"{rec.get('sortfirstauthor','?')} ({rec.get('pubdate','?')[:4]}) {rec.get('source','?')}"
        want = claims.get(pid)
        status = "OK"
        if want:
            for field, key in (("author", "sortfirstauthor"), ("journal", "source")):
                if want.get(field) and want[field].split()[0].lower() not in str(rec.get(key, "")).lower():
                    status = "MISMATCH"
            if want.get("year") and want["year"] != str(rec.get("pubdate", ""))[:4]:
                status = "MISMATCH"
        out.append((status, f"PMID:{pid}", f"{got} | {rec.get('title','')[:70]}"))
    return out


def check_dois(dois: list[str]) -> list[tuple[str, str, str]]:
    """Crossref 로 DOI 가 실제 문헌으로 해결되는지 확인."""
    out: list[tuple[str, str, str]] = []
    for doi in dois:
        m = _get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        if not m or "message" not in m:
            out.append(("NOT FOUND", doi, "Crossref에서 해결되지 않음 — 날조 의심"))
            continue
        msg = m["message"]
        au = (msg.get("author") or [{}])[0]
        yr = (msg.get("issued", {}).get("date-parts") or [["?"]])[0][0]
        jr = (msg.get("container-title") or ["?"])[0]
        ti = (msg.get("title") or ["?"])[0]
        out.append(("OK", doi, f"{au.get('family','?')} ({yr}) {jr} | {ti[:60]}"))
        time.sleep(0.2)  # Crossref 예의
    return out


def check_setids(setids: list[str]) -> list[tuple[str, str, str]]:
    """FDA DailyMed 라벨 페이지가 실제로 존재하는지 확인."""
    out: list[tuple[str, str, str]] = []
    for sid in setids:
        url = f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={sid}"
        code = _head_ok(url)
        out.append(("OK" if code == 200 else "NOT FOUND", f"SETID:{sid[:8]}…", f"HTTP {code}"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", required=True, help="보고서 텍스트 파일 (.md/.txt). DOCX는 먼저 텍스트로 추출")
    ap.add_argument("--claims", help="PMID별 주장(저자/연도/학술지) JSON (선택)")
    args = ap.parse_args()

    text = open(args.report, encoding="utf-8").read()
    claims = json.load(open(args.claims, encoding="utf-8")) if args.claims else {}

    found = extract(text)
    print(f"추출: PMID {len(found['pmid'])}건, DOI {len(found['doi'])}건, SETID {len(found['setid'])}건\n")

    results = check_pmids(found["pmid"], claims) + check_dois(found["doi"]) + check_setids(found["setid"])
    bad = 0
    for status, ident, detail in results:
        if status != "OK":
            bad += 1
        print(f"[{status:9}] {ident:26} {detail}")

    print()
    if bad:
        print(f"FAIL: {bad}건이 실재 확인 실패 또는 주장 불일치. 해당 인용을 원자료와 대조하라.")
        return 1
    print(f"PASS: 인용 {len(results)}건 전부 실재 확인됨.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

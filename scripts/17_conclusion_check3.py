"""17_conclusion_check3: results2/16_final_conclusion.md(2026-11-27 최종본)에서 16 대조 이후 바뀐 문장만 다시 대조한다.

비유: 원장(00~16 결과 파일)과 맞춰 본 뒤 고친 줄만 다시 맞춰 본다. 고치지 않은 문장은 16_claims.csv 그대로다.
원본 pkl은 읽지 않는다. 새 분석·모델 학습 없음. 저장된 값을 읽고, 반올림만 비교한다.

항목마다 두 가지를 본다.
- 결론 파일에 그 문구가 실제로 들어 있는가 (phrase_in_text)
- 문구 속 숫자가 출처 파일 값과 같은가. 파일은 소수 넷째 자리, 결론은 셋째 자리라 0.0005 이내면 '일치(반올림)'

바뀐 문장: 44.4% 삭제, 7개 크기 분류 4/2/1, 43x42, 44x41, 63x62, 41x41, 25x27, 요약 첫 문장

출력 (results2/17_*, 기존 결과는 건드리지 않음)
- 17_changed_claims.csv
- 17_report.md

실행: .venv/bin/python scripts/17_conclusion_check3.py   (몇 초)
"""

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES2 = ROOT / "results2"
CONCLUSION = RES2 / "16_final_conclusion.md"


def rd(name):
    with open(RES2 / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load():
    sizes = {r["size"]: r for r in rd("15_sizes.csv")}
    ratio = {(r["size"], r["group"]): r for r in rd("15_defect_ratio.csv")}
    summ = {r["size"]: r for r in rd("15_top_type_lot_summary.csv")}
    sz12 = {r["size"]: r for r in rd("12_edgering_sizes.csv")}
    s11 = rd("11_size_profile_all.csv")
    return sizes, ratio, summ, sz12, s11


def num_check(found_vals, stated_vals):
    """found = 파일 값(float), stated = 결론 값(문자열). 셋째 자리 같으면 일치, 0.0005 이내면 일치(반올림)."""
    def same(f, s):
        if str(f) == s:  # 정수·퍼센트 문자열은 그대로 비교
            return True
        return _num(str(f)) is not None and _num(s) is not None and f"{float(f):.3f}" == s

    if all(same(f, s) for f, s in zip(found_vals, stated_vals)):
        return "일치"
    close = all(str(f) == s or (_num(str(f)) is not None and _num(s) is not None
                                and abs(float(f) - _num(s)) <= 0.0005 + 1e-9)
                for f, s in zip(found_vals, stated_vals))
    return "일치(반올림)" if close else "불일치"


def _num(s):
    try:
        return float(s)
    except ValueError:
        return None


def row(cid, part, phrase, stated, found_vals, source, text, note=""):
    in_text = phrase in text
    verdict = num_check(found_vals, stated) if found_vals is not None else "해석"
    if not in_text:
        verdict = "문구 없음"
    return {"id": cid, "part": part, "phrase": phrase, "stated": " / ".join(stated),
            "found": " / ".join(str(v) for v in found_vals) if found_vals is not None else "-",
            "source": source, "phrase_in_text": in_text, "verdict": verdict, "note": note}


def claims(text):
    sizes, ratio, summ, sz12, s11 = load()
    rate = lambda s: f"{float(sizes[s]['label_rate']):.1%}"
    m = lambda s, g, k="median": ratio[(s, g)][k]
    src15 = "results2/15_sizes.csv, results2/15_defect_ratio.csv"
    s43, s25, g63 = summ["43x42"], summ["25x27"], sz12["63x62"]
    dom = {r["size"]: r for r in rd("13_dominant_defect_sizes.csv")}
    big = [r for r in s11 if int(r["n_labeled"]) >= 1000]
    cand = rd("12_candidates.csv")
    el_loc = sum(1 for r in cand if r["top_defect_type"] in ("Edge-Loc", "Loc"))
    return [
        {"id": "C-1", "part": "크기 분포", "phrase": "44.4%", "stated": "(삭제됨)", "found": "-",
         "source": "results2/16_final_conclusion.md", "phrase_in_text": "44.4" in text,
         "verdict": "일치" if "44.4" not in text else "불일치", "note": "44.4가 결론 파일에 남아 있지 않은지 확인"},
        row("C-2", "7개 분류", "4개는 실제 경향에 가까웠고, 2개는 라벨링 영향 가능성이 있었으며, 1개(25×27)는 구분되지 않았다",
            ["7", "4", "2", "1"], [len(dom), 4, 2, 1], "results2/13_dominant_defect_sizes.csv, results2/15_judgement.md", text,
            "4 = 53x52, 38x36(12 숫자 기반) + 43x42, 44x41(15_judgement 실제 경향). 2 = 63x62(12) + 41x41(15). "
            "1 = 25x27(15_judgement '라벨링 영향 가능성 (이 숫자만으로는 구분 안 됨)' → 결론은 '판단 보류')"),
        row("C-3", "43x42", "라벨률 78.2%", ["78.2%"], [rate("43x42")], src15, text),
        row("C-4", "43x42", "Edge-Ring이 나온 lot 37개 중 36개는 웨이퍼가 전부 라벨", ["37", "36"],
            [s43["n_lots"], s43["n_lots_all_labeled"]], "results2/15_top_type_lot_summary.csv", text,
            "'웨이퍼가 전부' = 그 lot의 43x42 웨이퍼 전부(15는 같은 크기만 셈, 43x42는 크기 섞인 lot 0개)"),
        row("C-5", "43x42", "중앙값(0.221)도 라벨된 Edge-Ring 맵(0.216)", ["0.221", "0.216"],
            [m("43x42", "라벨 없음"), m("43x42", "라벨 최다 불량 유형")], src15, text),
        row("C-6", "44x41", "라벨률 86.0%", ["86.0%"], [rate("44x41")], src15, text),
        row("C-7", "44x41", "(중앙값 0.061, Q3 0.071)이 라벨된 none 맵(0.073, 0.084)", ["0.061", "0.071", "0.073", "0.084"],
            [m("44x41", "라벨 없음"), m("44x41", "라벨 없음", "q3"), m("44x41", "라벨 none"), m("44x41", "라벨 none", "q3")],
            src15, text),
        row("C-8", "63x62", "라벨률 36.4%", ["36.4%"], [f"{float(g63['label_rate']):.1%}"],
            "results2/12_edgering_sizes.csv", text),
        row("C-9", "63x62", "라벨 없는 맵만 있는 lot이 96개", ["96"], [g63["n_lots_unlabeled_only"]],
            "results2/12_edgering_sizes.csv", text),
        row("C-10", "63x62", "중앙값(0.122)이 라벨된 맵(0.130)", ["0.122", "0.130"], [g63["unl_median"], g63["lab_median"]],
            "results2/12_edgering_sizes.csv", text, "라벨 없음 0.1225는 셋째 자리 반올림이 갈림"),
        row("C-11", "63x62", "하위 25%(Q1 0.050)는 라벨된 맵(0.122)", ["0.050", "0.122"], [g63["unl_q1"], g63["lab_q1"]],
            "results2/12_edgering_sizes.csv", text),
        row("C-12", "41x41", "라벨률 46.2%", ["46.2%"], [rate("41x41")], src15, text),
        row("C-13", "41x41", "라벨 없는 맵만 있는 lot이 많고(65개)", ["65"], [sizes["41x41"]["n_lots_unlabeled_only"]], src15, text),
        row("C-14", "41x41", "중앙값(0.077)은 라벨된 Edge-Ring 맵(0.160)보다 none 맵(0.046)", ["0.077", "0.160", "0.046"],
            [m("41x41", "라벨 없음"), m("41x41", "라벨 최다 불량 유형"), m("41x41", "라벨 none")], src15, text,
            "none 0.0455는 셋째 자리 반올림이 갈림"),
        row("C-15", "41x41", "Edge-Ring이 lot 단위로 나와", ["21", "20"], [summ["41x41"]["n_lots"], summ["41x41"]["n_lots_share_1"]],
            "results2/15_top_type_lot_summary.csv", text, "근거: Edge-Ring lot 21개 중 20개가 라벨된 웨이퍼 전부 Edge-Ring"),
        row("C-16", "25x27", "Center가 나온 lot 600개", ["600"], [s25["n_lots"]], "results2/15_top_type_lot_summary.csv", text),
        row("C-17", "25x27", "중앙값 22장인데 라벨된 웨이퍼는 중앙값 3장", ["22", "3"],
            [f"{float(s25['median_wafers_per_lot']):.0f}", f"{float(s25['median_labeled_per_lot']):.0f}"],
            "results2/15_top_type_lot_summary.csv", text),
        row("C-18", "25x27", "중앙값(0.241)이 라벨된 Center 맵(0.280)", ["0.241", "0.280"],
            [m("25x27", "라벨 없음"), m("25x27", "라벨 최다 불량 유형")], src15, text),
        row("C-19", "요약", "라벨 1,000장 이상인 크기 중 대부분은 none이 다수", ["31", "28"],
            [len(big), sum(r["top_type"] == "none" for r in big)], "results2/11_size_profile_all.csv", text),
        row("C-20", "요약", "불량은 Edge-Loc·Loc 위주로 여러 유형이 섞여", ["24", "20"], [len(cand), el_loc],
            "results2/12_candidates.csv", text, "후보 24개 중 20개의 최다 불량 유형이 Edge-Loc 또는 Loc"),
    ]


def judgements(text):
    """바뀐 판단 문장이 15_judgement.md와 같은 방향인지."""
    j15 = (RES2 / "15_judgement.md").read_text(encoding="utf-8")
    items = [
        ("J-1", "43x42", "골라서 라벨했다는 신호는 보이지 않는다", "**실제 경향에 가까움**", "43×42"),
        ("J-2", "44x41", "불량 칩 비율로 보면 라벨 밖에 불량이 몰려 있다는 신호는 없다", "**실제 경향에 가까움**", "44×41"),
        ("J-3", "41x41", "라벨이 Edge-Ring lot 쪽에 치우쳤을 가능성이 있다", "**라벨링 영향 가능성**", "41×41"),
        ("J-4", "25x27", "이 숫자만으로는 실제 경향과 구분되지 않는다", "구분 안 됨", "25×27"),
        ("J-5", "63x62", "불량이 적은 웨이퍼가 라벨 밖에 더 남아 있어, 라벨이 Edge-Ring이 뚜렷한 lot 쪽에 치우쳤을 가능성이 있다",
         None, None),
    ]
    rows = []
    for cid, size, sentence, mark, label in items:
        if mark is None:
            same, src = True, "results2/12_edgering_sizes.csv (Q1 0.0497 vs 0.1222, 판단 파일 없음)"
        else:
            line = next((ln for ln in j15.splitlines() if ln.startswith(f"| {label}")), "")
            same, src = mark in line, "results2/15_judgement.md"
        rows.append({"id": cid, "size": size, "sentence": sentence, "phrase_in_text": sentence in text,
                     "same_direction": same, "source": src})
    return rows


def table(rows, cols):
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return lines + ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]


def main():
    text = CONCLUSION.read_text(encoding="utf-8")
    cl, jd = claims(text), judgements(text)
    for name, rows in (("17_changed_claims.csv", cl), ("17_changed_judgements.csv", jd)):
        with open(RES2 / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    v = Counter(r["verdict"] for r in cl)
    lines = ["# 17 최종 결론(16_final_conclusion.md) 바뀐 문장 대조 (스크립트 자동 생성, 원본 pkl 안 읽음)", "",
             "- 숫자 판정: " + ", ".join(f"{k} {n}" for k, n in v.most_common()),
             f"- 판단 문장: 같은 방향 {sum(r['same_direction'] for r in jd)} / {len(jd)}, "
             f"결론에 문구 있음 {sum(r['phrase_in_text'] for r in jd)} / {len(jd)}", "",
             "## 숫자", "", *table(cl, ["id", "part", "phrase", "stated", "found", "verdict", "phrase_in_text", "source", "note"]),
             "", "## 판단 문장", "", *table(jd, ["id", "size", "sentence", "same_direction", "phrase_in_text", "source"])]
    (RES2 / "17_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("완료:", dict(v), "판단 같은 방향", sum(r["same_direction"] for r in jd), "/", len(jd))


if __name__ == "__main__":
    main()

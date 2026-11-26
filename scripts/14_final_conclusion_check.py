"""14_final_conclusion_check: 크기 분석 '최종 결론'(2026-11-27 사용자 제공)의 숫자를 결과 파일과 대조한다.

비유: 13에서 초안을 원장과 맞춰 봤고, 고친 최종본을 같은 방식으로 한 번 더 맞춰 본다.
원본 pkl은 읽지 않는다. 00~13 결과 파일만 읽는다. 모델 학습은 하지 않는다.

판정: 일치 / 불일치 / 표현 보완 / 갱신 필요 / 정성 판단 / 해석
- '30장 이상인 유형' 문장은 13_type_lot_concentration.csv(라벨 1,000장 이상 크기의 30장 이상 불량 유형)에서
  후보 24개 크기(12_candidates.csv)만 골라 유형별 크기 수를 센다. 31개 크기 전체 기준도 메모에 적는다.
- dieSize 문장은 13 검토의 지적(값 집합 비교만으로는 약함)에 따라, 쌍마다 가장 흔한 dieSize(최빈값)가
  다른지와 두 크기의 dieSize 값이 하나라도 겹치는지를 함께 센다.

출력 (results2/14_*, 기존 결과는 건드리지 않음)
- 14_final_claims.csv
- 14_report.md

실행: .venv/bin/python scripts/14_final_conclusion_check.py   (몇 초)
"""

import csv
import importlib.util
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES1, RES2 = ROOT / "results", ROOT / "results2"
NONE = "none"
THREE = ["38x36", "53x52", "63x62"]
SEVEN_ER = ["38x36", "53x52", "63x62", "43x42", "41x41"]


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


c13 = _load("c13", "13_conclusion_check.py")  # rd, claim, ok, pct1, wafer_index_test 재사용 (pkl 안 읽음)
rd, claim, ok, pct1 = c13.rd, c13.claim, c13.ok, c13.pct1


def files():
    return {
        "s11": rd(RES2 / "11_size_profile_all.csv"),
        "pairs": rd(RES2 / "11_pair_diesize_check.csv"),
        "cand": rd(RES2 / "12_candidates.csv"),
        "d12": {r["size"]: r for r in rd(RES2 / "12_defect_dominance_1000plus.csv")},
        "sz12": {r["size"]: r for r in rd(RES2 / "12_edgering_sizes.csv")},
        "sh12": {r["size"]: r for r in rd(RES2 / "12_edgering_lot_share_summary.csv")},
        "dom13": {r["size"]: r for r in rd(RES2 / "13_dominant_defect_sizes.csv")},
        "conc13": rd(RES2 / "13_type_lot_concentration.csv"),
        "same13": rd(RES2 / "13_edgering_63x62_same_size.csv"),
        "s10": rd(RES1 / "10_label_size_counts.csv"),
    }


def part1_sizes(f):
    s11 = f["s11"]
    lab = sorted((int(r["n_labeled"]) for r in s11), reverse=True)
    big = [r for r in s11 if int(r["n_labeled"]) >= 1000]
    top = Counter(r["top_type"] for r in big)
    src = "results2/11_size_profile_all.csv"
    el_loc = sum(1 for r in f["cand"] if r["top_defect_type"] in ("Edge-Loc", "Loc"))
    return [
        claim("1-1", "1 크기 분포", "원본 맵 수", "811,457", f"{sum(int(r['n_total']) for r in s11):,}", src,
              ok(sum(int(r["n_total"]) for r in s11), 811457)),
        claim("1-2", "1 크기 분포", "원본 크기 종류", "632", str(len(s11)), src, ok(len(s11), 632)),
        claim("1-3", "1 크기 분포", "라벨 있는 맵 수", "172,950", f"{sum(lab):,}", src, ok(sum(lab), 172950)),
        claim("1-4", "1 크기 분포", "라벨 있는 맵의 크기 종류", "346", str(sum(x > 0 for x in lab)), src,
              ok(sum(x > 0 for x in lab), 346)),
        claim("1-5", "1 크기 분포", "상위 10개 크기 비율", "60.3%", pct1(sum(lab[:10]) / sum(lab)), src,
              ok(pct1(sum(lab[:10]) / sum(lab)), "60.3%")),
        claim("1-6", "1 불량 분포", "라벨 1,000장 이상 크기 수", "31", str(len(big)), src, ok(len(big), 31)),
        claim("1-7", "1 불량 분포", "none 최다 / Edge-Ring 최다 크기 수", "28 / 3",
              f"{top[NONE]} / {top['Edge-Ring']} (그 밖 {len(big) - top[NONE] - top['Edge-Ring']})", src,
              ok((top[NONE], top["Edge-Ring"], len(big)), (28, 3, 31))),
        claim("1-8", "1 불량 분포", "none 제외 60% 이하 크기 수 / 그중 Edge-Loc·Loc 최다", "24 / 20",
              f"{len(f['cand'])} / {el_loc}", "results2/12_candidates.csv", ok((len(f["cand"]), el_loc), (24, 20))),
    ]


def part1_seven(f):
    dom = f["dom13"]
    by = Counter(r["top_defect_type"] for r in dom.values())
    er = sorted(s for s, r in dom.items() if r["top_defect_type"] == "Edge-Ring")
    lots = [int(r["n_lots_top_type"]) for r in dom.values()]
    t3 = [float(r["top3_lots_share"]) for r in dom.values()]
    src = "results2/13_dominant_defect_sizes.csv"
    return [
        claim("1-9", "1 60% 초과 7개", "유형별 크기 수 (Edge-Ring/Center/Edge-Loc)", "5 / 1 / 1",
              f"{by['Edge-Ring']} / {by['Center']} / {by['Edge-Loc']} (전체 {len(dom)})", src,
              ok((by["Edge-Ring"], by["Center"], by["Edge-Loc"], len(dom)), (5, 1, 1, 7))),
        claim("1-10", "1 60% 초과 7개", "Edge-Ring 5개 크기 목록", ", ".join(sorted(SEVEN_ER)), ", ".join(er), src,
              ok(er, sorted(SEVEN_ER))),
        claim("1-11", "1 60% 초과 7개", "Center 크기 / Edge-Loc 크기", "25x27 / 44x41",
              f"{dom['25x27']['top_defect_type']} / {dom['44x41']['top_defect_type']}", src,
              ok((dom["25x27"]["top_defect_type"], dom["44x41"]["top_defect_type"]), ("Center", "Edge-Loc"))),
        claim("1-12", "1 60% 초과 7개", "최다 유형이 퍼진 lot 수 범위", "21~600", f"{min(lots)}~{max(lots)}", src,
              ok((min(lots), max(lots)), (21, 600))),
        claim("1-13", "1 60% 초과 7개", "상위 3개 lot 비율 범위", "2.0~21.4%", f"{pct1(min(t3))}~{pct1(max(t3))}",
              src, ok((pct1(min(t3)), pct1(max(t3))), ("2.0%", "21.4%"))),
    ]


def part1_edgering(f):
    s11 = {r["size"]: r for r in f["s11"]}
    sz, sh = f["sz12"], f["sh12"]
    er_min = min(int(s11[s]["Edge-Ring"]) / int(s11[s]["n_labeled"]) for s in THREE)
    lots = "/".join(sh[s]["n_lots_with_edge_ring"] for s in THREE)
    full = "/".join(sh[s]["n_lots_share_1"] for s in THREE)
    rate = {s: pct1(float(sz[s]["label_rate"])) for s in THREE}
    g, q = sz["38x36"], sz["63x62"]
    src = "results2/12_edgering_sizes.csv"
    q1 = f"{float(q['unl_q1']):.3f} / {float(q['lab_q1']):.3f}"
    return [
        claim("1-14", "1 Edge-Ring 세 크기", "라벨된 맵 중 Edge-Ring 비율", "99.7% 이상", f"최소 {er_min:.2%}",
              "results2/11_size_profile_all.csv", "일치" if er_min >= 0.997 else "불일치"),
        claim("1-15", "1 Edge-Ring 세 크기", "Edge-Ring lot 수", "89/61/64", lots,
              "results2/12_edgering_lot_share_summary.csv", ok(lots, "89/61/64")),
        claim("1-16", "1 Edge-Ring 세 크기", "라벨 전부 Edge-Ring인 lot 수", "86/61/63", full,
              "results2/12_edgering_lot_share_summary.csv", ok(full, "86/61/63")),
        claim("1-17", "1 라벨링 영향", "53x52 / 38x36 / 63x62 라벨률", "99.7% / 81.2% / 36.4%",
              " / ".join(rate[s] for s in ("53x52", "38x36", "63x62")), src,
              ok(tuple(rate[s] for s in ("53x52", "38x36", "63x62")), ("99.7%", "81.2%", "36.4%"))),
        claim("1-18", "1 라벨링 영향", "38x36 라벨 없는 맵의 불량 칩 비율이 라벨된 맵과 거의 같음", "(정성)",
              f"중앙값 {g['lab_median']} vs {g['unl_median']}, Q1 {g['lab_q1']} vs {g['unl_q1']}", src, "정성 판단",
              "사분위가 거의 같아 표현과 맞음"),
        claim("1-19", "1 라벨링 영향", "63x62 라벨 없는 쪽만 lot / 불량 칩 비율 Q1 (라벨 없음 / 있음)",
              "96 / 0.050 / 0.122", f"{q['n_lots_unlabeled_only']} / {q1}", src,
              ok((q["n_lots_unlabeled_only"], q1), ("96", "0.050 / 0.122"))),
    ]


def part1_concentration(f):
    conc = f["conc13"]
    hit = {(r["size"], r["type"]): r for r in conc if r["lot_concentrated"] == "True"}
    want = {("38x38", "Edge-Ring"): ("86", "4", "82.6%"), ("41x45", "Edge-Ring"): ("45", "14", "57.8%"),
            ("41x41", "Random"): ("125", "12", "55.2%")}
    rows = [claim("1-20", "1 소수 lot 집중", "(크기, 유형) 조합 수 / 상위 3 lot 50% 이상", "74 / 3",
                  f"{len(conc)} / {len(hit)}", "results2/13_type_lot_concentration.csv",
                  ok((len(conc), len(hit)), (74, 3)))]
    for i, (key, (n, lots, share)) in enumerate(want.items(), 21):
        r = hit.get(key)
        found = (r["n_type"], r["n_lots"], pct1(float(r["top3_lots_share"]))) if r else ("없음",)
        rows.append(claim(f"1-{i}", "1 소수 lot 집중", f"{key[0]} {key[1]} 장수 / lot 수 / 상위 3 lot",
                          " / ".join((n, lots, share)), " / ".join(found),
                          "results2/13_type_lot_concentration.csv", ok(found, (n, lots, share))))
    return rows


def dominant_die(s):
    """'515(45710);516(18080)' -> (최빈 dieSize, 값 집합)."""
    items = [(int(x.split("(")[0]), int(x.split("(")[1].rstrip(")"))) for x in s.split(";")]
    return max(items, key=lambda kv: (kv[1], -kv[0]))[0], {d for d, _ in items}


def part1_other(f):
    lo, hi, chi2, p, dof, v = c13.wafer_index_test()
    pairs = f["pairs"]
    diff_mode = shared = 0
    for r in pairs:
        ma, sa = dominant_die(r["dieSize_a"])
        mb, sb = dominant_die(r["dieSize_b"])
        diff_mode += ma != mb
        shared += bool(sa & sb)
    big10 = [r for r in f["s10"] if int(r["n_labeled"]) >= 1000]
    skew = sum(1 for r in big10 if not 0.1 < int(r["n_test"]) / int(r["n_labeled"]) < 0.9)
    txt00 = (RES1 / "00_source_check_summary.txt").read_text(encoding="utf-8")
    split_lines = [ln for ln in txt00.splitlines() if "{'Test'" in ln or "'Training'" in ln]
    all_test = len(split_lines) == 9 and all("'Training'" not in ln for ln in split_lines)
    first = max(f["s11"], key=lambda r: int(r["n_labeled"]))["size"]
    n902 = {r["size"]: r["n"] for r in rd(RES2 / "08_size_by_type.csv")}.get("25x27", "0")
    mixed = [r for r in f["same13"] if int(r["other_size_wafers"]) > 0]
    other_lab = sum(int(r["lot_n_labeled"]) - int(r["same_n_labeled"]) for r in mixed)
    txt08 = (RES2 / "08_report.md").read_text(encoding="utf-8")
    v_ok = f"{v:.3f}" == "0.013" and f"{p:.3f}" == "0.011"
    return [
        claim("1-24", "1 관계 거의 없음", "waferIndex별 유형 분포: Cramér's V / p", "0.013 / 0.011",
              f"{v:.3f} / {p:.3f} (카이제곱 {chi2:.1f}, 자유도 {dof})", "results2/11_waferindex_types.csv (13과 같은 검정)",
              "일치" if v_ok else "불일치"),
        claim("1-25", "1 관계 거의 없음", "가로세로 쌍 수 / dieSize 분포가 달라 대부분 다른 제품", "73 / (정성)",
              f"{len(pairs)}쌍; 최빈 dieSize가 다른 쌍 {diff_mode}/{len(pairs)}; dieSize 값이 하나라도 겹치는 쌍 "
              f"{shared}/{len(pairs)}", "results2/11_pair_diesize_check.csv",
              "일치" if len(pairs) == 73 and diff_mode >= 0.9 * len(pairs) else "표현 보완",
              "최빈값 기준으로도 대부분 다름. '대부분 다른 제품으로 보인다'는 표현과 맞음"),
        claim("1-26", "1 902장과의 관계", "라벨 1,000장 이상 크기 중 Test 10% 이하 또는 90% 이상", "23 / 31",
              f"{skew} / {len(big10)}", "results/10_label_size_counts.csv", ok((skew, len(big10)), (23, 31))),
        claim("1-27", "1 902장과의 관계", "902장은 모두 원본 Test", "(전부)",
              "9개 유형 모두 {'Test': n}" if all_test else "확인 안 됨", "results/00_source_check_summary.txt",
              "일치" if all_test else "불일치"),
        claim("1-28", "1 902장과의 관계", "라벨 수 1위 크기 / 902장 안 장수", "25x27 / 5", f"{first} / {n902}",
              "results2/11_size_profile_all.csv, results2/08_size_by_type.csv", ok((first, n902), ("25x27", "5"))),
        claim("1-29", "1 데이터 참고", "63x62 관련 크기 섞인 lot 수 / 섞인 다른 크기 웨이퍼의 라벨 수", "8 / 0",
              f"{len(mixed)} / {other_lab}", "results2/13_edgering_63x62_same_size.csv",
              ok((len(mixed), other_lab), (8, 0)), "원본 전체에서 크기가 섞인 lot 수는 세지 않았음"),
        claim("1-30", "1 데이터 참고", "902장에는 크기 섞인 lot 없음", "0",
              "0 / 520" if "크기가 섞인 lot 0개 / 520개" in txt08 else "확인 안 됨", "results2/08_report.md",
              "일치" if "크기가 섞인 lot 0개 / 520개" in txt08 else "불일치"),
    ]


def part2_3(f):
    sh = f["sh12"]
    conc38 = {(r["size"], r["type"]): r for r in f["conc13"]}[("38x38", "Edge-Ring")]
    cand = {r["size"] for r in f["cand"]}
    per_size, per_type = Counter(), Counter()
    for r in f["conc13"]:
        if r["size"] in cand:
            per_size[r["size"]] += 1
            per_type[r["type"]] += 1
    n_le3 = sum(1 for s in cand if per_size[s] <= 3)
    n_4_6 = sum(1 for s in cand if 4 <= per_size[s] <= 6)
    all31 = Counter(r["type"] for r in f["conc13"])
    want = {"Center": 7, "Scratch": 7, "Edge-Ring": 7, "Donut": 2, "Random": 2, "Near-full": 0}
    got = {t: per_type.get(t, 0) for t in want}
    main = [t for t, _ in per_type.most_common(2)]
    r39 = f["d12"]["39x37"]
    s04 = (RES1 / "04_lot_split_summary.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    acc_ok = "| lot | B | 77.5% ± 2.0 |" in s04 and "77.5% ± 2.0** (lot 단위 분할, 5묶음 × 무작위 설정 10종 = 50회 평균)" in readme
    src13 = "results2/13_type_lot_concentration.csv, results2/12_candidates.csv"
    return [
        claim("2-1", "2 해석", "38x36 Edge-Ring lot 수 / 38x38 Edge-Ring lot 수", "수십 개 / 4",
              f"{sh['38x36']['n_lots_with_edge_ring']} / {conc38['n_lots']}",
              "results2/12_edgering_lot_share_summary.csv, results2/13_type_lot_concentration.csv",
              ok(conc38["n_lots"], "4")),
        claim("3-1", "3 진행 안 함", "후보 24개 중 30장 이상 유형이 3개 이하 / 4~6개인 크기 수", "16 / 8",
              f"{n_le3} / {n_4_6}", src13, ok((n_le3, n_4_6), (16, 8))),
        claim("3-2", "3 진행 안 함", "30장 이상 유형: 주로 Edge-Loc·Loc", "Edge-Loc·Loc",
              ", ".join(f"{t} {n}" for t, n in per_type.most_common()), src13,
              ok(sorted(main), ["Edge-Loc", "Loc"])),
        claim("3-3", "3 진행 안 함", "Center·Scratch·Edge-Ring 각 7 / Donut·Random 각 2 / Near-full 0 (크기 수)",
              "7/7/7 / 2/2 / 0", " / ".join(f"{t} {n}" for t, n in got.items()), src13, ok(got, want),
              "후보 24개 기준. 31개 전체 기준이면 " + ", ".join(f"{t} {n}" for t, n in all31.most_common())),
        claim("3-4", "3 진행 안 함", "39x37 Donut / Edge-Ring / Near-full", "22 / 15 / 15",
              f"{r39['Donut']} / {r39['Edge-Ring']} / {r39['Near-full']}", "results2/12_defect_dominance_1000plus.csv",
              ok((r39["Donut"], r39["Edge-Ring"], r39["Near-full"]), ("22", "15", "15"))),
        claim("3-5", "3 진행 안 함", "902장 9개 유형 lot 단위 50회 평균", "77.5%",
              "77.5% ± 2.0 (lot, B)" if acc_ok else "확인 안 됨", "results/04_lot_split_summary.md, README.md",
              "일치" if acc_ok else "불일치"),
    ]


def part4_summary(f):
    s11 = {r["size"]: r for r in f["s11"]}
    four = ["43x42", "41x41", "25x27", "44x41"]
    rates = ", ".join(f"{s} {pct1(float(s11[s]['label_rate']))}" for s in four)
    dom = f["dom13"]
    near_all = [s for s, r in dom.items() if float(r["top_defect_share"]) >= 0.99]
    lots_near_all = [int(dom[s]["n_lots_top_type"]) for s in near_all]
    er38 = int(s11["38x36"]["Edge-Ring"]) / int(s11["38x36"]["n_labeled"])
    c38 = {(r["size"], r["type"]): r for r in f["conc13"]}[("38x38", "Edge-Ring")]
    big = [r for r in f["s11"] if int(r["n_labeled"]) >= 1000]
    return [
        claim("4-1", "4 한계", "라벨률은 Edge-Ring 세 크기만 확인", "(세 크기만)",
              f"라벨률 숫자는 11에 모든 크기가 있음 ({rates}). 라벨 있음/없음 비교(불량 칩 비율·lot 겹침)는 세 크기만",
              "results2/11_size_profile_all.csv", "표현 보완",
              "'라벨 있는 맵과 없는 맵의 비교는 세 크기만 했다'가 정확. 15에서 네 크기를 확인하면 갱신 필요"),
        claim("4-2", "4 한계", "시점·공정·설비·layer 정보 없음", "(없음)",
              "원본 열: dieSize, failureType, lotName, trainTestLabel, waferIndex, waferMap",
              "DATA_SOURCE.md (표 항목 줄)", "일치"),
        claim("요약-1", "요약", "대부분의 크기는 none이 다수", "(대부분)",
              f"라벨 1,000장 이상 {len(big)}개 중 {sum(r['top_type'] == NONE for r in big)}개",
              "results2/11_size_profile_all.csv", "일치", "라벨 1,000장 이상 크기 기준임을 적으면 더 정확"),
        claim("요약-2", "요약", "한 유형이 수십~수백 개 lot에 걸쳐 거의 전부를 차지", "수십~수백",
              f"99% 이상인 크기 {len(near_all)}개({', '.join(sorted(near_all))})의 lot 수 "
              f"{min(lots_near_all)}~{max(lots_near_all)}", "results2/13_dominant_defect_sizes.csv", "표현 보완",
              "'거의 전부'인 크기는 수십 개 lot. 수백 개 lot(25x27 Center 600)은 77.6%라 '거의 전부'가 아님"),
        claim("요약-3", "요약", "38x36 Edge-Ring 비율", "99.8%", pct1(er38), "results2/11_size_profile_all.csv",
              ok(pct1(er38), "99.8%")),
        claim("요약-4", "요약", "38x38 Edge-Ring 86장 중 상위 3 lot 비율", "86 / 82.6%",
              f"{c38['n_type']} / {pct1(float(c38['top3_lots_share']))}", "results2/13_type_lot_concentration.csv",
              ok((c38["n_type"], pct1(float(c38["top3_lots_share"]))), ("86", "82.6%"))),
        claim("해석", "2 해석 / 요약", "만성 불량 vs 특이맵 후보, 제품별 기준선·lot 맥락 필요", "-", "-", "-", "해석",
              "숫자 대조 대상 아님"),
    ]


SPEC = c13.CLAIM_SPEC


def main():
    f = files()
    claims = (part1_sizes(f) + part1_seven(f) + part1_edgering(f) + part1_concentration(f)
              + part1_other(f) + part2_3(f) + part4_summary(f))
    with open(RES2 / "14_final_claims.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(claims[0].keys()))
        w.writeheader()
        w.writerows(claims)
    verdicts = Counter(c["verdict"] for c in claims)
    lines = ["# 14 최종 결론 숫자 대조 (스크립트 자동 생성, 원본 pkl 안 읽음, 모델 학습 없음)", "",
             "- 판정: " + ", ".join(f"{k} {v}" for k, v in verdicts.most_common()), "",
             "## 일치가 아닌 항목", "", *c13.table([c for c in claims if c["verdict"] != "일치"], SPEC), "",
             "## 전체", "", *c13.table(claims, SPEC)]
    (RES2 / "14_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("완료:", dict(verdicts))


if __name__ == "__main__":
    main()

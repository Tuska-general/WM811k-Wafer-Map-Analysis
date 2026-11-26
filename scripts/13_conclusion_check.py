"""13_conclusion_check: 크기 분석(11·12) 결론을 점검한다. 모델 학습은 하지 않는다.

비유: 보고서를 내기 전에 (1) 문단 속 숫자를 원장과 하나씩 맞춰 보고, (2) "여러 유형이 섞였다"는
크기가 사실은 몇몇 lot(출고 묶음)에서 한꺼번에 나온 것은 아닌지 lot 단위로 다시 본다.

하는 일
1. 결론 문단(사용자 제공, '결론 (원본 크기별 분석)')의 숫자를 results 파일과 하나씩 대조.
   waferIndex 문장은 보조로 카이제곱 검정과 Cramér's V를 계산 (11_waferindex_types.csv)
2. 라벨(none 포함) 1,000장 이상 크기 중, none을 뺀 불량에서 한 유형이 60%를 넘은 크기
   (12_defect_dominance_1000plus.csv 기준 7개)의 최다 유형, 비율, 장수, 그 유형이 나온 lot 수.
3. 라벨 1,000장 이상 크기마다, 그 크기에서 30장 이상인 불량 유형별로
   그 유형이 나온 lot 수와 상위 3개 lot이 차지하는 비율(상위 3개 lot 장수 합 / 그 유형 장수).
   50% 이상이면 '특정 lot 몰림'. (3위 동점이 있어도 장수 합은 같으므로 비율은 그대로)
4. 63x62에서 Edge-Ring이 나온 lot마다, 63x62 웨이퍼만으로 다시 센 수
   (전체 웨이퍼, 라벨 있음, Edge-Ring, 비율)를 12의 lot 전체 기준 수와 나란히 놓는다.

읽기 방식: 00_source_check.py의 허용 목록 Unpickler (맵 칸 값은 읽지 않음).
라벨 없음 기준: failureType이 비었거나 '0' (00과 같음). 크기 표기: '세로x가로'.

출력 (results2/13_*, 기존 결과는 건드리지 않음)
- 13_conclusion_claims.csv : 1번
- 13_dominant_defect_sizes.csv : 2번
- 13_type_lot_concentration.csv : 3번
- 13_edgering_63x62_same_size.csv : 4번
- 13_report.md

실행: .venv/bin/python scripts/13_conclusion_check.py   (원본 pkl 읽기에 몇 분)
"""

import csv
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results2"
DOM12 = OUT_DIR / "12_defect_dominance_1000plus.csv"
LOTS12 = OUT_DIR / "12_edgering_lots.csv"
UNLABELED = ("", "0")
NONE = "none"
EDGE_RING = "Edge-Ring"
MIN_LABELED = 1000
DOMINANT_CUT = 0.60
MIN_TYPE_COUNT = 30
TOP_K = 3
LOT_CONC_CUT = 0.50
SIZE_63 = (63, 62)
MUST_INCLUDE = [("41x42", "Donut"), ("26x30", "Edge-Loc"), ("26x30", "Edge-Ring")]


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


src00 = _load("src00", "00_source_check.py")
TYPES = sorted(set(src00.FOLDER_TO_TYPE.values()))
DEFECT_TYPES = [t for t in TYPES if t != NONE]


def size_name(hw):
    return f"{hw[0]}x{hw[1]}"


def read_records():
    """행마다 (크기, 유형 또는 '', lot)."""
    df, _ = src00.load_pkl_light(src00.PKL_PATH)
    _, cols = src00.to_columns(df)
    recs = []
    for m, ft, lot in zip(cols["waferMap"], cols["failureType"], cols["lotName"]):
        if not isinstance(m, src00.WaferShape):
            raise SystemExit(f"맵 자리에 예상 밖 값: {type(m).__name__}")
        t = src00.unwrap_label(ft)
        t = "" if t in UNLABELED else t
        if t and t not in TYPES:
            raise SystemExit(f"예상 밖 유형 이름: {t!r}")
        recs.append((size_name(m.shape), t, str(lot)))
    return recs


def type_lot_counts(recs):
    """크기 -> 라벨 수, (크기, 유형) -> lot별 장수."""
    labeled = Counter()
    lots = defaultdict(Counter)
    for size, t, lot in recs:
        if t:
            labeled[size] += 1
            lots[(size, t)][lot] += 1
    return labeled, lots


def top_share(lot_counter, k):
    n = sum(lot_counter.values())
    top = sorted(lot_counter.values(), reverse=True)[:k]
    return sum(top), sum(top) / n


# ---------------------------------------------------------------------------
# 2. 불량 한 유형이 60%를 넘은 크기
# ---------------------------------------------------------------------------
def dominant_rows(labeled, lots):
    rows = []
    for size in sorted(s for s, n in labeled.items() if n >= MIN_LABELED):
        c = {t: sum(lots[(size, t)].values()) for t in DEFECT_TYPES}
        n_def = sum(c.values())
        if n_def == 0:
            continue
        top_t = max(c, key=lambda t: (c[t], t))
        share = c[top_t] / n_def
        if share <= DOMINANT_CUT:
            continue
        top3_n, top3_r = top_share(lots[(size, top_t)], TOP_K)
        rows.append({"size": size, "n_labeled": labeled[size], "n_defect": n_def, "top_defect_type": top_t,
                     "n_top_type": c[top_t], "top_defect_share": round(share, 4),
                     "n_lots_top_type": len(lots[(size, top_t)]), "top3_lots_n": top3_n,
                     "top3_lots_share": round(top3_r, 4)})
    return sorted(rows, key=lambda r: r["top_defect_share"])


def check_dominant_against_12(rows):
    with open(DOM12, encoding="utf-8") as f:
        d12 = {r["size"]: r for r in csv.DictReader(f)}
    expect = {s for s, r in d12.items() if r["top_defect_share"] and float(r["top_defect_share"]) > DOMINANT_CUT}
    if expect != {r["size"] for r in rows}:
        raise SystemExit(f"60% 초과 크기가 12와 다름: {sorted(expect)} / {sorted(r['size'] for r in rows)}")
    for r in rows:
        q = d12[r["size"]]
        if (int(q["n_defect"]), q["top_defect_type"], int(q[r["top_defect_type"]])) != \
                (r["n_defect"], r["top_defect_type"], r["n_top_type"]):
            raise SystemExit(f"{r['size']}: 12와 장수·유형이 다름")


# ---------------------------------------------------------------------------
# 3. 유형별 lot 몰림
# ---------------------------------------------------------------------------
def concentration_rows(labeled, lots):
    rows = []
    for size in sorted(s for s, n in labeled.items() if n >= MIN_LABELED):
        for t in DEFECT_TYPES:
            lc = lots[(size, t)]
            n = sum(lc.values())
            if n < MIN_TYPE_COUNT:
                continue
            top3_n, top3_r = top_share(lc, TOP_K)
            ranked = sorted(lc.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP_K]
            rows.append({"size": size, "type": t, "n_type": n, "n_lots": len(lc), "top3_lots_n": top3_n,
                         "top3_lots_share": round(top3_r, 4), "lot_concentrated": top3_r >= LOT_CONC_CUT,
                         "top3_lots": ";".join(f"{lot}({c})" for lot, c in ranked)})
    missing = [m for m in MUST_INCLUDE if not any((r["size"], r["type"]) == m for r in rows)]
    if missing:
        raise SystemExit(f"꼭 포함할 항목이 30장 미만이라 빠짐: {missing}")
    return sorted(rows, key=lambda r: (-r["top3_lots_share"], r["size"], r["type"]))


# ---------------------------------------------------------------------------
# 4. 63x62 Edge-Ring lot: 같은 크기만 vs lot 전체
# ---------------------------------------------------------------------------
def same_size_rows(recs):
    target = size_name(SIZE_63)
    per_lot = defaultdict(lambda: {"n": 0, "lab": 0, "er": 0})
    for size, t, lot in recs:
        if size != target:
            continue
        d = per_lot[lot]
        d["n"] += 1
        d["lab"] += bool(t)
        d["er"] += t == EDGE_RING
    with open(LOTS12, encoding="utf-8") as f:
        old = {r["lotName"]: r for r in csv.DictReader(f) if r["size"] == target}
    er_lots = {lot for lot, d in per_lot.items() if d["er"] > 0}
    if er_lots != set(old):
        raise SystemExit("63x62 Edge-Ring lot 목록이 12와 다름")
    rows = []
    for lot in sorted(er_lots, key=lambda x: (-per_lot[x]["er"], x)):
        d, o = per_lot[lot], old[lot]
        if d["n"] != int(o["n_wafers_this_size"]):
            raise SystemExit(f"{lot}: 63x62 웨이퍼 수가 12와 다름")
        rows.append({"lotName": lot,
                     "lot_n_wafers": int(o["n_wafers_lot"]), "lot_n_labeled": int(o["n_labeled"]),
                     "lot_n_edge_ring": int(o["n_edge_ring"]),
                     "lot_share": float(o["edge_ring_share_of_labeled"]),
                     "same_n_wafers": d["n"], "same_n_labeled": d["lab"], "same_n_edge_ring": d["er"],
                     "same_share": round(d["er"] / d["lab"], 4),
                     "other_size_wafers": int(o["n_wafers_other_size"]), "other_labels_lot": o["other_labels"]})
    return rows


def share_summary(vals):
    vals = sorted(vals)
    q1, med, q3 = np.percentile(vals, [25, 50, 75])
    return {"n_lots": len(vals), "min": vals[0], "q1": q1, "median": med, "q3": q3, "max": vals[-1],
            "n_share_1": sum(1 for v in vals if v == 1.0)}


# ---------------------------------------------------------------------------
# 1. 결론 문단 숫자 대조 (2026-11-27 사용자가 붙여 준 '결론 (원본 크기별 분석)')
#    판정: 일치 / 불일치 / 표현 보완 / 갱신 필요 / 근거: 커밋 안 된 파일 / 정성 판단 / 해석
# ---------------------------------------------------------------------------
RES1, RES2 = ROOT / "results", ROOT / "results2"


def rd(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def claim(cid, part, text, stated, found, source, verdict, note=""):
    return {"id": cid, "part": part, "claim": text, "stated": stated, "found": found,
            "source": source, "verdict": verdict, "note": note}


def ok(a, b):
    return "일치" if a == b else "불일치"


def pct1(x):
    return f"{x:.1%}"


def claims_sizes():
    s11 = rd(RES2 / "11_size_profile_all.csv")
    lab = sorted((int(r["n_labeled"]) for r in s11), reverse=True)
    big = [r for r in s11 if int(r["n_labeled"]) >= MIN_LABELED]
    none_top = [float(r["top_share"]) for r in big if r["top_type"] == NONE]
    src = "results2/11_size_profile_all.csv"
    n_tot, n_lab = sum(int(r["n_total"]) for r in s11), sum(lab)
    top10 = pct1(sum(lab[:10]) / n_lab)
    rng = f"{pct1(min(none_top))}~{pct1(max(none_top))}"
    others = sorted({r["top_type"] for r in big if r["top_type"] != NONE})
    return [
        claim("1-1", "1 크기 분포", "원본 맵 수", "811,457", f"{n_tot:,}", src, ok(n_tot, 811457)),
        claim("1-2", "1 크기 분포", "원본 크기 종류", "632", str(len(s11)), src, ok(len(s11), 632)),
        claim("1-3", "1 크기 분포", "라벨 있는 맵 수", "172,950", f"{n_lab:,}", src, ok(n_lab, 172950)),
        claim("1-4", "1 크기 분포", "라벨 있는 맵의 크기 종류", "346", str(sum(1 for x in lab if x > 0)), src,
              ok(sum(1 for x in lab if x > 0), 346)),
        claim("1-5", "1 크기 분포", "상위 10개 크기가 라벨 있는 맵에서 차지하는 비율", "60.3%", top10,
              src + " (results/10_label_size_report.md에도 같은 값, 커밋 안 됨)", ok(top10, "60.3%")),
        claim("1-6", "1 불량 분포", "라벨 1,000장 이상 크기 수", "31", str(len(big)), src, ok(len(big), 31)),
        claim("1-7", "1 불량 분포", "그중 none이 최다인 크기 수", "27", str(len(none_top)), src,
              ok(len(none_top), 27),
              f"none이 아닌 크기는 {len(big) - len(none_top)}개({', '.join(others)})뿐. "
              "27은 앞선 대화에서 쌍 묶음 표의 그룹을 섞어 잘못 말한 값"),
        claim("1-8", "1 불량 분포", "none 최다 크기의 none 비율 범위", "64~98.5%", rng, src,
              "일치" if rng == "64.0%~98.5%" else "불일치"),
    ]


def claims_defect(dom):
    cand = rd(RES2 / "12_candidates.csv")
    d12 = rd(RES2 / "12_defect_dominance_1000plus.csv")
    el_loc = sum(1 for r in cand if r["top_defect_type"] in ("Edge-Loc", "Loc"))
    rest = Counter(r["top_defect_type"] for r in cand if r["top_defect_type"] not in ("Edge-Loc", "Loc"))
    over = sum(1 for r in d12 if float(r["top_defect_share"]) > DOMINANT_CUT)
    return [
        claim("1-9", "1 불량 분포", "none 제외 불량 최다 유형 60% 이하 크기 수", "24", str(len(cand)),
              "results2/12_candidates.csv", ok(len(cand), 24)),
        claim("1-10", "1 불량 분포", "그중 최다 유형이 Edge-Loc 또는 Loc인 크기 수", "20", str(el_loc),
              "results2/12_candidates.csv", ok(el_loc, 20),
              "나머지: " + ", ".join(f"{t} {n}" for t, n in sorted(rest.items()))),
        claim("1-11", "1 불량 분포", "한 유형이 60%를 넘은 크기 수", "7", f"{over} (13 재계산 {len(dom)})",
              "results2/12_defect_dominance_1000plus.csv, results2/13_dominant_defect_sizes.csv",
              ok((over, len(dom)), (7, 7))),
    ]


def claims_edgering():
    s11 = {r["size"]: r for r in rd(RES2 / "11_size_profile_all.csv")}
    sz = {r["size"]: r for r in rd(RES2 / "12_edgering_sizes.csv")}
    sh = {r["size"]: r for r in rd(RES2 / "12_edgering_lot_share_summary.csv")}
    three = ["38x36", "53x52", "63x62"]
    er_min = min(int(s11[s]["Edge-Ring"]) / int(s11[s]["n_labeled"]) for s in three)
    lots = "/".join(sh[s]["n_lots_with_edge_ring"] for s in three)
    full = "/".join(sh[s]["n_lots_share_1"] for s in three)
    rate = {s: pct1(float(sz[s]["label_rate"])) for s in three}
    g = sz["38x36"]
    q = sz["63x62"]
    src_sz = "results2/12_edgering_sizes.csv"
    return [
        claim("1-12", "1 Edge-Ring", "세 크기의 라벨 있는 맵 중 Edge-Ring 비율", "99.7% 이상", f"최소 {er_min:.2%}",
              "results2/11_size_profile_all.csv", "일치" if er_min >= 0.997 else "불일치"),
        claim("1-13", "1 Edge-Ring", "Edge-Ring이 나온 lot 수 (38x36/53x52/63x62)", "89/61/64", lots,
              "results2/12_edgering_lot_share_summary.csv", ok(lots, "89/61/64")),
        claim("1-14", "1 Edge-Ring", "라벨 있는 웨이퍼가 전부 Edge-Ring인 lot 수", "86/61/63", full,
              "results2/12_edgering_lot_share_summary.csv, results2/13_edgering_63x62_same_size.csv",
              ok(full, "86/61/63"), "63x62는 같은 크기 웨이퍼만 세도 같음(13 4번)"),
        claim("1-15", "1 라벨링 영향", "53x52 라벨률", "99.7%", rate["53x52"], src_sz, ok(rate["53x52"], "99.7%")),
        claim("1-16", "1 라벨링 영향", "38x36 라벨률", "81.2%", rate["38x36"], src_sz, ok(rate["38x36"], "81.2%")),
        claim("1-17", "1 라벨링 영향", "38x36 라벨 없는 맵의 불량 칩 비율이 라벨된 맵과 거의 같음", "(정성)",
              f"중앙값 {g['lab_median']} vs {g['unl_median']}, Q1 {g['lab_q1']} vs {g['unl_q1']}, "
              f"Q3 {g['lab_q3']} vs {g['unl_q3']}", src_sz, "정성 판단", "사분위가 거의 같아 표현과 맞음"),
        claim("1-18", "1 라벨링 영향", "63x62 라벨률", "36.4%", rate["63x62"], src_sz, ok(rate["63x62"], "36.4%")),
        claim("1-19", "1 라벨링 영향", "63x62 라벨 없는 맵만 있는 lot 수", "96", q["n_lots_unlabeled_only"], src_sz,
              ok(q["n_lots_unlabeled_only"], "96")),
        claim("1-20", "1 라벨링 영향", "63x62 불량 칩 비율 Q1 (라벨 없음 / 라벨 있음)", "0.050 / 0.122",
              f"{float(q['unl_q1']):.3f} / {float(q['lab_q1']):.3f}", src_sz,
              ok(f"{float(q['unl_q1']):.3f} / {float(q['lab_q1']):.3f}", "0.050 / 0.122")),
    ]


def wafer_index_test():
    """보조 확인: waferIndex x 유형(none 포함) 분할표의 카이제곱 검정과 Cramér's V."""
    from scipy.stats import chi2_contingency
    rows = rd(RES2 / "11_waferindex_types.csv")
    table_ = np.array([[int(r[t]) for t in TYPES] for r in rows])
    chi2, p, dof, _ = chi2_contingency(table_)
    v = (chi2 / (table_.sum() * (min(table_.shape) - 1))) ** 0.5
    n_idx = [int(r["n_labeled"]) for r in rows]
    return min(n_idx), max(n_idx), chi2, p, dof, v


def claims_other():
    lo, hi, chi2, p, dof, v = wafer_index_test()
    pairs = rd(RES2 / "11_pair_diesize_check.csv")
    same = [f"{r['size_a']}/{r['size_b']}" for r in pairs if r["same_dieSize"] == "True"]
    s10 = rd(RES1 / "10_label_size_counts.csv")
    big10 = [r for r in s10 if int(r["n_labeled"]) >= MIN_LABELED]
    skew = sum(1 for r in big10 if not 0.1 < int(r["n_test"]) / int(r["n_labeled"]) < 0.9)
    txt00 = (RES1 / "00_source_check_summary.txt").read_text(encoding="utf-8")
    # 유형별 표의 '원본 분할' 칸만 고른다 ({'Test': n} 또는 'Training'이 든 줄)
    split_lines = [ln for ln in txt00.splitlines() if "{'Test'" in ln or "'Training'" in ln]
    all_test = len(split_lines) == 9 and all("'Training'" not in ln for ln in split_lines)
    s11 = rd(RES2 / "11_size_profile_all.csv")
    first = max(s11, key=lambda r: int(r["n_labeled"]))["size"]
    n902 = {r["size"]: r["n"] for r in rd(RES2 / "08_size_by_type.csv")}.get("25x27", "0")
    return [
        claim("1-21", "1 관계 없음", "waferIndex별 장수·유형 분포에 뚜렷한 차이 없음", "(정성)",
              f"번호별 라벨 수 {lo:,}~{hi:,}; 카이제곱 {chi2:.1f} (자유도 {dof}), p={p:.2g}, Cramér's V={v:.3f}",
              "results2/11_waferindex_types.csv (검정은 13에서 추가)", "정성 판단",
              "장수가 많아 작은 차이도 p가 작게 나올 수 있음. V가 0에 가까우면 차이의 크기는 작다는 뜻"),
        claim("1-22", "1 관계 없음", "가로세로가 바뀐 크기 쌍 수", "73", str(len(pairs)),
              "results2/11_pair_diesize_check.csv", ok(len(pairs), 73)),
        claim("1-23", "1 관계 없음", "쌍의 dieSize가 다름", "(전부 다름으로 읽힘)",
              f"{len(pairs) - len(same)}/{len(pairs)} 다름, 같은 쌍 {', '.join(same)} (dieSize 값 집합 비교)",
              "results2/11_pair_diesize_check.csv", "표현 보완", "'73쌍 중 72쌍'으로 쓰는 게 정확"),
        claim("1-24", "1 902장과의 관계", "원본 Train/Test가 크기별로 크게 갈림", "(정성)",
              f"라벨 1,000장 이상 {len(big10)}개 크기 중 Test 비율이 10% 이하 또는 90% 이상인 크기 {skew}개",
              "results/10_label_size_counts.csv", "근거: 커밋 안 된 파일",
              "Train/Test 장수는 10에만 있음. 10을 지우면 근거가 사라짐"),
        claim("1-25", "1 902장과의 관계", "902장은 모두 원본 Test", "(전부)", "9개 유형 모두 {'Test': n}" if all_test
              else "확인 안 됨", "results/00_source_check_summary.txt", "일치" if all_test else "불일치"),
        claim("1-26", "1 902장과의 관계", "라벨 수 1위 크기", "25x27", first, "results2/11_size_profile_all.csv",
              ok(first, "25x27")),
        claim("1-27", "1 902장과의 관계", "25x27의 902장 안 장수", "5", n902, "results2/08_size_by_type.csv",
              ok(n902, "5")),
    ]


def claims_later(conc):
    s04 = (RES1 / "04_lot_split_summary.md").read_text(encoding="utf-8")
    acc = "77.5%" if "| lot | B | 77.5% ± 2.0 |" in s04 else "확인 안 됨"
    d12 = {r["size"]: r for r in rd(RES2 / "12_defect_dominance_1000plus.csv")}
    r39 = d12["39x37"]
    cand = {r["size"] for r in rd(RES2 / "12_candidates.csv")}
    n_ok = Counter()
    kinds = Counter()
    for r in conc:
        if r["size"] in cand:
            n_ok[r["size"]] += 1
            kinds[r["type"]] += 1
    dist = Counter(n_ok.get(s, 0) for s in cand)
    conc_hits = [f"{r['size']} {r['type']}" for r in conc if r["lot_concentrated"]]
    sh = {r["size"]: r for r in rd(RES2 / "12_edgering_lot_share_summary.csv")}
    txt08 = (RES2 / "08_report.md").read_text(encoding="utf-8")
    return [
        claim("3-1", "3 진행 안 함", "장수가 충분한 유형은 4~5개뿐", "4~5",
              "후보 24개 크기별 30장 이상 불량 유형 수: " + ", ".join(f"{k}개 유형 {v}곳" for k, v in sorted(dist.items())),
              "results2/13_type_lot_concentration.csv, results2/12_candidates.csv", "표현 보완",
              "'충분'을 30장 이상으로 보면 4~5개인 크기는 일부이고, 대부분은 그보다 적음"),
        claim("3-2", "3 진행 안 함", "충분한 유형은 Edge-Loc·Loc·Center·Scratch 위주", "(정성)",
              ", ".join(f"{t} {n}곳" for t, n in kinds.most_common()),
              "results2/13_type_lot_concentration.csv", "정성 판단", "30장 이상인 (크기, 유형)을 유형별로 센 수"),
        claim("3-3", "3 진행 안 함", "39x37 Donut / Edge-Ring / Near-full 장수", "22 / 15 / 15",
              f"{r39['Donut']} / {r39['Edge-Ring']} / {r39['Near-full']}",
              "results2/12_defect_dominance_1000plus.csv",
              ok(f"{r39['Donut']} / {r39['Edge-Ring']} / {r39['Near-full']}", "22 / 15 / 15")),
        claim("3-4", "3 진행 안 함", "902장 9개 유형 정확도", "77.5%", acc + " (04 lot 5-fold B, README 대표값)",
              "results/04_lot_split_summary.md", "일치" if acc == "77.5%" else "불일치",
              "03의 7:3 1회 A 모델도 77.5%라 어느 값인지 문장에 적는 게 좋음"),
        claim("4-1", "4 한계", "특정 lot 몇 개에서 나와 한 크기에 몰린 사례는 확인하지 않음", "(미확인)",
              f"13 3번에서 확인함: 특정 lot 몰림 {len(conc_hits)}건 ({', '.join(conc_hits)})",
              "results2/13_type_lot_concentration.csv", "갱신 필요"),
        claim("4-2", "4 한계", "크기가 섞인 lot (63x62 관련)", "8", sh["63x62"]["n_lots_mixed_size"],
              "results2/12_edgering_lot_share_summary.csv", ok(sh["63x62"]["n_lots_mixed_size"], "8"),
              "섞인 다른 크기 웨이퍼는 모두 라벨 없음(13 4번)"),
        claim("4-3", "4 한계", "902장에는 크기 섞인 lot이 없음", "0",
              "0 / 520" if "크기가 섞인 lot 0개 / 520개" in txt08 else "확인 안 됨",
              "results2/08_report.md", "일치" if "크기가 섞인 lot 0개 / 520개" in txt08 else "불일치"),
        claim("요약-1", "요약", "Edge-Ring 세 크기는 수십 개 lot에 걸침", "수십 개",
              "/".join(sh[s]["n_lots_with_edge_ring"] for s in ("38x36", "53x52", "63x62")),
              "results2/12_edgering_lot_share_summary.csv", "일치"),
        claim("2-1", "2 해석 / 요약", "두 크기는 실제 경향, 하나는 라벨링 영향 가능성 / 만성 불량 / 제품별 기준선",
              "-", "-", "-", "해석", "숫자 대조 대상 아님. 근거는 1-15~1-20"),
    ]


def conclusion_claims(dom, conc):
    return claims_sizes() + claims_defect(dom) + claims_edgering() + claims_other() + claims_later(conc)


# ---------------------------------------------------------------------------
# 저장과 보고서
# ---------------------------------------------------------------------------
def write_csv(name, rows):
    with open(OUT_DIR / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def fmt(v, kind=""):
    if kind == "pct":
        return f"{v:.1%}"
    if isinstance(v, bool):
        return "예" if v else ""
    return f"{v:,}" if isinstance(v, int) else str(v)


def table(rows, spec):
    lines = ["| " + " | ".join(h for _, h, _ in spec) + " |", "|" + "---|" * len(spec)]
    lines += ["| " + " | ".join(fmt(r[c], k) for c, _, k in spec) + " |" for r in rows]
    return lines


CLAIM_SPEC = [("id", "번호", ""), ("claim", "내용", ""), ("stated", "결론에 적힌 값", ""),
              ("found", "파일에서 확인한 값", ""), ("verdict", "판정", ""), ("source", "출처", ""),
              ("note", "메모", "")]


def report(dom, conc, same, claims):
    n_conc = sum(r["lot_concentrated"] for r in conc)
    must = [r for r in conc if (r["size"], r["type"]) in MUST_INCLUDE]
    s_lot = share_summary([r["lot_share"] for r in same])
    s_same = share_summary([r["same_share"] for r in same])
    changed = [r for r in same if (r["lot_n_wafers"], r["lot_n_labeled"], r["lot_n_edge_ring"]) !=
               (r["same_n_wafers"], r["same_n_labeled"], r["same_n_edge_ring"])]
    conc_spec = [("size", "크기", ""), ("type", "유형", ""), ("n_type", "장수", ""), ("n_lots", "lot 수", ""),
                 ("top3_lots_n", "상위 3 lot 장수", ""), ("top3_lots_share", "상위 3 lot 비율", "pct"),
                 ("lot_concentrated", "특정 lot 몰림", ""), ("top3_lots", "상위 3 lot", "")]
    same_spec = [("lotName", "lot", ""), ("lot_n_wafers", "lot 전체: 웨이퍼", ""),
                 ("lot_n_labeled", "라벨", ""), ("lot_n_edge_ring", "Edge-Ring", ""), ("lot_share", "비율", "pct"),
                 ("same_n_wafers", "63x62만: 웨이퍼", ""), ("same_n_labeled", "라벨", ""),
                 ("same_n_edge_ring", "Edge-Ring", ""), ("same_share", "비율", "pct"),
                 ("other_size_wafers", "다른 크기 웨이퍼", "")]
    sum_rows = [{"basis": "lot 전체 (12)", **s_lot}, {"basis": "63x62만 (13)", **s_same}]
    return [
        "# 13 결론 점검 (스크립트 자동 생성, 모델 학습 없음)", "",
        "## 1. 결론 문단 숫자 대조", "",
        "- 판정: " + ", ".join(f"{k} {v}" for k, v in Counter(c["verdict"] for c in claims).most_common()), "",
        "### 일치가 아닌 항목", "",
        *table([c for c in claims if c["verdict"] != "일치"], CLAIM_SPEC), "",
        "### 전체", "", *table(claims, CLAIM_SPEC), "",
        f"## 2. 불량 한 유형이 {DOMINANT_CUT:.0%}를 넘은 크기 (라벨 {MIN_LABELED:,}장 이상, none 제외) "
        f"{len(dom)}가지", "",
        *table(dom, [("size", "크기", ""), ("n_defect", "불량 라벨", ""), ("top_defect_type", "최다 유형", ""),
                     ("top_defect_share", "비율", "pct"), ("n_top_type", "장수", ""),
                     ("n_lots_top_type", "그 유형 lot 수", ""), ("top3_lots_share", "상위 3 lot 비율", "pct")]),
        "",
        f"## 3. 유형별 lot 몰림 (크기 안에서 {MIN_TYPE_COUNT}장 이상인 불량 유형, 상위 {TOP_K} lot 비율 "
        f"{LOT_CONC_CUT:.0%} 이상 = 특정 lot 몰림)", "",
        f"- 대상 {len(conc)}개 (크기, 유형) 중 특정 lot 몰림 {n_conc}개. 전체는 13_type_lot_concentration.csv", "",
        "### 꼭 포함 요청 항목", "", *table(must, conc_spec), "",
        "### 전체 (상위 3 lot 비율 높은 순)", "", *table(conc, conc_spec), "",
        "## 4. 63x62 Edge-Ring lot: lot 전체 기준(12) vs 63x62 웨이퍼만(13)", "",
        f"- Edge-Ring lot {len(same)}개 중 두 기준의 장수가 다른 lot {len(changed)}개", "",
        "### lot별 Edge-Ring 비율 분포 비교", "",
        *table(sum_rows, [("basis", "기준", ""), ("n_lots", "lot 수", ""), ("min", "최소", "pct"),
                          ("q1", "Q1", "pct"), ("median", "중앙값", "pct"), ("q3", "Q3", "pct"),
                          ("max", "최대", "pct"), ("n_share_1", "100%인 lot", "")]), "",
        "### 두 기준이 다른 lot", "", *table(changed, same_spec), "",
        "### 전체 (Edge-Ring 많은 순, 63x62만 기준)", "", *table(same, same_spec),
    ]


def main():
    recs = read_records()
    labeled, lots = type_lot_counts(recs)
    dom = dominant_rows(labeled, lots)
    check_dominant_against_12(dom)
    conc = concentration_rows(labeled, lots)
    same = same_size_rows(recs)
    claims = conclusion_claims(dom, conc)
    write_csv("13_conclusion_claims.csv", claims)
    write_csv("13_dominant_defect_sizes.csv", dom)
    write_csv("13_type_lot_concentration.csv", conc)
    write_csv("13_edgering_63x62_same_size.csv", same)
    (OUT_DIR / "13_report.md").write_text("\n".join(report(dom, conc, same, claims)) + "\n", encoding="utf-8")
    print(f"완료: 60% 초과 {len(dom)}개, (크기,유형) {len(conc)}개 중 몰림 "
          f"{sum(r['lot_concentrated'] for r in conc)}개, 63x62 ER lot {len(same)}개")


if __name__ == "__main__":
    main()

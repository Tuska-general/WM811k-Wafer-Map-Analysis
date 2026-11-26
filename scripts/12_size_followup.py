"""12_size_followup: 11_size_profile의 후속 분석 2가지. 모델 학습은 하지 않는다.

비유: 11은 창고 상자를 크기별로 줄 세운 것이다. 12는 (1) 크기마다 '불량' 라벨끼리만 봤을 때
여러 유형이 섞여 있는지, (2) Edge-Ring만 잔뜩 나온 세 크기 안을 lot 단위로 들여다본다.

1. 크기 안 분류 후보 (사용자 결정 (나), 2026-11-27)
   - 대상: 라벨 있는 맵(none 포함) 1,000장 이상인 크기 (11과 같은 조건)
   - 불량 라벨 = 라벨 있는 맵 중 none이 아닌 것
   - 불량 몰림 = 불량 라벨 중 가장 많은 유형의 비율. 60% 이하인 크기를 후보로 고른다
   - 후보마다 불량 라벨 수, 불량 유형별 장수, 불량 라벨이 나온 lot 수
2. Edge-Ring이 다수인 38x36, 53x52, 63x62 (가로세로 쌍은 묶지 않음)
   - 전체 맵 수, 라벨 있는 맵 수, 라벨률
   - 불량 칩 비율 = 값 2인 칸 수 / 값 1 또는 2인 칸 수 (웨이퍼 위 칩 중 불량 칩 비율).
     라벨 있는 맵과 라벨 없는 맵의 분포를 1사분위·중앙값·3사분위로 비교 (numpy percentile 기본 방식)
   - 이 크기의 라벨 있는 맵이 든 lot과 라벨 없는 맵이 든 lot이 겹치는지
   - Edge-Ring이 나온 lot마다: lot 전체 웨이퍼 수, 라벨 있는 수, 그중 Edge-Ring 수
     (lot 전체 = 원본 전체에서 같은 lotName인 행. 다른 크기 웨이퍼가 섞이면 따로 적음)
     그리고 lot별 'Edge-Ring 수 / 라벨 있는 수' 분포 요약

읽기 방식: 00_source_check.py의 허용 목록 Unpickler. 위 세 크기의 맵만 읽는 순간 칸 값을 세고 버린다.
라벨 없음 기준: failureType이 비었거나 '0' (00과 같음). 크기 표기: '세로x가로' (08·11과 같음).

출력 (results2/12_*, 기존 결과는 건드리지 않음)
- 12_defect_dominance_1000plus.csv : 라벨 1,000장 이상 크기 31가지 전체의 불량 몰림
- 12_candidates.csv                 : 그중 불량 몰림 60% 이하
- 12_edgering_sizes.csv             : 세 크기의 장수·라벨률·불량 칩 비율·lot 겹침
- 12_edgering_lots.csv              : 세 크기에서 Edge-Ring이 나온 lot별 표
- 12_edgering_lot_share_summary.csv : lot별 Edge-Ring 비율 분포 요약
- 12_report.md

실행: .venv/bin/python scripts/12_size_followup.py   (원본 pkl 읽기에 몇 분)
"""

import csv
import io
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results2"
PROFILE11 = OUT_DIR / "11_size_profile_all.csv"
UNLABELED = ("", "0")
NONE = "none"
EDGE_RING = "Edge-Ring"
MIN_LABELED = 1000
CANDIDATE_CUT = 0.60
TARGETS = [(38, 36), (53, 52), (63, 62)]


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


src00 = _load("src00", "00_source_check.py")
TYPES = sorted(set(src00.FOLDER_TO_TYPE.values()))
DEFECT_TYPES = [t for t in TYPES if t != NONE]


# ---------------------------------------------------------------------------
# 원본 읽기: 대상 크기의 맵만 칸 값을 센다
# ---------------------------------------------------------------------------
class CountingUnpickler(src00.AllowListUnpickler):
    """00의 Unpickler와 같되, TARGETS 크기의 웨이퍼 맵은 (불량 칩 수, 칩 수)를 세어 남긴다."""

    def find_class(self, module, name):
        obj = super().find_class(module, name)
        return self._frombuffer if obj is src00.frombuffer_light else obj

    def _frombuffer(self, buf, dtype, shape, order):
        if np.dtype(dtype) != np.uint8:
            return src00.frombuffer_light(buf, dtype, shape, order)
        ws = src00.WaferShape(shape)
        ws.counts = None
        if ws.shape in TARGETS:
            arr = np.frombuffer(bytes(buf), dtype=np.uint8)
            if arr.size != shape[0] * shape[1]:
                raise SystemExit(f"맵 크기와 칸 수가 다름: {shape}, {arr.size}")
            vals = np.bincount(arr, minlength=3)
            if vals.size > 3:
                raise SystemExit(f"0/1/2 밖의 칸 값: {np.flatnonzero(vals[3:]) + 3}")
            ws.counts = (int(vals[2]), int(vals[1] + vals[2]))
        return ws


def read_original():
    keep = src00.find_referenced_memo_keys(src00.PKL_PATH)
    with src00.PKL_PATH.open("rb") as f:
        up = CountingUnpickler(io.BufferedReader(f, buffer_size=1 << 22), keep)
        df = up.load()
    _, cols = src00.to_columns(df)
    for c in ("waferMap", "failureType", "lotName"):
        if c not in cols:
            raise SystemExit(f"원본에 {c} 칸이 없음")
    return cols


def build_records(cols):
    """행마다 (크기, 유형 또는 '', lot, 불량칩 비율 또는 None)."""
    recs = []
    for m, ft, lot in zip(cols["waferMap"], cols["failureType"], cols["lotName"]):
        if not isinstance(m, src00.WaferShape):
            raise SystemExit(f"맵 자리에 예상 밖 값: {type(m).__name__}")
        t = src00.unwrap_label(ft)
        t = "" if t in UNLABELED else t
        if t and t not in TYPES:
            raise SystemExit(f"예상 밖 유형 이름: {t!r}")
        ratio = None
        if m.counts is not None:
            bad, chips = m.counts
            ratio = bad / chips if chips else float("nan")
        recs.append((m.shape, t, str(lot), ratio))
    return recs


# ---------------------------------------------------------------------------
# 1. 불량 라벨 기준 몰림
# ---------------------------------------------------------------------------
def size_name(hw):
    return f"{hw[0]}x{hw[1]}"


def defect_dominance(recs):
    labeled = Counter()
    types = defaultdict(Counter)
    defect_lots = defaultdict(set)
    for hw, t, lot, _ in recs:
        if not t:
            continue
        labeled[hw] += 1
        if t != NONE:
            types[hw][t] += 1
            defect_lots[hw].add(lot)
    rows = []
    for hw, n_lab in labeled.items():
        if n_lab < MIN_LABELED:
            continue
        c = types[hw]
        n_def = sum(c.values())
        top_t, top_n = max(c.items(), key=lambda kv: (kv[1], kv[0])) if n_def else ("", 0)
        row = {"size": size_name(hw), "n_labeled": n_lab, "n_none": n_lab - n_def, "n_defect": n_def,
               "n_defect_lots": len(defect_lots[hw]), "top_defect_type": top_t,
               "top_defect_share": round(top_n / n_def, 4) if n_def else ""}
        row.update({t: c[t] for t in DEFECT_TYPES})
        rows.append(row)
    return sorted(rows, key=lambda r: -r["n_labeled"])


def candidates(rows):
    return [r for r in rows if r["top_defect_share"] != "" and r["top_defect_share"] <= CANDIDATE_CUT]


# ---------------------------------------------------------------------------
# 2. Edge-Ring 세 크기
# ---------------------------------------------------------------------------
def quartiles(xs):
    xs = np.asarray([x for x in xs if x is not None and not np.isnan(x)], dtype=float)
    if xs.size == 0:
        return {"n": 0, "q1": "", "median": "", "q3": "", "min": "", "max": ""}
    q1, med, q3 = np.percentile(xs, [25, 50, 75])
    return {"n": int(xs.size), "q1": round(q1, 4), "median": round(med, 4), "q3": round(q3, 4),
            "min": round(xs.min(), 4), "max": round(xs.max(), 4)}


def lot_index(recs):
    """lot마다 (전체 행 수, 라벨 있는 수, 유형 Counter, 크기 Counter)."""
    idx = defaultdict(lambda: {"n": 0, "lab": 0, "types": Counter(), "sizes": Counter()})
    for hw, t, lot, _ in recs:
        d = idx[lot]
        d["n"] += 1
        d["sizes"][hw] += 1
        if t:
            d["lab"] += 1
            d["types"][t] += 1
    return idx


def size_summary(hw, recs):
    mine = [r for r in recs if r[0] == hw]
    lab = [r for r in mine if r[1]]
    unl = [r for r in mine if not r[1]]
    n_zero_chip = sum(1 for r in mine if r[3] is not None and np.isnan(r[3]))
    lab_lots, unl_lots = {r[2] for r in lab}, {r[2] for r in unl}
    ql, qu = quartiles([r[3] for r in lab]), quartiles([r[3] for r in unl])
    row = {"size": size_name(hw), "n_total": len(mine), "n_labeled": len(lab), "n_unlabeled": len(unl),
           "label_rate": round(len(lab) / len(mine), 4), "n_maps_no_chip": n_zero_chip,
           "n_lots_labeled": len(lab_lots), "n_lots_unlabeled": len(unl_lots),
           "n_lots_both": len(lab_lots & unl_lots), "n_lots_labeled_only": len(lab_lots - unl_lots),
           "n_lots_unlabeled_only": len(unl_lots - lab_lots)}
    row.update({f"lab_{k}": v for k, v in ql.items()})
    row.update({f"unl_{k}": v for k, v in qu.items()})
    return row


def edgering_lot_rows(hw, recs, idx):
    er_lots = sorted({r[2] for r in recs if r[0] == hw and r[1] == EDGE_RING})
    rows = []
    for lot in er_lots:
        d = idx[lot]
        er = d["types"][EDGE_RING]
        rows.append({"size": size_name(hw), "lotName": lot, "n_wafers_lot": d["n"],
                     "n_wafers_this_size": d["sizes"][hw], "n_wafers_other_size": d["n"] - d["sizes"][hw],
                     "n_labeled": d["lab"], "n_edge_ring": er, "edge_ring_share_of_labeled": round(er / d["lab"], 4),
                     "other_labels": ";".join(f"{t}({n})" for t, n in sorted(d["types"].items()) if t != EDGE_RING)})
    return sorted(rows, key=lambda r: (-r["n_edge_ring"], r["lotName"]))


def share_summary(hw, lot_rows):
    shares = [r["edge_ring_share_of_labeled"] for r in lot_rows]
    q = quartiles(shares)
    return {"size": size_name(hw), "n_lots_with_edge_ring": len(lot_rows), **{f"share_{k}": v for k, v in q.items()
                                                                              if k != "n"},
            "n_lots_share_1": sum(1 for s in shares if s == 1.0),
            "n_lots_all_labeled": sum(1 for r in lot_rows if r["n_labeled"] == r["n_wafers_lot"]),
            "n_lots_mixed_size": sum(1 for r in lot_rows if r["n_wafers_other_size"] > 0)}


# ---------------------------------------------------------------------------
# 11 결과와 대조, 저장, 보고서
# ---------------------------------------------------------------------------
def check_against_11(dom_rows, size_rows):
    with open(PROFILE11, encoding="utf-8") as f:
        p11 = {r["size"]: r for r in csv.DictReader(f)}
    big11 = {s for s, r in p11.items() if int(r["n_labeled"]) >= MIN_LABELED}
    if big11 != {r["size"] for r in dom_rows}:
        raise SystemExit("라벨 1,000장 이상 크기 목록이 11과 다름")
    for r in dom_rows:
        q = p11[r["size"]]
        if int(q["n_labeled"]) != r["n_labeled"] or int(q[NONE]) != r["n_none"]:
            raise SystemExit(f"{r['size']}: 라벨/none 장수가 11과 다름")
        if any(int(q[t]) != r[t] for t in DEFECT_TYPES):
            raise SystemExit(f"{r['size']}: 불량 유형 장수가 11과 다름")
    for r in size_rows:
        q = p11[r["size"]]
        if int(q["n_total"]) != r["n_total"] or int(q["n_labeled"]) != r["n_labeled"]:
            raise SystemExit(f"{r['size']}: 전체/라벨 장수가 11과 다름")
        if r["lab_n"] + r["unl_n"] + r["n_maps_no_chip"] != r["n_total"]:
            raise SystemExit(f"{r['size']}: 불량 칩 비율을 센 맵 수가 전체와 다름")


def write_csv(name, rows):
    path = OUT_DIR / name
    if not rows:
        path.write_text("(해당 없음)\n", encoding="utf-8")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def fmt(v, kind=""):
    if v == "" or v is None:
        return ""
    if kind == "pct":
        return f"{v:.1%}"
    if kind == "r":
        return f"{v:.4f}"
    return f"{v:,}" if isinstance(v, int) and not isinstance(v, bool) else str(v)


def table(rows, spec):
    """spec = [(열 이름, 머리글, 형식)]"""
    lines = ["| " + " | ".join(h for _, h, _ in spec) + " |", "|" + "---|" * len(spec)]
    lines += ["| " + " | ".join(fmt(r[c], k) for c, _, k in spec) + " |" for r in rows]
    return lines


DOM_SPEC = ([("size", "크기", ""), ("n_labeled", "라벨 있음", ""), ("n_none", "none", ""),
             ("n_defect", "불량 라벨", ""), ("n_defect_lots", "불량 라벨 lot 수", ""),
             ("top_defect_type", "최다 불량 유형", ""), ("top_defect_share", "불량 몰림", "pct")]
            + [(t, t, "") for t in DEFECT_TYPES])


def report(t):
    s = t["sizes"]
    lines = [
        "# 12 크기 후속 분석 (스크립트 자동 생성, 모델 학습 없음)", "",
        f"## 1. 크기 안 분류 후보 (라벨 {MIN_LABELED:,}장 이상, none을 뺀 불량 라벨 기준 몰림 "
        f"{CANDIDATE_CUT:.0%} 이하)", "",
        f"- 후보 {len(t['cand'])}가지 / 대상 크기 {len(t['dom'])}가지. "
        "불량 몰림 = 불량 라벨 중 가장 많은 유형의 비율. lot 수 = 그 크기의 불량 라벨이 든 lot 수", "",
        *table(t["cand"], DOM_SPEC), "",
        f"### 참고: 대상 {len(t['dom'])}가지 전체 (불량 몰림 낮은 순)", "",
        *table(sorted(t["dom"], key=lambda r: (r["top_defect_share"] == "", r["top_defect_share"])), DOM_SPEC), "",
        "## 2. Edge-Ring이 다수인 세 크기", "",
        "### 2-1. 장수와 라벨률", "",
        *table(s, [("size", "크기", ""), ("n_total", "전체", ""), ("n_labeled", "라벨 있음", ""),
                   ("n_unlabeled", "라벨 없음", ""), ("label_rate", "라벨률", "pct")]), "",
        "### 2-2. 불량 칩 비율 (불량 칩 / 웨이퍼 위 칩)", "",
        *table(s, [("size", "크기", ""), ("lab_n", "라벨 있음 n", ""), ("lab_q1", "Q1", "r"),
                   ("lab_median", "중앙값", "r"), ("lab_q3", "Q3", "r"), ("unl_n", "라벨 없음 n", ""),
                   ("unl_q1", "Q1", "r"), ("unl_median", "중앙값", "r"), ("unl_q3", "Q3", "r"),
                   ("n_maps_no_chip", "칩 0개 맵", "")]), "",
        "### 2-3. 라벨 있는 lot과 라벨 없는 lot의 겹침 (이 크기 웨이퍼 기준)", "",
        *table(s, [("size", "크기", ""), ("n_lots_labeled", "라벨 있는 맵이 든 lot", ""),
                   ("n_lots_unlabeled", "라벨 없는 맵이 든 lot", ""), ("n_lots_both", "둘 다", ""),
                   ("n_lots_labeled_only", "라벨 있는 쪽만", ""), ("n_lots_unlabeled_only", "라벨 없는 쪽만", "")]), "",
        "### 2-4. Edge-Ring이 나온 lot의 Edge-Ring 비율 (Edge-Ring 수 / 라벨 있는 수) 분포", "",
        *table(t["share"], [("size", "크기", ""), ("n_lots_with_edge_ring", "lot 수", ""),
                            ("share_min", "최소", "pct"), ("share_q1", "Q1", "pct"),
                            ("share_median", "중앙값", "pct"), ("share_q3", "Q3", "pct"),
                            ("share_max", "최대", "pct"), ("n_lots_share_1", "100%인 lot", ""),
                            ("n_lots_all_labeled", "전부 라벨 있는 lot", ""),
                            ("n_lots_mixed_size", "다른 크기 섞인 lot", "")]), "",
        "- lot별 전체 표는 12_edgering_lots.csv (lot 전체 웨이퍼 수, 라벨 있는 수, Edge-Ring 수, 다른 라벨)", "",
    ]
    for hw in TARGETS:
        rows = [r for r in t["lots"] if r["size"] == size_name(hw)]
        lines += [f"#### {size_name(hw)} lot별 (Edge-Ring 많은 순)", "",
                  *table(rows, [("lotName", "lot", ""), ("n_wafers_lot", "lot 전체", ""),
                                ("n_labeled", "라벨 있음", ""), ("n_edge_ring", "Edge-Ring", ""),
                                ("edge_ring_share_of_labeled", "비율", "pct"), ("other_labels", "다른 라벨", "")]), ""]
    return lines


def main():
    recs = build_records(read_original())
    dom = defect_dominance(recs)
    idx = lot_index(recs)
    sizes = [size_summary(hw, recs) for hw in TARGETS]
    lots = [r for hw in TARGETS for r in edgering_lot_rows(hw, recs, idx)]
    share = [share_summary(hw, [r for r in lots if r["size"] == size_name(hw)]) for hw in TARGETS]
    check_against_11(dom, sizes)
    t = {"dom": dom, "cand": candidates(dom), "sizes": sizes, "lots": lots, "share": share}
    for name, key in [("12_defect_dominance_1000plus.csv", "dom"), ("12_candidates.csv", "cand"),
                      ("12_edgering_sizes.csv", "sizes"), ("12_edgering_lots.csv", "lots"),
                      ("12_edgering_lot_share_summary.csv", "share")]:
        write_csv(name, t[key])
    (OUT_DIR / "12_report.md").write_text("\n".join(report(t)) + "\n", encoding="utf-8")
    print(f"완료: 후보 {len(t['cand'])}가지 / {len(dom)}가지, Edge-Ring lot {len(lots)}개")


if __name__ == "__main__":
    main()

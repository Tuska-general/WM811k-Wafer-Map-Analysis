"""15_dominant4_followup: 불량 한 유형이 60%를 넘은 7개 크기 중 12에서 안 본 4개 크기를 12번 2처럼 정리한다.
모델 학습은 하지 않는다.

비유: 12에서 Edge-Ring 세 크기를 "정말 그 제품의 경향인지, 라벨을 골라 붙여서 그렇게 보이는지" 살폈다.
15는 같은 질문을 나머지 네 크기에 던진다.

대상 크기와 최다 불량 유형 (13_dominant_defect_sizes.csv)
- 43x42 Edge-Ring, 41x41 Edge-Ring, 25x27 Center, 44x41 Edge-Loc

5-1. 크기마다 전체 맵 수, 라벨 있는 맵 수, 라벨률
5-2. 불량 칩 비율(값 2인 칸 / 값 1 또는 2인 칸, 12와 같은 정의)의 1사분위·중앙값·3사분위를 네 그룹으로 비교
     라벨 없음 / 라벨 none / 라벨 최다 불량 유형 / 라벨 그 밖의 불량
5-3. 이 크기의 라벨 있는 맵이 든 lot과 라벨 없는 맵이 든 lot의 겹침 (라벨 있는 쪽만 / 둘 다 / 라벨 없는 쪽만)
5-4. 최다 불량 유형이 나온 lot마다 이 크기 웨이퍼 수, 그중 라벨 있는 수, 최다 유형 수, 비율(최다 유형 / 라벨 있는 수)
     크기가 섞인 lot도 이 크기 웨이퍼만 센다. 섞인 lot 수(lot 안에 다른 크기 웨이퍼가 있는 lot)는 따로 적는다.
     비율 분포 요약(최소, 사분위, 최대, 100%인 lot 수)
5-5. 판단은 이 스크립트가 하지 않는다. 숫자만 낸다 (판단은 results2/15_judgement.md에 따로 적음)

읽기 방식: 00_source_check.py의 허용 목록 Unpickler. 대상 크기의 맵만 읽는 순간 칸 값을 세고 버린다.
라벨 없음 기준: failureType이 비었거나 '0' (00과 같음). 크기 표기: '세로x가로'.

출력 (results2/15_*, 기존 결과는 건드리지 않음)
- 15_sizes.csv           : 5-1, 5-3
- 15_defect_ratio.csv    : 5-2 (크기 x 그룹)
- 15_top_type_lots.csv   : 5-4 lot별 표
- 15_top_type_lot_summary.csv : 5-4 분포 요약
- 15_report.md

실행: .venv/bin/python scripts/15_dominant4_followup.py   (원본 pkl 읽기에 몇 분)
"""

import csv
import importlib.util
import io
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results2"
PROFILE11 = OUT_DIR / "11_size_profile_all.csv"
DOM13 = OUT_DIR / "13_dominant_defect_sizes.csv"
UNLABELED = ("", "0")
NONE = "none"
TOP = {(43, 42): "Edge-Ring", (41, 41): "Edge-Ring", (25, 27): "Center", (44, 41): "Edge-Loc"}
GROUPS = ["라벨 없음", "라벨 none", "라벨 최다 불량 유형", "라벨 그 밖의 불량"]


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


src00 = _load("src00", "00_source_check.py")
c12 = _load("c12", "12_size_followup.py")  # quartiles 재사용 (pkl 안 읽음)
TYPES = sorted(set(src00.FOLDER_TO_TYPE.values()))


def size_name(hw):
    return f"{hw[0]}x{hw[1]}"


class CountingUnpickler(src00.AllowListUnpickler):
    """12의 CountingUnpickler와 같되 대상 크기가 TOP의 네 크기."""

    def find_class(self, module, name):
        obj = super().find_class(module, name)
        return self._frombuffer if obj is src00.frombuffer_light else obj

    def _frombuffer(self, buf, dtype, shape, order):
        if np.dtype(dtype) != np.uint8:
            return src00.frombuffer_light(buf, dtype, shape, order)
        ws = src00.WaferShape(shape)
        ws.counts = None
        if ws.shape in TOP:
            arr = np.frombuffer(bytes(buf), dtype=np.uint8)
            if arr.size != shape[0] * shape[1]:
                raise SystemExit(f"맵 크기와 칸 수가 다름: {shape}, {arr.size}")
            vals = np.bincount(arr, minlength=3)
            if vals.size > 3:
                raise SystemExit(f"0/1/2 밖의 칸 값: {np.flatnonzero(vals[3:]) + 3}")
            ws.counts = (int(vals[2]), int(vals[1] + vals[2]))
        return ws


def read_records():
    """행마다 (크기, 유형 또는 '', lot, 불량 칩 비율 또는 None)."""
    keep = src00.find_referenced_memo_keys(src00.PKL_PATH)
    with src00.PKL_PATH.open("rb") as f:
        df = CountingUnpickler(io.BufferedReader(f, buffer_size=1 << 22), keep).load()
    _, cols = src00.to_columns(df)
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


def group_of(t, top):
    if not t:
        return GROUPS[0]
    if t == NONE:
        return GROUPS[1]
    return GROUPS[2] if t == top else GROUPS[3]


def size_rows(hw, mine):
    lab = [r for r in mine if r[1]]
    unl = [r for r in mine if not r[1]]
    lab_lots, unl_lots = {r[2] for r in lab}, {r[2] for r in unl}
    return {"size": size_name(hw), "top_type": TOP[hw], "n_total": len(mine), "n_labeled": len(lab),
            "n_unlabeled": len(unl), "label_rate": round(len(lab) / len(mine), 4),
            "n_maps_no_chip": sum(1 for r in mine if r[3] is not None and np.isnan(r[3])),
            "n_lots_labeled": len(lab_lots), "n_lots_unlabeled": len(unl_lots),
            "n_lots_both": len(lab_lots & unl_lots), "n_lots_labeled_only": len(lab_lots - unl_lots),
            "n_lots_unlabeled_only": len(unl_lots - lab_lots)}


def ratio_rows(hw, mine):
    rows = []
    for g in GROUPS:
        q = c12.quartiles([r[3] for r in mine if group_of(r[1], TOP[hw]) == g])
        rows.append({"size": size_name(hw), "group": g, **q})
    return rows


def lot_rows(hw, mine, lot_sizes):
    top = TOP[hw]
    per = defaultdict(lambda: {"n": 0, "lab": 0, "top": 0})
    for _, t, lot, _ in mine:
        d = per[lot]
        d["n"] += 1
        d["lab"] += bool(t)
        d["top"] += t == top
    rows = []
    for lot, d in per.items():
        if d["top"] == 0:
            continue
        other = sum(n for s, n in lot_sizes[lot].items() if s != hw)
        rows.append({"size": size_name(hw), "top_type": top, "lotName": lot, "n_wafers_this_size": d["n"],
                     "n_labeled": d["lab"], "n_top_type": d["top"], "top_share_of_labeled": round(d["top"] / d["lab"], 4),
                     "n_wafers_other_size_in_lot": other})
    return sorted(rows, key=lambda r: (-r["n_top_type"], r["lotName"]))


def lot_summary(hw, rows):
    q = c12.quartiles([r["top_share_of_labeled"] for r in rows])
    return {"size": size_name(hw), "top_type": TOP[hw], "n_lots": len(rows),
            **{f"share_{k}": v for k, v in q.items() if k != "n"},
            "n_lots_share_1": sum(1 for r in rows if r["top_share_of_labeled"] == 1.0),
            "median_wafers_per_lot": float(np.median([r["n_wafers_this_size"] for r in rows])),
            "median_labeled_per_lot": float(np.median([r["n_labeled"] for r in rows])),
            "n_lots_all_labeled": sum(1 for r in rows if r["n_labeled"] == r["n_wafers_this_size"]),
            "n_lots_mixed_size": sum(1 for r in rows if r["n_wafers_other_size_in_lot"] > 0)}


def check(sizes, lots):
    with open(PROFILE11, encoding="utf-8") as f:
        p11 = {r["size"]: r for r in csv.DictReader(f)}
    with open(DOM13, encoding="utf-8") as f:
        d13 = {r["size"]: r for r in csv.DictReader(f)}
    for r in sizes:
        q = p11[r["size"]]
        if (int(q["n_total"]), int(q["n_labeled"])) != (r["n_total"], r["n_labeled"]):
            raise SystemExit(f"{r['size']}: 전체/라벨 장수가 11과 다름")
        if d13[r["size"]]["top_defect_type"] != r["top_type"]:
            raise SystemExit(f"{r['size']}: 최다 불량 유형이 13과 다름")
        mine = [x for x in lots if x["size"] == r["size"]]
        if len(mine) != int(d13[r["size"]]["n_lots_top_type"]):
            raise SystemExit(f"{r['size']}: 최다 유형 lot 수가 13과 다름")
        if sum(x["n_top_type"] for x in mine) != int(d13[r["size"]]["n_top_type"]):
            raise SystemExit(f"{r['size']}: 최다 유형 장수가 13과 다름")
        if r["n_maps_no_chip"]:
            raise SystemExit(f"{r['size']}: 칩이 0개인 맵 {r['n_maps_no_chip']}장")


def write_csv(name, rows):
    with open(OUT_DIR / name, "w", newline="", encoding="utf-8") as f:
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
    lines = ["| " + " | ".join(h for _, h, _ in spec) + " |", "|" + "---|" * len(spec)]
    lines += ["| " + " | ".join(fmt(r[c], k) for c, _, k in spec) + " |" for r in rows]
    return lines


def report(sizes, ratios, lots, summ):
    lines = [
        "# 15 불량 한 유형 60% 초과 네 크기 정리 (스크립트 자동 생성, 모델 학습 없음)", "",
        "- 대상: 43x42 Edge-Ring, 41x41 Edge-Ring, 25x27 Center, 44x41 Edge-Loc (13_dominant_defect_sizes.csv)",
        "- 불량 칩 비율 = 값 2인 칸 / 값 1 또는 2인 칸 (12와 같음). 판단(5-5)은 15_judgement.md", "",
        "## 5-1. 장수와 라벨률", "",
        *table(sizes, [("size", "크기", ""), ("top_type", "최다 불량 유형", ""), ("n_total", "전체", ""),
                       ("n_labeled", "라벨 있음", ""), ("n_unlabeled", "라벨 없음", ""),
                       ("label_rate", "라벨률", "pct")]), "",
        "## 5-2. 불량 칩 비율 (그룹별)", "",
        *table(ratios, [("size", "크기", ""), ("group", "그룹", ""), ("n", "n", ""), ("min", "최소", "r"),
                        ("q1", "Q1", "r"), ("median", "중앙값", "r"), ("q3", "Q3", "r"), ("max", "최대", "r")]), "",
        "## 5-3. 라벨 있는 lot과 라벨 없는 lot의 겹침 (이 크기 웨이퍼 기준)", "",
        *table(sizes, [("size", "크기", ""), ("n_lots_labeled", "라벨 있는 맵이 든 lot", ""),
                       ("n_lots_unlabeled", "라벨 없는 맵이 든 lot", ""), ("n_lots_labeled_only", "라벨 있는 쪽만", ""),
                       ("n_lots_both", "둘 다", ""), ("n_lots_unlabeled_only", "라벨 없는 쪽만", "")]), "",
        "## 5-4. 최다 불량 유형이 나온 lot의 최다 유형 비율 (이 크기 웨이퍼만, 최다 유형 / 라벨 있는 수)", "",
        *table(summ, [("size", "크기", ""), ("top_type", "유형", ""), ("n_lots", "lot 수", ""),
                      ("share_min", "최소", "pct"), ("share_q1", "Q1", "pct"), ("share_median", "중앙값", "pct"),
                      ("share_q3", "Q3", "pct"), ("share_max", "최대", "pct"), ("n_lots_share_1", "100%인 lot", ""),
                      ("median_wafers_per_lot", "lot당 웨이퍼 중앙값", ""),
                      ("median_labeled_per_lot", "lot당 라벨 중앙값", ""),
                      ("n_lots_all_labeled", "이 크기 웨이퍼 전부 라벨된 lot", ""),
                      ("n_lots_mixed_size", "크기 섞인 lot", "")]), "",
        "- lot별 전체 표는 15_top_type_lots.csv", "",
    ]
    for r in sizes:
        rows = [x for x in lots if x["size"] == r["size"]]
        lines += [f"### {r['size']} {r['top_type']} lot별 (최다 유형 많은 순)", "",
                  *table(rows, [("lotName", "lot", ""), ("n_wafers_this_size", "이 크기 웨이퍼", ""),
                                ("n_labeled", "라벨 있음", ""), ("n_top_type", r["top_type"], ""),
                                ("top_share_of_labeled", "비율", "pct"),
                                ("n_wafers_other_size_in_lot", "lot 안 다른 크기 웨이퍼", "")]), ""]
    return lines


def main():
    recs = read_records()
    lot_sizes = defaultdict(Counter)
    for hw, _, lot, _ in recs:
        lot_sizes[lot][hw] += 1
    sizes, ratios, lots, summ = [], [], [], []
    for hw in TOP:
        mine = [r for r in recs if r[0] == hw]
        sizes.append(size_rows(hw, mine))
        ratios += ratio_rows(hw, mine)
        rows = lot_rows(hw, mine, lot_sizes)
        lots += rows
        summ.append(lot_summary(hw, rows))
    check(sizes, lots)
    write_csv("15_sizes.csv", sizes)
    write_csv("15_defect_ratio.csv", ratios)
    write_csv("15_top_type_lots.csv", lots)
    write_csv("15_top_type_lot_summary.csv", summ)
    (OUT_DIR / "15_report.md").write_text("\n".join(report(sizes, ratios, lots, summ)) + "\n", encoding="utf-8")
    print("완료:", ", ".join(f"{r['size']} 라벨률 {r['label_rate']:.1%}" for r in sizes))


if __name__ == "__main__":
    main()

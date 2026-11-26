"""11_size_profile: 원본 WM-811K 전체(811,457행)를 원본 맵 크기별로 정리한다. 모델 학습은 하지 않는다.

비유: 창고 전체 상자를 크기별로 줄 세우고, 크기마다 라벨 붙은 상자가 몇 개인지,
라벨 내용(유형)이 한쪽으로 쏠렸는지, 어느 lot(출고 묶음)에서 왔는지를 센다.

하는 일 (사용자 요청 1~5)
1. 크기(세로x가로)별 전체 맵 수, 라벨 있는 맵 수, 라벨률, 유형별 장수(none 포함), 몰림 정도.
   몰림 정도 = 라벨 있는 맵 중 가장 많은 유형의 비율 (none도 유형 하나로 셈).
   라벨 있는 맵 1,000장 이상인 크기는 따로 저장.
2. 가로세로를 바꾼 쌍(예: 25x27과 27x25)을 하나로 묶은 기준으로 같은 표.
   쌍마다 두 크기의 dieSize 값이 같은지 확인.
3. 몰림 정도 90% 이상인 크기마다 그 유형이 나온 lot 수와 lot별 장수 상위 5개.
   (모든 크기 대상. 라벨 1장짜리 크기도 100%로 들어가므로 보고서에는 라벨 수를 같이 적음)
4. 라벨 있는 맵의 waferIndex(1~25)별 유형 분포.
5. 라벨 1,000장 이상이면서 몰림 정도 60% 이하인 크기 = '크기 안 분류' 실험 후보. 장수와 lot 수.
   lot 수 = 그 크기의 라벨 있는 맵이 들어 있는 서로 다른 lot 수.

읽기 방식: 00_source_check.py의 허용 목록 Unpickler (웨이퍼 맵 칸 값은 읽지 않고 크기만 남김).
라벨 없음 기준: failureType이 비었거나 '0' (00과 같음). 크기 표기: 08과 같은 '세로x가로'.

출력 (results2/11_*, 기존 결과는 건드리지 않음)
- 11_size_profile_all.csv / 11_size_profile_1000plus.csv
- 11_pair_profile_all.csv / 11_pair_profile_1000plus.csv / 11_pair_diesize_check.csv
- 11_dominant90_lots.csv
- 11_waferindex_types.csv
- 11_candidates.csv
- 11_report.md

실행: .venv/bin/python scripts/11_size_profile.py   (원본 pkl 읽기에 몇 분)
"""

import csv
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results2"
UNLABELED = ("", "0")
MIN_LABELED = 1000
DOMINANT_CUT = 0.90
CANDIDATE_CUT = 0.60
TOP_LOTS = 5


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


src00 = _load("src00", "00_source_check.py")
TYPES = sorted(set(src00.FOLDER_TO_TYPE.values()))  # 원본 유형 이름 (Edge-Loc 등, none 포함)


# ---------------------------------------------------------------------------
# 원본 읽기와 집계
# ---------------------------------------------------------------------------
class Agg:
    """크기 하나(또는 쌍 하나)의 집계 그릇."""

    def __init__(self):
        self.total = 0
        self.types = Counter()
        self.labeled_lots = set()
        self.type_lots = defaultdict(Counter)
        self.die = Counter()

    def add(self, other):
        self.total += other.total
        self.types.update(other.types)
        self.labeled_lots |= other.labeled_lots
        for t, c in other.type_lots.items():
            self.type_lots[t].update(c)
        self.die.update(other.die)

    @property
    def labeled(self):
        return sum(self.types.values())


def as_int(value, what):
    v = float(value)
    if not v.is_integer():
        raise SystemExit(f"{what}가 정수가 아님: {v}")
    return int(v)


def read_original():
    df, _ = src00.load_pkl_light(src00.PKL_PATH)
    _, cols = src00.to_columns(df)
    for c in ("waferMap", "failureType", "lotName", "waferIndex", "dieSize"):
        if c not in cols:
            raise SystemExit(f"원본에 {c} 칸이 없음")
    return cols


def aggregate(cols):
    sizes = defaultdict(Agg)
    wafer_index = defaultdict(Counter)
    n_rows = 0
    for m, ft, lot, wi, die in zip(cols["waferMap"], cols["failureType"], cols["lotName"],
                                   cols["waferIndex"], cols["dieSize"]):
        n_rows += 1
        if not isinstance(m, src00.WaferShape):
            raise SystemExit(f"맵 자리에 예상 밖 값: {type(m).__name__}")
        a = sizes[(m.shape[0], m.shape[1])]
        a.total += 1
        a.die[as_int(die, "dieSize")] += 1
        t = src00.unwrap_label(ft)
        if t in UNLABELED:
            continue
        if t not in TYPES:
            raise SystemExit(f"예상 밖 유형 이름: {t!r}")
        lot = str(lot)
        a.types[t] += 1
        a.labeled_lots.add(lot)
        a.type_lots[t][lot] += 1
        wafer_index[as_int(wi, "waferIndex")][t] += 1
    if n_rows != len(cols["failureType"]):
        raise SystemExit("칸 길이가 서로 다름")
    return sizes, wafer_index, n_rows


# ---------------------------------------------------------------------------
# 표 만들기
# ---------------------------------------------------------------------------
def size_name(hw):
    return f"{hw[0]}x{hw[1]}"


def dominance(a):
    """(가장 많은 유형, 그 비율). 라벨 없으면 ('', None)."""
    if a.labeled == 0:
        return "", None
    t, n = max(a.types.items(), key=lambda kv: (kv[1], kv[0]))
    return t, n / a.labeled


def profile_row(name, a, extra=None):
    top_t, top_r = dominance(a)
    row = {"size": name}
    row.update(extra or {})
    row.update({"n_total": a.total, "n_labeled": a.labeled,
                "label_rate": round(a.labeled / a.total, 4),
                "n_labeled_lots": len(a.labeled_lots),
                "top_type": top_t, "top_share": "" if top_r is None else round(top_r, 4)})
    row.update({t: a.types[t] for t in TYPES})
    return row


def size_rows(sizes):
    rows = [profile_row(size_name(hw), a, {"rows": hw[0], "cols": hw[1]}) for hw, a in sizes.items()]
    return sorted(rows, key=lambda r: (-r["n_labeled"], -r["n_total"], r["size"]))


def pair_groups(sizes):
    """가로세로를 바꾼 크기를 한 그룹으로. 키 = (작은 값, 큰 값)."""
    groups = defaultdict(list)
    for hw in sizes:
        groups[tuple(sorted(hw))].append(hw)
    return groups


def pair_rows(sizes, groups):
    rows = []
    for key, members in groups.items():
        merged = Agg()
        for hw in members:
            merged.add(sizes[hw])
        names = "+".join(size_name(hw) for hw in sorted(members))
        kind = "square" if key[0] == key[1] else ("pair" if len(members) == 2 else "single")
        rows.append(profile_row(names, merged, {"group": size_name(key), "kind": kind}))
    return sorted(rows, key=lambda r: (-r["n_labeled"], -r["n_total"], r["size"]))


def die_str(counter):
    return ";".join(f"{d}({n})" for d, n in sorted(counter.items()))


def pair_die_rows(sizes, groups):
    rows = []
    for key, members in groups.items():
        if len(members) != 2:
            continue
        a_hw, b_hw = sorted(members)
        a, b = sizes[a_hw], sizes[b_hw]
        rows.append({"size_a": size_name(a_hw), "size_b": size_name(b_hw),
                     "n_total_a": a.total, "n_total_b": b.total,
                     "n_labeled_a": a.labeled, "n_labeled_b": b.labeled,
                     "dieSize_a": die_str(a.die), "dieSize_b": die_str(b.die),
                     "same_dieSize": set(a.die) == set(b.die)})
    return sorted(rows, key=lambda r: -(r["n_labeled_a"] + r["n_labeled_b"]))


def dominant_lot_rows(sizes):
    rows = []
    for hw, a in sizes.items():
        top_t, top_r = dominance(a)
        if top_r is None or top_r < DOMINANT_CUT:
            continue
        lots = a.type_lots[top_t]
        base = {"size": size_name(hw), "n_labeled": a.labeled, "top_type": top_t,
                "top_share": round(top_r, 4), "n_top_type": a.types[top_t], "n_lots_top_type": len(lots)}
        ranked = sorted(lots.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP_LOTS]
        # 장수가 같은 lot이 많으면 상위 5개는 이름순으로 잘린다. 5위와 같은 장수인 lot 수를 함께 적는다.
        base["n_lots_tied_with_rank5"] = sum(1 for n in lots.values() if n == ranked[-1][1])
        for rank, (lot, n) in enumerate(ranked, 1):
            rows.append({**base, "lot_rank": rank, "lotName": lot, "n_in_lot": n})
    return sorted(rows, key=lambda r: (-r["n_labeled"], r["size"], r["lot_rank"]))


def wafer_index_rows(wafer_index):
    rows = []
    for wi in sorted(wafer_index):
        c = wafer_index[wi]
        n = sum(c.values())
        row = {"waferIndex": wi, "n_labeled": n}
        row.update({t: c[t] for t in TYPES})
        row.update({f"{t}_share": round(c[t] / n, 4) for t in TYPES})
        rows.append(row)
    return rows


def candidate_rows(size_table):
    keep = [r for r in size_table
            if r["n_labeled"] >= MIN_LABELED and r["top_share"] != "" and r["top_share"] <= CANDIDATE_CUT]
    return [{k: r[k] for k in ("size", "n_total", "n_labeled", "n_labeled_lots", "top_type", "top_share")}
            | {t: r[t] for t in TYPES} for r in keep]


# ---------------------------------------------------------------------------
# 저장과 보고서
# ---------------------------------------------------------------------------
def write_csv(name, rows):
    path = OUT_DIR / name
    if not rows:
        path.write_text("(해당 없음)\n", encoding="utf-8")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def pct(x):
    return "" if x == "" or x is None else f"{x:.1%}"


def md_table(rows, cols, heads):
    lines = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
    for r in rows:
        cells = []
        for c in cols:
            v = r[c]
            if c in ("top_share", "label_rate"):
                v = pct(v)
            elif isinstance(v, int) and not isinstance(v, bool):
                v = f"{v:,}"
            cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return lines


PROFILE_COLS = ["size", "n_total", "n_labeled", "label_rate", "n_labeled_lots", "top_type", "top_share"] + TYPES
PROFILE_HEADS = ["크기", "전체", "라벨 있음", "라벨률", "lot 수", "최다 유형", "몰림"] + TYPES


def report_sections(t):
    big, pbig = t["big"], t["pair_big"]
    dom_sizes = {r["size"]: r for r in t["dom"]}
    dom_big = [r for r in t["dom"] if r["n_labeled"] >= MIN_LABELED]
    n_same = sum(r["same_dieSize"] for r in t["die"])
    lines = [
        "# 11 원본 맵 크기 프로필 (스크립트 자동 생성, 모델 학습 없음)", "",
        f"- 원본 {t['n_rows']:,}행, 서로 다른 크기 {len(t['sizes']):,}가지 "
        f"(라벨 있는 맵이 1장 이상인 크기 {sum(r['n_labeled'] > 0 for r in t['sizes']):,}가지)",
        f"- 라벨 있는 맵 {sum(r['n_labeled'] for r in t['sizes']):,}장",
        "- 몰림 = 라벨 있는 맵 중 가장 많은 유형의 비율 (none 포함). lot 수 = 라벨 있는 맵이 든 lot 수", "",
        f"## 1. 라벨 {MIN_LABELED:,}장 이상인 크기 ({len(big)}가지, 전체는 11_size_profile_all.csv)", "",
        *md_table(big, PROFILE_COLS, PROFILE_HEADS), "",
        f"## 2. 가로세로를 바꾼 쌍으로 묶은 기준 (라벨 {MIN_LABELED:,}장 이상 {len(pbig)}개 그룹)", "",
        f"- 두 방향이 모두 있는 쌍 {len(t['die'])}개, 그중 dieSize 값 집합이 같은 쌍 {n_same}개 "
        "(11_pair_diesize_check.csv)", "",
        *md_table(pbig, ["size", "kind"] + PROFILE_COLS[1:], ["크기 그룹", "종류"] + PROFILE_HEADS[1:]), "",
        "### 쌍별 dieSize (값(장수), 라벨 많은 순)", "",
        *md_table(t["die"][:30], ["size_a", "size_b", "n_labeled_a", "n_labeled_b", "dieSize_a", "dieSize_b",
                                  "same_dieSize"],
                  ["크기 A", "크기 B", "A 라벨", "B 라벨", "A dieSize", "B dieSize", "같음"]), "",
        f"## 3. 몰림 {DOMINANT_CUT:.0%} 이상인 크기의 lot 분포", "",
        f"- 해당 크기 {len(dom_sizes)}가지 (라벨 {MIN_LABELED:,}장 이상은 "
        f"{len({r['size'] for r in dom_big})}가지). 아래 표는 라벨 {MIN_LABELED:,}장 이상만, "
        "전체는 11_dominant90_lots.csv", "",
        *md_table(dom_big, ["size", "n_labeled", "top_type", "top_share", "n_top_type", "n_lots_top_type",
                            "n_lots_tied_with_rank5", "lot_rank", "lotName", "n_in_lot"],
                  ["크기", "라벨 있음", "유형", "몰림", "그 유형 장수", "그 유형 lot 수", "5위 동점 lot 수",
                   "순위", "lot", "장수"]), "",
        "- '5위 동점 lot 수'가 1보다 크면 상위 5개는 같은 장수 lot 중 이름순으로 고른 것이에요.", "",
        "## 4. waferIndex별 유형 분포 (라벨 있는 맵, 장수)", "",
        *md_table(t["wi"], ["waferIndex", "n_labeled"] + TYPES, ["waferIndex", "라벨 있음"] + TYPES), "",
        f"## 5. 크기 안 분류 실험 후보 (라벨 {MIN_LABELED:,}장 이상, 몰림 {CANDIDATE_CUT:.0%} 이하)", "",
        f"- {len(t['cand'])}가지", "",
        *md_table(t["cand"], ["size", "n_labeled", "n_labeled_lots", "top_type", "top_share"] + TYPES,
                  ["크기", "라벨 있음", "lot 수", "최다 유형", "몰림"] + TYPES),
    ]
    return lines


def check(t, sizes, wafer_index):
    n_lab = sum(a.labeled for a in sizes.values())
    if sum(a.total for a in sizes.values()) != t["n_rows"]:
        raise SystemExit("크기별 전체 합이 행 수와 다름")
    if sum(r["n_labeled"] for r in t["pairs"]) != n_lab or sum(r["n_total"] for r in t["pairs"]) != t["n_rows"]:
        raise SystemExit("쌍 표 합계가 크기 표와 다름")
    if sum(sum(c.values()) for c in wafer_index.values()) != n_lab:
        raise SystemExit("waferIndex 표 합계가 라벨 수와 다름")
    bad = [wi for wi in wafer_index if not 1 <= wi <= 25]
    if bad:
        raise SystemExit(f"waferIndex 1~25 밖 값: {bad}")


def main():
    cols = read_original()
    sizes, wafer_index, n_rows = aggregate(cols)
    del cols
    groups = pair_groups(sizes)
    t = {"n_rows": n_rows, "sizes": size_rows(sizes), "pairs": pair_rows(sizes, groups),
         "die": pair_die_rows(sizes, groups), "dom": dominant_lot_rows(sizes),
         "wi": wafer_index_rows(wafer_index)}
    t["big"] = [r for r in t["sizes"] if r["n_labeled"] >= MIN_LABELED]
    t["pair_big"] = [r for r in t["pairs"] if r["n_labeled"] >= MIN_LABELED]
    t["cand"] = candidate_rows(t["sizes"])
    check(t, sizes, wafer_index)
    OUT_DIR.mkdir(exist_ok=True)
    for name, key in [("11_size_profile_all.csv", "sizes"), ("11_size_profile_1000plus.csv", "big"),
                      ("11_pair_profile_all.csv", "pairs"), ("11_pair_profile_1000plus.csv", "pair_big"),
                      ("11_pair_diesize_check.csv", "die"), ("11_dominant90_lots.csv", "dom"),
                      ("11_waferindex_types.csv", "wi"), ("11_candidates.csv", "cand")]:
        write_csv(name, t[key])
    (OUT_DIR / "11_report.md").write_text("\n".join(report_sections(t)) + "\n", encoding="utf-8")
    print(f"완료: 크기 {len(t['sizes'])}가지, 1,000장 이상 {len(t['big'])}가지, 쌍 {len(t['die'])}개, "
          f"몰림90% 크기 {len({r['size'] for r in t['dom']})}가지, 후보 {len(t['cand'])}가지")


if __name__ == "__main__":
    main()

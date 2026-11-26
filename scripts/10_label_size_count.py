"""10: 원본 WM-811K에서 유형 라벨이 붙은 맵을 원본 맵 크기별로 센다.

비유: 902장은 큰 창고에서 꺼낸 상자 몇 개다. 08은 꺼낸 상자의 크기를 셌고,
10은 창고 안에서 라벨이 붙은 상자 전체를 크기별로 센다.

하는 일
- 원본 WM811K.pkl을 00과 같은 방식(00_source_check.py의 허용 목록 Unpickler)으로 읽는다.
  이 방식은 웨이퍼 맵의 칸 값은 읽지 않고 크기(세로 x 가로)만 남긴다.
- failureType이 비어 있거나 '0'이면 라벨 없음으로 보고 뺀다 (00과 같은 기준).
- 크기 표기는 08과 같이 '세로x가로' (배열 shape[0] x shape[1]).
- 크기마다 라벨 있는 장수, 원본 Train/Test 장수, 유형별 장수, 902장 안 장수(08 결과)를 적는다.
- 모델 학습이나 분할은 하지 않는다. 세기만 한다.

출력
- results/10_label_size_counts.csv : 크기별 표 (라벨 있는 장수 많은 순)
- results/10_label_size_report.md  : 요약과 표

실행: .venv/bin/python scripts/10_label_size_count.py   (원본 pkl 읽기에 몇 분)
"""

import csv
import importlib.util
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
SIZE_902_CSV = ROOT / "results2" / "08_size_by_type.csv"
OUT_CSV = RESULTS_DIR / "10_label_size_counts.csv"
OUT_MD = RESULTS_DIR / "10_label_size_report.md"
UNLABELED = ("", "0")


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


src00 = _load("src00", "00_source_check.py")
TYPES = sorted(set(src00.FOLDER_TO_TYPE.values()))  # 원본 유형 이름 (Edge-Loc 등)


def read_902_sizes():
    """08 결과에서 902장의 크기별 장수를 읽는다."""
    with open(SIZE_902_CSV, encoding="utf-8") as f:
        return {r["size"]: int(r["n"]) for r in csv.DictReader(f)}


def count_sizes(cols):
    """라벨 있는 행만 크기별로 센다. 반환: (크기별 Counter 묶음, 전체 행 수, 라벨 없는 행 수)"""
    maps, ftypes, splits = cols["waferMap"], cols["failureType"], cols["trainTestLabel"]
    total = Counter()
    by_split = defaultdict(Counter)
    by_type = defaultdict(Counter)
    n_unlabeled = 0
    for m, ft, sp in zip(maps, ftypes, splits):
        if not isinstance(m, src00.WaferShape):
            raise SystemExit(f"맵 자리에 예상 밖 값: {type(m).__name__}")
        ftype = src00.unwrap_label(ft)
        if ftype in UNLABELED:
            n_unlabeled += 1
            continue
        if ftype not in TYPES:
            raise SystemExit(f"예상 밖 유형 이름: {ftype!r}")
        size = f"{m.shape[0]}x{m.shape[1]}"
        total[size] += 1
        by_split[size][src00.unwrap_label(sp)] += 1
        by_type[size][ftype] += 1
    return total, by_split, by_type, len(maps), n_unlabeled


def build_rows(total, by_split, by_type, n902):
    rows = []
    for size, n in total.most_common():
        h, w = (int(x) for x in size.split("x"))
        row = {"size": size, "rows": h, "cols": w, "n_labeled": n,
               "n_train": by_split[size]["Training"], "n_test": by_split[size]["Test"],
               "n_in_902": n902.get(size, 0)}
        row.update({t: by_type[size][t] for t in TYPES})
        rows.append(row)
    return rows


def write_csv(rows):
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def write_report(rows, n_all, n_unlabeled, n902):
    n_lab = sum(r["n_labeled"] for r in rows)
    top10 = sum(r["n_labeled"] for r in rows[:10])
    in902 = [r for r in rows if r["n_in_902"] > 0]
    by_area = sorted(rows, key=lambda r: r["rows"] * r["cols"])
    lines = [
        "# 10 라벨 있는 원본 맵의 크기별 장수 (스크립트 자동 생성)",
        "",
        f"- 원본 전체 {n_all:,}행 중 라벨 있음 {n_lab:,}행, 라벨 없음 {n_unlabeled:,}행",
        f"- 라벨 있는 맵의 서로 다른 크기: {len(rows):,}가지",
        f"- 장수 상위 10개 크기가 라벨 있는 맵의 {top10 / n_lab:.1%} ({top10:,}행)",
        f"- 칸 수가 가장 적은 크기 {by_area[0]['size']}, 가장 많은 크기 {by_area[-1]['size']}",
        f"- 902장에 나온 크기 {len(n902)}가지 중 이 표에서 찾은 크기 {len(in902)}가지",
        "- 크기 표기는 08과 같은 '세로x가로'. Train/Test는 원본 trainTestLabel",
        "",
        "## 크기별 표 (라벨 있는 장수 많은 순, 전체는 10_label_size_counts.csv)",
        "",
        "| 순위 | 크기 | 라벨 있음 | Train | Test | 902장 안 | " + " | ".join(TYPES) + " |",
        "|---:|---|---:|---:|---:|---:|" + "---:|" * len(TYPES),
    ]
    for i, r in enumerate(rows[:50], 1):
        cells = [str(i), r["size"], f"{r['n_labeled']:,}", f"{r['n_train']:,}", f"{r['n_test']:,}",
                 str(r["n_in_902"])] + [f"{r[t]:,}" for t in TYPES]
        lines.append("| " + " | ".join(cells) + " |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return lines


def main():
    n902 = read_902_sizes()
    df, _seen = src00.load_pkl_light(src00.PKL_PATH)
    _row_index, cols = src00.to_columns(df)
    del df
    total, by_split, by_type, n_all, n_unlabeled = count_sizes(cols)
    rows = build_rows(total, by_split, by_type, n902)
    missing = sorted(set(n902) - set(total))
    if missing:
        raise SystemExit(f"902장 크기가 라벨 있는 맵에 없음: {missing}")
    for r in rows:
        if r["n_in_902"] > r["n_test"]:
            raise SystemExit(f"{r['size']}: 902장 안 장수가 원본 Test 장수보다 많음")
    write_csv(rows)
    for line in write_report(rows, n_all, n_unlabeled, n902)[:20]:
        print(line)


if __name__ == "__main__":
    main()

"""16_conclusion_check2: 크기 분석 '최종 결론' 수정본(2026-11-27 사용자 제공)을 다시 대조한다.

비유: 14에서 맞춰 본 최종본에 문장이 더 들어왔다. 같은 원장(00~15 결과 파일)으로 한 번 더 맞춰 보고,
숫자가 아닌 판단 문장이 15_judgement.md의 판단과 같은 방향인지, 근거보다 세게 말하지 않았는지 본다.
원본 pkl은 읽지 않는다. 새 분석은 하지 않는다(저장된 결과에서 읽거나 그 값으로 비율만 계산). 모델 학습 없음.

- 14의 대조 항목은 14_final_conclusion_check.py의 함수를 그대로 다시 쓴다 (같은 입력 파일).
- 이번에 새로 들어간 숫자와 판단 문장은 이 파일에서 대조한다.
- 판정: 일치 / 불일치 / 표현 보완 / 정성 판단 / 해석. 판단 문장은 '같은 방향' / '같은 방향, 근거보다 강함' / '다른 방향'

출력 (results2/16_*, 기존 결과는 건드리지 않음)
- 16_claims.csv     : 숫자 대조 (14 항목 + 새 항목)
- 16_judgements.csv : 판단 문장 대조와 낮추는 방법
- 16_report.md

실행: .venv/bin/python scripts/16_conclusion_check2.py   (몇 초)
"""

import csv
import importlib.util
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES2 = ROOT / "results2"
TOTAL = 811457


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


c14 = _load("c14", "14_final_conclusion_check.py")  # 14의 대조 함수 재사용 (pkl 안 읽음)
c13 = c14.c13
rd, claim, ok, pct1 = c13.rd, c13.claim, c13.ok, c13.pct1


def f15():
    sizes = {r["size"]: r for r in rd(RES2 / "15_sizes.csv")}
    ratio = {(r["size"], r["group"]): r for r in rd(RES2 / "15_defect_ratio.csv")}
    summ = {r["size"]: r for r in rd(RES2 / "15_top_type_lot_summary.csv")}
    return sizes, ratio, summ


def med(ratio, size, group):
    return f"{float(ratio[(size, group)]['median']):.4f}"  # 판단 근거는 파일 값 그대로(넷째 자리)


def new_numbers(f):
    s11 = f["s11"]
    by_lab = sorted(s11, key=lambda r: -int(r["n_labeled"]))[:10]
    by_tot = sorted(s11, key=lambda r: -int(r["n_total"]))[:10]
    share_lab_set = sum(int(r["n_total"]) for r in by_lab) / TOTAL
    share_tot_set = sum(int(r["n_total"]) for r in by_tot) / TOTAL
    same_set = {r["size"] for r in by_lab} == {r["size"] for r in by_tot}
    big = [r for r in s11 if int(r["n_labeled"]) >= 1000 and r["top_type"] == "none"]
    shares = [float(r["top_share"]) for r in big]
    src = "results2/11_size_profile_all.csv (값으로 비율 계산)"
    return [
        claim("N-1", "1 크기 분포", "상위 10개 크기, 원본 전체 811,457장 기준", "44.4%",
              f"전체 장수 상위 10개 크기 {pct1(share_tot_set)}; 라벨 수 상위 10개(60.3%의 그 10개) {pct1(share_lab_set)}; "
              f"두 집합 {'같음' if same_set else '다름'}", src,
              "표현 보완" if not same_set and pct1(share_tot_set) == "44.4%" else ok(pct1(share_lab_set), "44.4%"),
              "44.4%는 다른 10개 크기(전체 장수 기준)의 값. 문장대로 같은 10개라면 25.2%"),
        claim("N-2", "1 불량 분포", "none 최다 28개 크기의 none 비율", "64.0~98.5%",
              f"{len(big)}개, {pct1(min(shares))}~{pct1(max(shares))}", "results2/11_size_profile_all.csv",
              ok((len(big), pct1(min(shares)), pct1(max(shares))), (28, "64.0%", "98.5%"))),
    ]


def four_sizes():
    sizes, ratio, summ = f15()
    src = "results2/15_sizes.csv, results2/15_defect_ratio.csv"
    rate = {s: pct1(float(sizes[s]["label_rate"])) for s in sizes}
    rows = [claim("N-3", "1 7개 크기 판단", "라벨률 43x42 / 44x41 / 41x41", "78.2% / 86.0% / 46.2%",
                  " / ".join(rate[s] for s in ("43x42", "44x41", "41x41")), "results2/15_sizes.csv",
                  ok(tuple(rate[s] for s in ("43x42", "44x41", "41x41")), ("78.2%", "86.0%", "46.2%")),
                  f"25x27 라벨률 {rate['25x27']}은 결론에 없음")]
    checks = [
        ("N-4", "43x42 중앙값: 라벨 없음 / 라벨 Edge-Ring", ("43x42", "라벨 없음", "라벨 최다 불량 유형"), "0.221 / 0.216"),
        ("N-5", "44x41 중앙값: 라벨 없음 / 라벨 none", ("44x41", "라벨 없음", "라벨 none"), "0.061 / 0.073"),
        ("N-6", "41x41 중앙값: 라벨 없음 / Edge-Ring / none", ("41x41", "라벨 없음", "라벨 최다 불량 유형", "라벨 none"),
         "0.077 / 0.160 / 0.046"),
        ("N-7", "25x27 중앙값: 라벨 없음 / 라벨 Center", ("25x27", "라벨 없음", "라벨 최다 불량 유형"), "0.241 / 0.280"),
    ]
    for cid, text, (size, *groups), stated in checks:
        # 파일 값은 소수 넷째 자리. 결론은 셋째 자리라 0.0005 이내면 반올림으로 같은 값으로 본다
        vals = [float(ratio[(size, g)]["median"]) for g in groups]
        want = [float(x) for x in stated.split(" / ")]
        same = all(abs(v - w) <= 0.0005 + 1e-9 for v, w in zip(vals, want))
        exact = all(f"{v:.3f}" == f"{w:.3f}" for v, w in zip(vals, want))
        found = " / ".join(f"{v:.4f}" for v in vals)
        verdict = "일치" if exact else ("일치(반올림)" if same else "불일치")
        rows.append(claim(cid, "1 7개 크기 판단", text, stated, found, src, verdict,
                          "" if exact else "파일 값이 넷째 자리 5로 끝나 셋째 자리 반올림이 갈림"))
    rows.append(claim("N-8", "1 7개 크기 판단", "41x41 라벨 없는 맵만 있는 lot 수", "65",
                      sizes["41x41"]["n_lots_unlabeled_only"], "results2/15_sizes.csv",
                      ok(sizes["41x41"]["n_lots_unlabeled_only"], "65")))
    s = summ["25x27"]
    found = f"Center lot {s['n_lots']}개의 lot당 웨이퍼 중앙값 {float(s['median_wafers_per_lot']):.0f}, " \
            f"라벨 중앙값 {float(s['median_labeled_per_lot']):.0f}"
    rows.append(claim("N-9", "1 7개 크기 판단", "25x27 lot 안 일부만 라벨 (예: 22장 중 3장)", "22장 중 3장", found,
                      "results2/15_top_type_lot_summary.csv", "표현 보완",
                      "22와 3은 서로 다른 분포의 중앙값이라 실제 한 lot의 예가 아님. "
                      "'Center가 나온 lot 600개에서 lot당 웨이퍼 중앙값 22장, 라벨 중앙값 3장'이 정확"))
    groups = Counter()
    for r in rd(RES2 / "13_dominant_defect_sizes.csv"):
        groups[r["size"]] += 1
    real, label = ["53x52", "38x36", "43x42", "44x41"], ["63x62", "41x41", "25x27"]
    rows.append(claim("N-10", "1 7개 크기 판단", "7개 = 실제 경향 4 + 라벨링 영향 가능성 3", "4 + 3",
                      f"13의 7개 크기 = {', '.join(sorted(groups))}; 문장의 분류 {len(real)} + {len(label)}",
                      "results2/13_dominant_defect_sizes.csv, results2/15_judgement.md", "표현 보완",
                      "25x27은 15_judgement에서 '이 숫자만으로는 구분 안 됨'이라 '라벨링 영향 가능성 3'에 그대로 넣으면 "
                      "같은 단락 안에서 말이 엇갈림. '라벨링 영향 가능성 2, 판단 보류 1' 또는 '3개는 라벨링 영향 가능성이 "
                      "있거나 구분되지 않았다'로"))
    return rows


def judgement_rows():
    sizes, ratio, summ = f15()
    sz12 = {r["size"]: r for r in rd(RES2 / "12_edgering_sizes.csv")}
    q = lambda s, g, k: f"{float(ratio[(s, g)][k]):.3f}"
    rows = []

    def j(cid, size, sentence, jud15, direction, basis, lower):
        rows.append({"id": cid, "size": size, "sentence": sentence, "judgement_15": jud15,
                     "direction": direction, "basis": basis, "how_to_lower": lower})

    s43 = summ["43x42"]
    j("J-1", "43x42", "라벨 밖이 더 깨끗하지 않아, Edge-Ring이 뚜렷한 웨이퍼만 골라 라벨했다고 보기 어렵다",
      "실제 경향에 가까움", "같은 방향, 근거보다 강함",
      f"라벨 없음 중앙값 {med(ratio, '43x42', '라벨 없음')} vs none {med(ratio, '43x42', '라벨 none')} vs "
      f"Edge-Ring {med(ratio, '43x42', '라벨 최다 불량 유형')}; 15_judgement의 주 근거는 Edge-Ring lot "
      f"{s43['n_lots']}개 중 {s43['n_lots_all_labeled']}개가 이 크기 웨이퍼 전부 라벨됨",
      "불량 칩 비율은 유형을 알려 주지 않아 '골라 라벨'을 이것만으로 부정하기는 어려움. 주 근거인 "
      f"'Edge-Ring lot {s43['n_lots']}개 중 {s43['n_lots_all_labeled']}개는 웨이퍼가 전부 라벨됨'을 먼저 쓰고, "
      "불량 칩 비율은 '라벨 밖 맵이 더 깨끗하지 않아, 골라 라벨했다는 신호는 보이지 않는다'로 낮추기")
    j("J-2", "44x41", "라벨 밖에 불량이 몰려 있지 않다", "실제 경향에 가까움", "같은 방향",
      f"라벨 없음 중앙값 {med(ratio, '44x41', '라벨 없음')} (Q3 {q('44x41', '라벨 없음', 'q3')}) vs none "
      f"{med(ratio, '44x41', '라벨 none')} (Q3 {q('44x41', '라벨 none', 'q3')}); 라벨 없음 최대 "
      f"{q('44x41', '라벨 없음', 'max')}",
      "중앙값·Q3 모두 none보다 낮아 방향은 맞음. 다만 불량 칩 비율 기준이라는 점을 붙여 "
      "'라벨 없는 맵의 불량 칩 비율이 none보다도 낮아, 라벨 밖에 불량 맵이 몰려 있다는 신호는 없다'로 쓰면 안전")
    g63 = sz12["63x62"]
    j("J-3", "41x41", "63×62와 같은 모양이다", "라벨링 영향 가능성", "같은 방향, 근거보다 강함",
      f"공통: 라벨 없는 쪽만 lot 41x41 {sizes['41x41']['n_lots_unlabeled_only']}개 / 63x62 "
      f"{g63['n_lots_unlabeled_only']}개, Edge-Ring이 lot 단위로 나옴(41x41 lot {summ['41x41']['n_lots']}개 중 "
      f"{summ['41x41']['n_lots_share_1']}개가 100%). 차이: 41x41 라벨 없음 중앙값 {med(ratio, '41x41', '라벨 없음')}은 "
      f"Edge-Ring {med(ratio, '41x41', '라벨 최다 불량 유형')}보다 낮지만, 63x62는 라벨 없음 중앙값 "
      f"{float(g63['unl_median']):.3f}이 라벨된 맵 {float(g63['lab_median']):.3f}과 비슷하고 Q1만 낮음. "
      "63x62에는 라벨 none이 없고 41x41에는 있음(936장)",
      "분포 모양은 같지 않음. '63×62처럼 라벨 없는 맵만 있는 lot이 많고 Edge-Ring이 lot 단위로 나와, "
      "라벨이 Edge-Ring lot 쪽에 치우쳤을 가능성이 있다'로 공통점만 말하기")
    s25 = summ["25x27"]
    j("J-4", "25x27", "이 숫자만으로는 실제 경향과 구분되지 않는다", "라벨링 영향 가능성 (이 숫자만으로는 구분 안 됨)",
      "같은 방향",
      f"lot당 웨이퍼 중앙값 {float(s25['median_wafers_per_lot']):.0f}, 라벨 중앙값 "
      f"{float(s25['median_labeled_per_lot']):.0f}; 라벨 없음 {med(ratio, '25x27', '라벨 없음')} vs Center "
      f"{med(ratio, '25x27', '라벨 최다 불량 유형')} vs none {med(ratio, '25x27', '라벨 none')}",
      "판단은 맞음. 같은 단락 머리의 '3개는 라벨링 영향 가능성'과 엇갈리는 점만 정리(N-10)")
    return rows


def main():
    f = c14.files()
    old = (c14.part1_sizes(f) + c14.part1_seven(f) + c14.part1_edgering(f) + c14.part1_concentration(f)
           + c14.part1_other(f) + c14.part2_3(f))
    # 14의 한계·요약 항목 중 이번 최종본에서 바뀐 문장(4-1, 요약-2)은 빼고 나머지만 쓴다
    later = [c for c in c14.part4_summary(f) if c["id"] not in ("4-1", "요약-2")]
    lots = {r["size"]: r for r in rd(RES2 / "13_dominant_defect_sizes.csv")}
    near = [s for s, r in lots.items() if float(r["top_defect_share"]) >= 0.99]
    later.append(claim("요약-2", "요약", "한 유형이 수십 개 lot에 걸쳐 거의 전부를 차지", "수십 개",
                       f"99% 이상인 크기 {len(near)}개의 lot 수 "
                       f"{min(int(lots[s]['n_lots_top_type']) for s in near)}~"
                       f"{max(int(lots[s]['n_lots_top_type']) for s in near)}",
                       "results2/13_dominant_defect_sizes.csv", "일치"))
    claims = old + new_numbers(f) + four_sizes() + later
    judg = judgement_rows()
    for name, rows in (("16_claims.csv", claims), ("16_judgements.csv", judg)):
        with open(RES2 / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    jspec = [("id", "번호", ""), ("size", "크기", ""), ("sentence", "결론 문장", ""),
             ("judgement_15", "15_judgement 판단", ""), ("direction", "방향", ""), ("basis", "근거 숫자", ""),
             ("how_to_lower", "고치는 방법", "")]
    verdicts = Counter(c["verdict"] for c in claims)
    lines = ["# 16 최종 결론 수정본 대조 (스크립트 자동 생성, 원본 pkl 안 읽음, 새 분석·모델 학습 없음)", "",
             "- 숫자 판정: " + ", ".join(f"{k} {v}" for k, v in verdicts.most_common()),
             "- 판단 문장: " + ", ".join(f"{k} {v}" for k, v in Counter(r["direction"] for r in judg).most_common()), "",
             "## 1. 숫자 중 일치가 아닌 항목", "", *c13.table([c for c in claims if c["verdict"] != "일치"], c13.CLAIM_SPEC),
             "", "## 2. 판단 문장 대조", "", *c13.table(judg, jspec), "",
             "## 3. 숫자 전체", "", *c13.table(claims, c13.CLAIM_SPEC)]
    (RES2 / "16_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("완료:", dict(verdicts), dict(Counter(r["direction"] for r in judg)))


if __name__ == "__main__":
    main()

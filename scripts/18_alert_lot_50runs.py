"""18: 6-1(알림 카드 집계)과 6-2(lot 몰림 탐지)를 50회(lot 5-fold × RF random_state 0~9)로 반복한다.

비유: 시험 한 번 점수(05·06의 1회 결과)만으로는 실력인지 운인지 모른다. 같은 방식으로 문제지를 바꿔
(fold 5개) 채점자도 바꿔 가며(random_state 10개) 50번 본 뒤, 첫 시험 점수가 그 50번 중 어디쯤인지 본다.

분할과 모델 (04와 같음, 01~17 결과 파일은 읽기만 하고 바꾸지 않음)
- lot 분할: StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42), 그룹 = lotName
- 한 번(run) = (fold k, random_state s). fold k = 새 웨이퍼, 나머지 4개 fold = 과거 데이터
- 과거 데이터로만 템플릿을 만들고, B 특징 [면적 비율, 덩어리 개수, 최대 덩어리 비율, min(신장도, 50), 상관계수 8개]
  으로 RandomForest(n_estimators=300, max_depth=8, min_samples_leaf=2, random_state=s)를 학습
- 05의 1회 결과는 fold 0 + random_state 42 이다. 42는 0~9에 들어 있지 않으므로 50회와 따로 한 번 더 돌려
  05·06 결과(예측 185장, 93.9%, 77.3%, 9개 중 7개)를 그대로 재현하는지 확인한다. 다르면 멈춘다.

판정 규칙 (05·06 그대로, 바꾸지 않음)
- 6-1: RF 1위 확률 < 0.5 이면 "사람 확인 필요", 그 외는 "자동 판정"
- 6-2: 한 lot 안에서 none이 아닌 같은 유형이 3장 이상이면 몰린 lot (K = 3).
  사람 확인 필요 웨이퍼도 예측 유형 그대로 센다. 실제(정답)로 판정한 것과 예측으로 판정한 것을 lot 단위로 비교

집계 (run 하나마다 계산 → 50개 값의 평균 ± 표준편차(ddof=1))
- 6-1: 자동 판정 비율, 자동 판정분 정확도, 사람 확인 필요분 정확도, 전체 정확도, near full 재현율
- 6-2: 실제로 몰린 lot 수, 검출(둘 다), 놓침(실제만), 잘못 표시(예측만), 검출률 = 검출 / 실제로 몰린 lot 수
  실제로 몰린 lot 수는 정답만으로 정해지므로 fold에만 달라지고 random_state와는 상관없다.
- 1회 결과의 위치: 50개 중 그 값보다 작은 run 수, 같은 run 수, 큰 run 수, 최솟값·최댓값

출력: results2/18_*  (최근 크기 분석 11~17과 같은 폴더)
실행: .venv/bin/python scripts/18_alert_lot_50runs.py
"""

import csv
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results2"
PREFIX = "18_"
ALERT05_CSV = ROOT / "results" / "05_alert_all.csv"
LOT06_CSV = ROOT / "results" / "06_lot_summary.csv"

RF_SEEDS = list(range(10))
ORIG = dict(fold=0, seed=42)  # 05·06의 1회 결과
REVIEW_PROB = 0.5
K = 3


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lot04 = _load("lot04", "04_lot_split.py")
aug = lot04.aug     # 03b
rf03 = aug.rf03     # 03
b = aug.b           # 01


# ---------------- 준비 ----------------

def load_data():
    paths, labels, images = b.load_dataset()
    pc = b.classify_pixels(images)
    masks = (pc == b.DEFECT).astype(np.float64)
    ratios, _ = b.defect_ratio(pc)
    files = np.array([f"{p.parent.name}/{p.name}" for p in paths])
    lots = lot04.load_lots(list(files))
    shape = aug.shape_matrix_aug(masks)  # 마스크만으로 계산 → 한 번만
    splitter = StratifiedGroupKFold(n_splits=lot04.N_SPLITS, shuffle=True, random_state=lot04.CV_RANDOM_STATE)
    folds = list(splitter.split(np.zeros(len(labels)), labels, lots))
    for k, (tr, te) in enumerate(folds):
        if set(lots[tr]) & set(lots[te]):
            raise RuntimeError(f"fold {k}에서 과거 데이터와 새 웨이퍼가 lot을 공유해요")
    check_folds_match_04(folds, labels)
    return dict(labels=labels, masks=masks, ratios=ratios, files=files, lots=lots, shape=shape, folds=folds)


def check_folds_match_04(folds, labels):
    """04_lot_split_folds.csv의 lot 분할 fold 크기·유형 장수와 같은지 확인 (04와 같은 분할인지)."""
    with open(ROOT / "results" / "04_lot_split_folds.csv", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == "lot"]
    for r, (tr, te) in zip(rows, folds):
        if int(r["n_test"]) != len(te) or int(r["n_train"]) != len(tr):
            raise RuntimeError(f"04 fold {r['fold']}와 크기가 달라요")
        for c in sorted(set(labels)):
            if int(r[f"test_{c}"]) != int((labels[te] == c).sum()):
                raise RuntimeError(f"04 fold {r['fold']}의 {c} 장수가 달라요")


def predict_fold(d, k, seed):
    """fold k를 새 웨이퍼로, random_state seed로 B 모델을 학습해 예측과 1위 확률을 돌려준다."""
    past, new = d["folds"][k]
    templates = b.build_templates(d["masks"][past], d["labels"][past])
    corr, _, _ = rf03.corr_features(d["masks"], templates)
    X = np.column_stack([d["ratios"], d["shape"], corr])  # 03b 8월 순서 (05와 같음)
    model = RandomForestClassifier(**lot04.RF_BASE, random_state=seed).fit(X[past], d["labels"][past])
    proba = model.predict_proba(X[new])
    top = np.argmax(proba, axis=1)  # 동점이면 앞 클래스 (05의 stable argsort 첫 번째와 같음)
    return new, model.classes_[top], proba[np.arange(len(new)), top]


# ---------------- 6-1, 6-2 계산 ----------------

def alert_metrics(y_true, y_pred, prob1):
    review = prob1 < REVIEW_PROB
    auto = ~review
    nf = y_true == b.NEAR_FULL
    return {
        "n_new": int(len(y_true)), "n_auto": int(auto.sum()), "n_review": int(review.sum()),
        "auto_ratio": float(auto.mean()),
        "auto_acc": float(np.mean(y_pred[auto] == y_true[auto])) if auto.any() else float("nan"),
        "review_acc": float(np.mean(y_pred[review] == y_true[review])) if review.any() else float("nan"),
        "overall_acc": float(np.mean(y_pred == y_true)),
        "nearfull_recall": float(np.mean(y_pred[nf] == b.NEAR_FULL)) if nf.any() else float("nan"),
        "n_correct": int((y_pred == y_true).sum()), "n_auto_correct": int((y_pred[auto] == y_true[auto]).sum()),
    }


def clustered_lots(lots, types):
    """none이 아닌 같은 유형이 K장 이상인 lot 집합."""
    by_lot = defaultdict(Counter)
    for l, t in zip(lots, types):
        if t != b.NONE:
            by_lot[l][t] += 1
    return {l for l, c in by_lot.items() if max(c.values()) >= K}


def lot_metrics(lots, y_true, y_pred):
    T, P = clustered_lots(lots, y_true), clustered_lots(lots, y_pred)
    hit, miss, false = T & P, T - P, P - T
    return {"n_true_clustered": len(T), "n_pred_clustered": len(P),
            "n_hit": len(hit), "n_miss": len(miss), "n_false": len(false),
            "detect_rate": len(hit) / len(T) if T else float("nan"),
            "hit_lots": " ".join(sorted(hit)), "miss_lots": " ".join(sorted(miss)),
            "false_lots": " ".join(sorted(false))}


def one_run(d, k, seed):
    new, pred, prob1 = predict_fold(d, k, seed)
    y_true, lots = d["labels"][new], d["lots"][new]
    return {"fold": k, "seed": seed, "n_new_lots": int(len(set(lots))),
            **alert_metrics(y_true, pred, prob1), **lot_metrics(lots, y_true, pred)}, new, pred, prob1


# ---------------- 1회 결과 재현 확인 ----------------

def check_original(d):
    """fold 0 + random_state 42가 05의 예측 185장과 06의 판정을 그대로 재현하는지 확인."""
    row, new, pred, prob1 = one_run(d, ORIG["fold"], ORIG["seed"])
    with open(ALERT05_CSV, encoding="utf-8") as f:
        a05 = {r["file"]: r for r in csv.DictReader(f)}
    files = d["files"][new]
    if set(files) != set(a05):
        raise RuntimeError("fold 0 파일 목록이 05 결과표와 달라요")
    diff = [f for f, p in zip(files, pred) if a05[f]["pred_type"] != p]
    if diff:
        raise RuntimeError(f"05 예측과 다른 웨이퍼 {len(diff)}장: {diff[:5]}")
    review18 = {f for f, p in zip(files, prob1) if p < REVIEW_PROB}
    review05 = {f for f, r in a05.items() if r["needs_review"] == "1"}
    if review18 != review05:
        raise RuntimeError(f"사람 확인 필요 웨이퍼가 05와 달라요: 18에만 {len(review18 - review05)}장, "
                           f"05에만 {len(review05 - review18)}장")
    with open(LOT06_CSV, encoding="utf-8") as f:
        r06 = list(csv.DictReader(f))
    T06 = {r["lotName"] for r in r06 if r["repeat_true_k3"]}
    P06 = {r["lotName"] for r in r06 if r["repeat_pred_k3"]}
    if (T06 & P06, T06 - P06, P06 - T06) != tuple(set(row[x].split()) for x in ("hit_lots", "miss_lots", "false_lots")):
        raise RuntimeError("06 K=3 판정(검출·놓침·잘못 표시 lot)과 달라요")
    return row


# ---------------- 집계 ----------------

METRICS_61 = [("auto_ratio", "자동 판정 비율"), ("auto_acc", "자동 판정분 정확도"),
              ("review_acc", "사람 확인 필요분 정확도"), ("overall_acc", "전체 정확도"),
              ("nearfull_recall", "near full 재현율")]
METRICS_62 = [("n_true_clustered", "실제로 몰린 lot 수"), ("n_hit", "검출"), ("n_miss", "놓침"),
              ("n_false", "잘못 표시"), ("detect_rate", "검출률")]
PCT = {"auto_ratio", "auto_acc", "review_acc", "overall_acc", "nearfull_recall", "detect_rate"}


def describe(vals, orig):
    v = np.array(vals, dtype=float)
    nan = int(np.isnan(v).sum())
    v = v[~np.isnan(v)]
    return {"n": int(len(v)), "n_nan": nan, "mean": float(v.mean()), "std": float(v.std(ddof=1)),
            "min": float(v.min()), "q1": float(np.percentile(v, 25)), "median": float(np.median(v)),
            "q3": float(np.percentile(v, 75)), "max": float(v.max()),
            "orig": float(orig), "below_orig": int((v < orig - 1e-12).sum()),
            "equal_orig": int((np.abs(v - orig) <= 1e-12).sum()), "above_orig": int((v > orig + 1e-12).sum())}


def fmt(key, x):
    return f"{100 * x:.1f}%" if key in PCT else f"{x:.2f}"


def fmt_int_or(key, x):
    return f"{100 * x:.1f}%" if key in PCT else (f"{x:.0f}" if float(x).is_integer() else f"{x:.2f}")


def by_fold(runs, key):
    return {k: [r[key] for r in runs if r["fold"] == k] for k in sorted({r["fold"] for r in runs})}


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def table(runs, orig, metrics):
    L = ["| 항목 | 평균 ± 표준편차 | 최소 | 중앙값 | 최대 | 1회 결과 | 1회보다 낮음 / 같음 / 높음 (50회 중) |",
         "|---|---:|---:|---:|---:|---:|---|"]
    stats = {}
    for key, name in metrics:
        s = describe([r[key] for r in runs], orig[key])
        stats[key] = s
        nan = f" (값 없는 run {s['n_nan']}개 제외)" if s["n_nan"] else ""
        L.append(f"| {name} | {fmt(key, s['mean'])} ± {fmt(key, s['std'])} | {fmt_int_or(key, s['min'])} | "
                 f"{fmt_int_or(key, s['median'])} | {fmt_int_or(key, s['max'])} | {fmt_int_or(key, s['orig'])} | "
                 f"{s['below_orig']} / {s['equal_orig']} / {s['above_orig']}{nan} |")
    return L, stats


def fold_table(runs, metrics):
    L = ["| fold | 새 웨이퍼 | lot 수 | " + " | ".join(n for _, n in metrics) + " |",
         "|---|---:|---:|" + "---:|" * len(metrics)]
    for k in sorted({r["fold"] for r in runs}):
        rs = [r for r in runs if r["fold"] == k]
        cells = []
        for key, _ in metrics:
            v = np.array([r[key] for r in rs], dtype=float)
            v = v[~np.isnan(v)]
            cells.append(f"{fmt(key, v.mean())} ± {fmt(key, v.std(ddof=1))}" if len(v) > 1 else "–")
        L.append(f"| {k} | {rs[0]['n_new']} | {rs[0]['n_new_lots']} | " + " | ".join(cells) + " |")
    return L


def write_report(runs, orig, path):
    t61, s61 = table(runs, orig, METRICS_61)
    t62, s62 = table(runs, orig, METRICS_62)
    true_by_fold = {k: v[0] for k, v in by_fold(runs, "n_true_clustered").items()}
    L = ["# 18 알림 카드 집계(6-1)와 lot 몰림 탐지(6-2) 50회 반복", "",
         "비유: 시험 한 번 점수만으로는 실력인지 운인지 모른다. 문제지(fold 5개)와 채점자(random_state 10개)를 바꿔 "
         "50번 본 뒤, 처음 본 시험(05·06의 1회 결과) 점수가 50번 중 어디쯤인지 본다.", "",
         "## 방법", "",
         "- 분할: 04와 같은 lot 단위 5-fold (StratifiedGroupKFold, random_state=42). fold 크기·유형 장수가 "
         "04_lot_split_folds.csv와 같음을 확인했다.",
         "- 한 번 = (새 웨이퍼 fold k, RF random_state s), k = 0~4, s = 0~9 → 50회. 과거 데이터(나머지 4개 fold)로만 "
         "템플릿과 B 모델(RandomForest, n_estimators=300, max_depth=8, min_samples_leaf=2)을 만든다.",
         "- 판정 규칙은 05·06 그대로: 1위 확률 < 0.5 → 사람 확인 필요, 나머지 = 자동 판정. "
         "lot 안에 none이 아닌 같은 유형 3장 이상 → 몰린 lot (사람 확인 필요 웨이퍼도 예측 그대로 셈).",
         "- 1회 결과 = fold 0 + random_state 42 (05·06). 42는 0~9에 없어서 50회에 들어가지 않는다. 이 스크립트에서 "
         "다시 돌려 05의 예측 185장, 사람 확인 필요 장수, 06의 검출·놓침·잘못 표시 lot이 모두 그대로 나오는 것을 확인했다.",
         "- 평균 ± 표준편차는 run 50개 값으로 계산(표준편차 ddof=1). 이 표준편차에는 fold 차이(새 웨이퍼 묶음이 다름)와 "
         "random_state 차이가 함께 들어 있다. fold별로 나눈 표를 아래에 따로 적었다.", "",
         "## 6-1 알림 카드 집계 (50회)", ""] + t61 + [
         "", "- 자동 판정분 정확도 = 1위 확률 ≥ 0.5 인 웨이퍼 중 예측 유형이 정답과 같은 비율. "
         "사람 확인 필요분 정확도 = 1위 확률 < 0.5 인 웨이퍼에서 같은 계산.",
         "- near full 재현율 = 정답 near full 웨이퍼 중 near full로 예측한 비율.", "",
         "### fold별 (random_state 10개 평균 ± 표준편차)", ""] + fold_table(runs, METRICS_61) + [
         "", "## 6-2 lot 몰림 탐지 (50회)", ""] + t62 + [
         "", "- 실제로 몰린 lot = 정답 유형으로 판정한 몰린 lot. 검출 = 예측으로도 몰린 lot, 놓침 = 실제로만, "
         "잘못 표시 = 예측으로만. 검출률 = 검출 / 실제로 몰린 lot 수. lot 단위로만 비교했다(유형이 같은지는 안 봄, 06과 같음).",
         "- 실제로 몰린 lot 수는 정답만으로 정해져 fold마다 하나의 값이다(random_state와 무관): "
         + ", ".join(f"fold {k} = {v}개" for k, v in true_by_fold.items()) + ".", "",
         "### fold별 (random_state 10개 평균 ± 표준편차)", ""] + fold_table(runs, METRICS_62) + [
         "", "## 1회 결과의 위치", "",
         "1회 결과는 fold 0 한 곳의 값이고 50회는 fold 5개를 섞은 분포다. 그래서 50회 전체와 비교한 위치에는 "
         "'fold 0이 원래 쉬운/어려운 묶음인가'와 'random_state 42가 운이 좋았나'가 섞여 있다. "
         "둘을 나누려고 fold 0의 10회(random_state 0~9)와도 따로 비교했다.", ""]
    fold0 = [r for r in runs if r["fold"] == ORIG["fold"]]
    for key, label in (("auto_acc", "자동 판정분 정확도"), ("overall_acc", "전체 정확도"), ("detect_rate", "검출률")):
        s = (s61 | s62)[key]
        f0 = describe([r[key] for r in fold0], orig[key])
        L.append(f"- {label} {fmt_int_or(key, s['orig'])}: 50회 평균 {fmt(key, s['mean'])}, 범위 "
                 f"{fmt_int_or(key, s['min'])}~{fmt_int_or(key, s['max'])}, 이보다 낮음/같음/높음 "
                 f"{s['below_orig']}/{s['equal_orig']}/{s['above_orig']}. "
                 f"fold 0의 10회만 보면 평균 {fmt(key, f0['mean'])} ± {fmt(key, f0['std'])}, 범위 "
                 f"{fmt_int_or(key, f0['min'])}~{fmt_int_or(key, f0['max'])}, 낮음/같음/높음 "
                 f"{f0['below_orig']}/{f0['equal_orig']}/{f0['above_orig']}.")
    L.append(f"- (참고) 9개 중 7개: 1회 결과의 검출 수 {orig['n_hit']}개 / 실제 {orig['n_true_clustered']}개. "
             "fold마다 실제로 몰린 lot 수가 달라서 검출 '개수'보다 검출률로 비교하는 편이 맞다.")
    L += ["", "## 해석할 때 주의할 점", "",
          "1. 50회는 서로 독립이 아니다. 같은 fold의 10회는 새 웨이퍼가 같고 random_state만 다르며, 5개 fold도 "
          "같은 902장을 나눈 것이다. 그래서 표준편차를 '새 데이터에서 기대되는 흔들림'의 정확한 추정으로 보면 안 된다.",
          "2. 1회 결과의 random_state 42는 50회에 없는 값이라, '위치'는 같은 방식으로 뽑은 50개 값과 견준 것이다.",
          "3. 6-2의 몰린 lot은 fold마다 몇 개뿐이라 검출률이 한두 lot에 크게 흔들린다. 06·07에서 적은 한계"
          "(902장은 원본 lot의 일부만 담음, 설비·날짜 정보 없음)는 그대로다.",
          "4. 판정 규칙(0.5, 3장)은 바꾸지 않았다. 다른 기준값은 계산하지 않았다.", "",
          "## 출력 파일", "",
          "- `results2/18_runs.csv`: run 50개(fold, random_state)마다 6-1·6-2 값과 검출·놓침·잘못 표시 lot 이름",
          "- `results2/18_original_run.csv`: 1회 결과(fold 0, random_state 42) 재현 값",
          "- `results2/18_summary.json`: 항목별 평균·표준편차·사분위·1회 결과 위치",
          "- `results2/18_report.md`: 이 보고서"]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return s61 | s62


def main():
    d = load_data()
    orig = check_original(d)
    print(f"1회 결과 재현: 자동 판정분 {orig['n_auto_correct']}/{orig['n_auto']} = {orig['auto_acc']:.1%}, "
          f"전체 {orig['n_correct']}/{orig['n_new']} = {orig['overall_acc']:.1%}, "
          f"몰린 lot {orig['n_hit']}/{orig['n_true_clustered']}")
    runs = []
    for k in range(len(d["folds"])):
        for s in RF_SEEDS:
            row, *_ = one_run(d, k, s)
            runs.append(row)
        print(f"  fold {k} 완료")
    OUT_DIR.mkdir(exist_ok=True)
    write_csv(OUT_DIR / f"{PREFIX}runs.csv", runs)
    write_csv(OUT_DIR / f"{PREFIX}original_run.csv", [orig])
    stats = write_report(runs, orig, OUT_DIR / f"{PREFIX}report.md")
    summary = {"n_runs": len(runs), "folds": len(d["folds"]), "rf_seeds": RF_SEEDS,
               "rf_params": lot04.RF_BASE, "cv_random_state": lot04.CV_RANDOM_STATE,
               "review_prob": REVIEW_PROB, "k": K, "original_run": orig, "stats": stats}
    (OUT_DIR / f"{PREFIX}summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print((OUT_DIR / f"{PREFIX}report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()

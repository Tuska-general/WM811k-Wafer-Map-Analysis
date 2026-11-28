# 웨이퍼 불량맵 분류와 원본 크기별 분석 (WM-811K)

공개 데이터 WM-811K 중 902장으로 웨이퍼 불량맵 9개 유형을 분류하고, 정확도가 믿을 만한지 다시 검증한 개인 프로젝트예요. 분류 결과를 현장에 적용하는 형태(알림 카드, lot 몰림 탐지)도 시범으로 만들었어요.

1차에서 902장 분류와 검증을 마친 뒤, 2차에서는 원본 81만 장을 맵 크기(제품)별로 다시 보면서 "패턴 분류만으로 특이맵을 판단할 수 있는가"를 이어서 확인했어요.

핵심 결과

- 902장 9개 유형 분류: 대표 정확도 77.5% ± 2.0 (lot 단위 분할, 5묶음 × 무작위 설정 10종 = 50회)
- 확신도 0.5로 나누면 자동 판정분 정확도 89.4% ± 3.4, 사람 확인 필요분 47.9% ± 4.8
- 현업 관점 평가: 정의된 9개 패턴은 엔지니어가 보는 즉시 판단할 수 있어, 현장에서 필요한 것은 분류보다 특이맵과 과거 이력(모델·layer·설비)·조치의 연결
- 원본 크기별 분석: 같은 패턴이라도 제품 전반에서 상시 나오면 만성 불량, 소수 lot에 집중되면 특이맵 후보에 가까워, 특이맵 판단에는 제품별 기준선과 lot 맥락이 필요

- 모든 숫자는 `scripts/`의 스크립트를 실행해 `results/`, `results2/`에 저장된 값이에요.
- 이 문서에서 `±` 뒤 숫자는 표준편차, `A~B`는 50회 중 최솟값\~최댓값이에요.

## 데이터

- WM-811K 원본: 웨이퍼 811,457장. 칩(die)마다 테스트한 합격/불합격을 웨이퍼 위치에 표시한 맵이에요.
- 이번에 쓴 것: Kaggle에 공개된 서브셋 902장. 9개 유형별로 약 100장씩 골라 놓은 자료예요.
  - 이미지는 **32×32 픽셀**이에요. 원본 맵은 칩 1개 = 1칸인 격자이고, 크기가 제품마다 달라요(예: 세로 39 × 가로 37칸, 칩 1,109개). 이걸 32×32로 늘리거나 줄인 것이라 픽셀 1개가 칩 1개와 같지 않아요.
- 902장을 모두 원본과 대조해서 lot 번호와 웨이퍼 번호를 확보했어요(`data/wafer_lot_map.csv`, 불일치 0건, lot 520개).
- 출처, 라이선스, 맵의 의미를 확인한 과정은 [`DATA_SOURCE.md`](DATA_SOURCE.md)에 정리했어요.

데이터 파일은 용량과 재배포 조건 때문에 저장소에 넣지 않았어요. 실행하려면 아래 위치에 직접 받아 두세요.

| 위치 | 내용 | 받는 곳 |
|---|---|---|
| `WM811k Dataset/<유형>/*.jpg` | 902장 이미지 | Kaggle "WM811k Silicon Wafer Map Dataset Image" (CC BY-SA 4.0) |
| `data/raw/MIR-WM811K.zip` | 원본 WM-811K (00, 05v2, 07, 08, 09, 10\~12, 15에서 사용) | 인터넷 아카이브에 보존된 MIR Lab 파일 (주소는 `DATA_SOURCE.md` 4-1절) |

## 1차: 902장 분류와 검증

| 단계 | 내용 | 스크립트 | 결과 파일 |
|---|---|---|---|
| 데이터 | 902장과 원본 대조, lot 정보 | `00_source_check.py` | `results/00_source_check_summary.txt`, `data/wafer_lot_map.csv` |
| 분류 방법 ① | 규칙 기반 66.1% (7:3 분할 1회) | `01_baseline.py` | `results/01_baseline_report.txt` |
| 분류 방법 ② | RandomForest 77.5% (7:3 분할 1회) | `03_randomforest.py` | `results/03_randomforest_report.md` |
| 분류 방법 ③ | 모양 특징 추가 79.3% (7:3 분할 1회) | `03b_randomforest_aug.py` | `results/03b_report.md` |
| 검증 | lot 단위 50회: 65.7 / 75.9 / **77.5%** | `04_lot_split.py` | `results/04_lot_split_summary.md` |
| 검증 | 7:3 분할 테스트 271장 중 131장이 학습과 같은 lot | `04_lot_split.py` | `results/04_lot_split_7030_overlap.csv` |
| 유의점 | 웨이퍼 윤곽만으로 유형 59.0%, 칩 개수 그룹 95.3% | `08_product_check.py` | `results2/08_report.md`, `results2/08_interpretation.md` |
| 알림 카드 | 아래 표 (lot 단위 50회) | `05_alert.py`, `05v2_alert_cards_origmap.py`, `18_alert_lot_50runs.py` | `results2/18_report.md` |
| lot 몰림 탐지 | 아래 표 (lot 단위 50회) | `06_lot_cluster.py`, `18_alert_lot_50runs.py` | `results2/18_report.md` |
| 원본 lot 확인 | 902장 밖의 더 큰 몰림 (예: lot45626 Center 19장) | `07_full_lot_check.py` | `results/07_full_lot_report.md` |
| 그림 | 유형별 예시 맵, 평균 위치, 알림 카드 | `09_portfolio_maps.py` | `results/portfolio_maps/` |

- 02(`02_missed12_investigate.py`)는 규칙 기반 분류가 불량을 none으로 놓친 12장의 원인을 조사한 기록이에요.

### 알림 카드와 lot 몰림 탐지 (lot 단위 50회)

알림 카드는 웨이퍼마다 예상 유형과 확신도를 보여 주고, 확신도(RandomForest 1위 확률)가 0.5 미만이면 "사람 확인 필요"로 넘겨요. lot 몰림 탐지는 한 lot 안에 none이 아닌 같은 유형이 3장 이상이면 표시해요. 두 규칙은 처음 정한 그대로 두고, 04와 같은 lot 단위 5-fold × random_state 0\~9 = 50회에 적용했어요(출처: [`results2/18_report.md`](results2/18_report.md)).

| 항목 | 평균 ± 표준편차 | 50회 최솟값\~최댓값 |
|---|---:|---:|
| 자동 판정 비율 (확신도 0.5 이상) | 71.5% ± 2.6 | 66.5\~77.7% |
| 자동 판정분 정확도 | 89.4% ± 3.4 | 84.5\~94.2% |
| 사람 확인 필요분 정확도 | 47.9% ± 4.8 | 40.0\~59.6% |
| 전체 정확도 | 77.5% ± 1.9 | 73.3\~80.4% |
| near full 재현율 | 98.4% ± 2.4 | 94.7\~100% |
| 실제로 몰린 lot 수 (fold별 9, 9, 8, 8, 7개) | 8.2 ± 0.8개 | 7\~9개 |
| 몰린 lot 검출률 | 68.9% ± 14.0 | 42.9\~88.9% |
| 놓친 lot / 잘못 표시한 lot | 2.5 ± 1.0개 / 0.7 ± 0.8개 | 1\~4개 / 0\~2개 |

- 처음에는 테스트 묶음 1개(fold 0, 185장)에 모델을 한 번 학습시켜 시범 적용했어요(`results/05_alert_summary.md`, `results/06_lot_cluster_report.md`). 그 1회 값이 50회 분포의 어디쯤인지도 `results2/18_report.md`에 적었어요. fold별로 보면 자동 판정분 정확도는 fold 0·1에서 약 93%, fold 3·4에서 약 85%로 묶음에 따라 달랐어요.
- 검출률은 fold마다 몰린 lot이 7\~9개뿐이라 한두 lot에 크게 흔들려요(fold별 평균 50.0\~81.2%).
- 50회는 같은 902장을 나눠 쓴 것이라 서로 독립이 아니에요. 표준편차는 흔들림의 대략적인 크기로 보면 돼요.
- lot 몰림 탐지는 판정을 모두 마친 뒤 lot별로 센 사후 집계예요. 실시간 경보는 아니에요.

### 현업 관점 평가

- 정의된 9개 패턴은 엔지니어가 보는 즉시 판단할 수 있어서, 유형과 비슷한 과거 맵을 알려주는 것만으로는 현장에 큰 도움이 되지 않아요.
- 현장에서는 특이맵이 나오면 위치·모양·설비·layer·모델을 종합해 과거 사례를 찾고, 그때의 조치를 참고해요. 알림 카드에 빠진 정보는 발생 날짜, 모델·설비, 같은 lot의 다른 웨이퍼 상태예요.
- 현업 엔지니어 의견: 불량맵에서 밝기는 의미가 없고, 실제 맵은 막질에 따라 불량별 색이 다를 수 있어요. 그래서 밝기 기반 지표는 쓰지 않았어요.
- 그 뒤 검토 보고서를 현업 엔지니어(반도체 공정, 반도체 연구소, 디스플레이 공정)에게 보여 의견을 받았고, 반도체 공정·연구소 엔지니어는 분류보다 원인 추적과 조치 연결이 핵심이라고 답했어요([검토 보고서 8쪽](docs/WM-811k%20version1.pdf)). 이 보고서는 v1 시점 자료라 알림 카드·lot 몰림 숫자는 1회 결과 기준이에요.

## 2차: 원본 크기별 분석

1차에서 웨이퍼 윤곽(칩 개수 = 제품)만으로도 유형을 59.0% 맞힌다는 점이 나와서(08), 원본 WM-811K 전체를 맵 크기별로 나눠 크기와 불량 유형이 어떻게 겹치는지 봤어요. 모델은 새로 학습하지 않았어요. 이 문서에서 특이맵은 그 제품에서 평소와 다른 맵을 뜻해요.

**한 문단 요약** (출처: [`results2/16_final_conclusion.md`](results2/16_final_conclusion.md))

> 원본 172,950장을 맵 크기(제품)별로 보면, 라벨 1,000장 이상인 크기 중 대부분은 none이 다수이고 불량은 Edge-Loc·Loc 위주로 여러 유형이 섞여 있었다. 일부 크기는 한 유형이 수십 개 lot에 걸쳐 거의 전부를 차지했고(예: 38×36 Edge-Ring 99.8%), 반대로 소수 lot에 집중된 경우도 있었다(예: 38×38 Edge-Ring 86장 중 82.6%가 3개 lot). 같은 패턴이라도 제품 전반의 상시 현상이면 만성 불량에, 소수 lot 집중이면 특이맵 후보에 가깝다. 따라서 특이맵 판단에는 패턴 분류만이 아니라 제품별 기준선과 lot 맥락이 필요하다. 그 원인은 공정·설비·layer 정보가 없어 이 데이터로는 추적할 수 없다.

**불량 중 한 유형이 60%를 넘은 7개 크기: 실제 경향인지, 라벨링 영향인지**

| 크기 | 최다 유형 (불량 중 비율) | 그 유형이 나온 lot 수 | 라벨률 | 판단 | 핵심 근거 |
|---|---|---:|---:|---|---|
| 53×52 | Edge-Ring (100%) | 61 | 99.7% | 실제 경향에 가까움 | 거의 전부 라벨되어 있음 |
| 38×36 | Edge-Ring (99.8%) | 89 | 81.2% | 실제 경향에 가까움 | 라벨 없는 맵의 불량 칩 비율이 라벨된 맵과 거의 같음 |
| 43×42 | Edge-Ring (82.6%) | 37 | 78.2% | 실제 경향에 가까움 | Edge-Ring lot 37개 중 36개는 웨이퍼 전부 라벨, 라벨 없는 맵 불량 칩 비율 중앙값 0.221 ≈ Edge-Ring 0.216 |
| 44×41 | Edge-Loc (65.0%) | 172 | 86.0% | 실제 경향에 가까움 | 라벨 없는 맵 불량 칩 비율(중앙값 0.061)이 라벨된 none(0.073)보다도 낮음 |
| 63×62 | Edge-Ring (99.7%) | 64 | 36.4% | 라벨링 영향 가능성 | 라벨 없는 맵만 있는 lot 96개, 라벨 없는 맵의 Q1 0.050 < 라벨된 맵 0.122 |
| 41×41 | Edge-Ring (66.6%) | 21 | 46.2% | 라벨링 영향 가능성 | 라벨 없는 맵만 있는 lot 65개, 라벨 없는 맵 중앙값 0.077이 none(0.046)에 가까움 |
| 25×27 | Center (77.6%) | 600 | 29.3% | 판단 보류 | lot당 웨이퍼 중앙값 22장 중 라벨 3장, 불량 칩 비율만으로는 구분 안 됨 |

- 최다 유형 비율은 none을 뺀 불량 웨이퍼 중 비율이에요(`results2/13_dominant_defect_sizes.csv`). 라벨률은 그 크기 원본 맵 중 유형 라벨이 붙은 비율이에요.
- 판단은 라벨률과 불량 칩 비율 분포를 비교한 것이고, 라벨 없는 맵의 유형까지 확인한 것은 아니에요.
- 크기 안에서만 분류하는 실험은 902장의 9개 유형 분류와 같은 질문이 아니고 결론을 바꾸지 않아 진행하지 않았어요(이유는 `16_final_conclusion.md` 3절).

| 번호 | 내용 | 스크립트 | 결과 파일 |
|---|---|---|---|
| 10 | 라벨 있는 원본 맵의 크기별 장수, 원본 Train/Test 장수 | `10_label_size_count.py` | `results/10_label_size_report.md`, `results/10_label_size_counts.csv` |
| 11 | 원본 전체 크기 프로필, 가로세로가 바뀐 크기 쌍, 웨이퍼 번호별 유형 | `11_size_profile.py` | `results2/11_report.md`, `results2/11_size_profile_all.csv` |
| 12 | 크기 안 분류 후보, Edge-Ring 크기의 lot 분석 | `12_size_followup.py` | `results2/12_report.md`, `results2/12_edgering_sizes.csv` |
| 13 | 결론 숫자 대조, 불량 60% 초과 크기, 유형별 lot 몰림 | `13_conclusion_check.py` | `results2/13_report.md`, `results2/13_dominant_defect_sizes.csv` |
| 14 | 최종 결론 숫자 대조 | `14_final_conclusion_check.py` | `results2/14_report.md` |
| 15 | 불량 60% 초과 네 크기(43×42, 41×41, 25×27, 44×41) 정리 | `15_dominant4_followup.py` | `results2/15_report.md`, `results2/15_judgement.md` |
| 16 | 최종 결론 수정본 대조, Edge-Ring 세 크기 판단 | `16_conclusion_check2.py` | `results2/16_report.md`, `results2/16_final_conclusion.md`, `results2/16_judgement_edgering3.md` |
| 17 | 최종 결론에서 바뀐 문장 다시 대조 | `17_conclusion_check3.py` | `results2/17_report.md` |

- 13·14·16·17은 새 분석이 아니라, 결론 문장의 숫자가 저장된 결과와 맞는지 스크립트로 대조한 기록이에요.

## 실행

WSL Ubuntu, Python 3.12에서 실행했어요.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/01_baseline.py      # 이후 번호 순서대로
```

- 분할 조건은 고정이에요: 7:3 분할은 `test_size=0.3, random_state=42, stratify`, lot 분할은 `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`.
- 05, 06, 07의 한글 그림은 Windows의 맑은 고딕(`/mnt/c/Windows/Fonts/malgun.ttf`)을 WSL에서 읽어요. 다른 환경에서는 스크립트 안의 글꼴 경로를 바꿔야 해요.
- `results/`는 01\~07, 09, 10, `results2/`는 05v2, 08, 11\~18의 결과예요.
- 10·11·12·15는 원본 WM-811K(`data/raw/`)를 읽어요. 13·14·16·17은 저장된 결과 파일만 읽어요.

## 한계

- 유형별로 약 100장씩 고른 자료라 정상 웨이퍼가 대부분인 실제 생산과 구성이 달라요. 현장 정확도는 따로 확인해야 해요.
- 알림 카드와 lot 몰림 탐지의 '새 웨이퍼'는 902장 중 학습하지 않은 lot을 새로 들어온 웨이퍼로 가정한 모의 시험이에요.
- 웨이퍼 윤곽만으로 59.0%를 맞혀요. 77.5% 중 일부는 불량이 아니라 칩 개수(제품)를 알아본 결과일 수 있고, 그 비중은 나누지 못했어요.
- 이 맵은 공정이 끝난 뒤 칩별 전기 테스트 결과라, 불량 종류·layer·설비·공정 조건·조치 이력이 없어요. 그래서 불량 원인이나 조치는 분석할 수 없어요.

## 수행 방식

6\~8월의 초기 탐색과 분류 실험은 대화형 AI(Gemini, Claude)로 진행했고, 이 저장소의 코드는 2026년 11월에 Claude Code로 그 실험을 재현하고 확장한 것이에요. 분석 방향 설정, 결과 검토, 후속 분석 결정은 작성자가 했고, 코드 작성과 방법 제안은 AI 코딩 도구(Claude Code)가 했어요. `CLAUDE.md`는 AI에게 준 프로젝트 규칙이에요(실제 실행 결과만 보고, 분할 조건 고정 등).

## 인용

- [1] Ming-Ju Wu, Jyh-Shing Roger Jang, and Jui-Long Chen, "Wafer Map Failure Pattern Recognition and Similarity Ranking for Large-Scale Data Sets," *IEEE Transactions on Semiconductor Manufacturing*, vol. 28, no. 1, pp. 1-12, Feb. 2015, doi: 10.1109/TSM.2014.2364237.
- [2] MIR-WM811K: Dataset for wafer map failure pattern recognition, 2015, http://mirlab.org/dataset/public/
- Kaggle 서브셋: "WM811k Silicon Wafer Map Dataset Image" (Muhammad Junayed), CC BY-SA 4.0

## 버전 기록

- **v1 (2026.11.15)**: 902장 분류기 재현, lot 단위 재검증, 알림 카드·lot 몰림 탐지 시범 적용(1회), 현업 피드백 반영
- **v2 (2026.11.27)**: 원본 크기별 분석(10\~17) 추가, 알림 카드·lot 몰림 탐지 수치를 lot 단위 50회 기준으로 갱신(18)

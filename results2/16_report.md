# 16 최종 결론 수정본 대조 (스크립트 자동 생성, 원본 pkl 안 읽음, 새 분석·모델 학습 없음)

- 숫자 판정: 일치 46, 표현 보완 3, 정성 판단 1, 일치(반올림) 1, 해석 1
- 판단 문장: 같은 방향, 근거보다 강함 2, 같은 방향 2

## 1. 숫자 중 일치가 아닌 항목

| 번호 | 내용 | 결론에 적힌 값 | 파일에서 확인한 값 | 판정 | 출처 | 메모 |
|---|---|---|---|---|---|---|
| 1-18 | 38x36 라벨 없는 맵의 불량 칩 비율이 라벨된 맵과 거의 같음 | (정성) | 중앙값 0.1935 vs 0.1926, Q1 0.1814 vs 0.1814 | 정성 판단 | results2/12_edgering_sizes.csv | 사분위가 거의 같아 표현과 맞음 |
| N-1 | 상위 10개 크기, 원본 전체 811,457장 기준 | 44.4% | 전체 장수 상위 10개 크기 44.4%; 라벨 수 상위 10개(60.3%의 그 10개) 25.2%; 두 집합 다름 | 표현 보완 | results2/11_size_profile_all.csv (값으로 비율 계산) | 44.4%는 다른 10개 크기(전체 장수 기준)의 값. 문장대로 같은 10개라면 25.2% |
| N-6 | 41x41 중앙값: 라벨 없음 / Edge-Ring / none | 0.077 / 0.160 / 0.046 | 0.0771 / 0.1596 / 0.0455 | 일치(반올림) | results2/15_sizes.csv, results2/15_defect_ratio.csv | 파일 값이 넷째 자리 5로 끝나 셋째 자리 반올림이 갈림 |
| N-9 | 25x27 lot 안 일부만 라벨 (예: 22장 중 3장) | 22장 중 3장 | Center lot 600개의 lot당 웨이퍼 중앙값 22, 라벨 중앙값 3 | 표현 보완 | results2/15_top_type_lot_summary.csv | 22와 3은 서로 다른 분포의 중앙값이라 실제 한 lot의 예가 아님. 'Center가 나온 lot 600개에서 lot당 웨이퍼 중앙값 22장, 라벨 중앙값 3장'이 정확 |
| N-10 | 7개 = 실제 경향 4 + 라벨링 영향 가능성 3 | 4 + 3 | 13의 7개 크기 = 25x27, 38x36, 41x41, 43x42, 44x41, 53x52, 63x62; 문장의 분류 4 + 3 | 표현 보완 | results2/13_dominant_defect_sizes.csv, results2/15_judgement.md | 25x27은 15_judgement에서 '이 숫자만으로는 구분 안 됨'이라 '라벨링 영향 가능성 3'에 그대로 넣으면 같은 단락 안에서 말이 엇갈림. '라벨링 영향 가능성 2, 판단 보류 1' 또는 '3개는 라벨링 영향 가능성이 있거나 구분되지 않았다'로 |
| 해석 | 만성 불량 vs 특이맵 후보, 제품별 기준선·lot 맥락 필요 | - | - | 해석 | - | 숫자 대조 대상 아님 |

## 2. 판단 문장 대조

| 번호 | 크기 | 결론 문장 | 15_judgement 판단 | 방향 | 근거 숫자 | 고치는 방법 |
|---|---|---|---|---|---|---|
| J-1 | 43x42 | 라벨 밖이 더 깨끗하지 않아, Edge-Ring이 뚜렷한 웨이퍼만 골라 라벨했다고 보기 어렵다 | 실제 경향에 가까움 | 같은 방향, 근거보다 강함 | 라벨 없음 중앙값 0.2210 vs none 0.1865 vs Edge-Ring 0.2160; 15_judgement의 주 근거는 Edge-Ring lot 37개 중 36개가 이 크기 웨이퍼 전부 라벨됨 | 불량 칩 비율은 유형을 알려 주지 않아 '골라 라벨'을 이것만으로 부정하기는 어려움. 주 근거인 'Edge-Ring lot 37개 중 36개는 웨이퍼가 전부 라벨됨'을 먼저 쓰고, 불량 칩 비율은 '라벨 밖 맵이 더 깨끗하지 않아, 골라 라벨했다는 신호는 보이지 않는다'로 낮추기 |
| J-2 | 44x41 | 라벨 밖에 불량이 몰려 있지 않다 | 실제 경향에 가까움 | 같은 방향 | 라벨 없음 중앙값 0.0610 (Q3 0.071) vs none 0.0734 (Q3 0.084); 라벨 없음 최대 0.520 | 중앙값·Q3 모두 none보다 낮아 방향은 맞음. 다만 불량 칩 비율 기준이라는 점을 붙여 '라벨 없는 맵의 불량 칩 비율이 none보다도 낮아, 라벨 밖에 불량 맵이 몰려 있다는 신호는 없다'로 쓰면 안전 |
| J-3 | 41x41 | 63×62와 같은 모양이다 | 라벨링 영향 가능성 | 같은 방향, 근거보다 강함 | 공통: 라벨 없는 쪽만 lot 41x41 65개 / 63x62 96개, Edge-Ring이 lot 단위로 나옴(41x41 lot 21개 중 20개가 100%). 차이: 41x41 라벨 없음 중앙값 0.0771은 Edge-Ring 0.1596보다 낮지만, 63x62는 라벨 없음 중앙값 0.122이 라벨된 맵 0.130과 비슷하고 Q1만 낮음. 63x62에는 라벨 none이 없고 41x41에는 있음(936장) | 분포 모양은 같지 않음. '63×62처럼 라벨 없는 맵만 있는 lot이 많고 Edge-Ring이 lot 단위로 나와, 라벨이 Edge-Ring lot 쪽에 치우쳤을 가능성이 있다'로 공통점만 말하기 |
| J-4 | 25x27 | 이 숫자만으로는 실제 경향과 구분되지 않는다 | 라벨링 영향 가능성 (이 숫자만으로는 구분 안 됨) | 같은 방향 | lot당 웨이퍼 중앙값 22, 라벨 중앙값 3; 라벨 없음 0.2408 vs Center 0.2796 vs none 0.1880 | 판단은 맞음. 같은 단락 머리의 '3개는 라벨링 영향 가능성'과 엇갈리는 점만 정리(N-10) |

## 3. 숫자 전체

| 번호 | 내용 | 결론에 적힌 값 | 파일에서 확인한 값 | 판정 | 출처 | 메모 |
|---|---|---|---|---|---|---|
| 1-1 | 원본 맵 수 | 811,457 | 811,457 | 일치 | results2/11_size_profile_all.csv |  |
| 1-2 | 원본 크기 종류 | 632 | 632 | 일치 | results2/11_size_profile_all.csv |  |
| 1-3 | 라벨 있는 맵 수 | 172,950 | 172,950 | 일치 | results2/11_size_profile_all.csv |  |
| 1-4 | 라벨 있는 맵의 크기 종류 | 346 | 346 | 일치 | results2/11_size_profile_all.csv |  |
| 1-5 | 상위 10개 크기 비율 | 60.3% | 60.3% | 일치 | results2/11_size_profile_all.csv |  |
| 1-6 | 라벨 1,000장 이상 크기 수 | 31 | 31 | 일치 | results2/11_size_profile_all.csv |  |
| 1-7 | none 최다 / Edge-Ring 최다 크기 수 | 28 / 3 | 28 / 3 (그 밖 0) | 일치 | results2/11_size_profile_all.csv |  |
| 1-8 | none 제외 60% 이하 크기 수 / 그중 Edge-Loc·Loc 최다 | 24 / 20 | 24 / 20 | 일치 | results2/12_candidates.csv |  |
| 1-9 | 유형별 크기 수 (Edge-Ring/Center/Edge-Loc) | 5 / 1 / 1 | 5 / 1 / 1 (전체 7) | 일치 | results2/13_dominant_defect_sizes.csv |  |
| 1-10 | Edge-Ring 5개 크기 목록 | 38x36, 41x41, 43x42, 53x52, 63x62 | 38x36, 41x41, 43x42, 53x52, 63x62 | 일치 | results2/13_dominant_defect_sizes.csv |  |
| 1-11 | Center 크기 / Edge-Loc 크기 | 25x27 / 44x41 | Center / Edge-Loc | 일치 | results2/13_dominant_defect_sizes.csv |  |
| 1-12 | 최다 유형이 퍼진 lot 수 범위 | 21~600 | 21~600 | 일치 | results2/13_dominant_defect_sizes.csv |  |
| 1-13 | 상위 3개 lot 비율 범위 | 2.0~21.4% | 2.0%~21.4% | 일치 | results2/13_dominant_defect_sizes.csv |  |
| 1-14 | 라벨된 맵 중 Edge-Ring 비율 | 99.7% 이상 | 최소 99.72% | 일치 | results2/11_size_profile_all.csv |  |
| 1-15 | Edge-Ring lot 수 | 89/61/64 | 89/61/64 | 일치 | results2/12_edgering_lot_share_summary.csv |  |
| 1-16 | 라벨 전부 Edge-Ring인 lot 수 | 86/61/63 | 86/61/63 | 일치 | results2/12_edgering_lot_share_summary.csv |  |
| 1-17 | 53x52 / 38x36 / 63x62 라벨률 | 99.7% / 81.2% / 36.4% | 99.7% / 81.2% / 36.4% | 일치 | results2/12_edgering_sizes.csv |  |
| 1-18 | 38x36 라벨 없는 맵의 불량 칩 비율이 라벨된 맵과 거의 같음 | (정성) | 중앙값 0.1935 vs 0.1926, Q1 0.1814 vs 0.1814 | 정성 판단 | results2/12_edgering_sizes.csv | 사분위가 거의 같아 표현과 맞음 |
| 1-19 | 63x62 라벨 없는 쪽만 lot / 불량 칩 비율 Q1 (라벨 없음 / 있음) | 96 / 0.050 / 0.122 | 96 / 0.050 / 0.122 | 일치 | results2/12_edgering_sizes.csv |  |
| 1-20 | (크기, 유형) 조합 수 / 상위 3 lot 50% 이상 | 74 / 3 | 74 / 3 | 일치 | results2/13_type_lot_concentration.csv |  |
| 1-21 | 38x38 Edge-Ring 장수 / lot 수 / 상위 3 lot | 86 / 4 / 82.6% | 86 / 4 / 82.6% | 일치 | results2/13_type_lot_concentration.csv |  |
| 1-22 | 41x45 Edge-Ring 장수 / lot 수 / 상위 3 lot | 45 / 14 / 57.8% | 45 / 14 / 57.8% | 일치 | results2/13_type_lot_concentration.csv |  |
| 1-23 | 41x41 Random 장수 / lot 수 / 상위 3 lot | 125 / 12 / 55.2% | 125 / 12 / 55.2% | 일치 | results2/13_type_lot_concentration.csv |  |
| 1-24 | waferIndex별 유형 분포: Cramér's V / p | 0.013 / 0.011 | 0.013 / 0.011 (카이제곱 239.5, 자유도 192) | 일치 | results2/11_waferindex_types.csv (13과 같은 검정) |  |
| 1-25 | 가로세로 쌍 수 / dieSize 분포가 달라 대부분 다른 제품 | 73 / (정성) | 73쌍; 최빈 dieSize가 다른 쌍 72/73; dieSize 값이 하나라도 겹치는 쌍 6/73 | 일치 | results2/11_pair_diesize_check.csv | 최빈값 기준으로도 대부분 다름. '대부분 다른 제품으로 보인다'는 표현과 맞음 |
| 1-26 | 라벨 1,000장 이상 크기 중 Test 10% 이하 또는 90% 이상 | 23 / 31 | 23 / 31 | 일치 | results/10_label_size_counts.csv |  |
| 1-27 | 902장은 모두 원본 Test | (전부) | 9개 유형 모두 {'Test': n} | 일치 | results/00_source_check_summary.txt |  |
| 1-28 | 라벨 수 1위 크기 / 902장 안 장수 | 25x27 / 5 | 25x27 / 5 | 일치 | results2/11_size_profile_all.csv, results2/08_size_by_type.csv |  |
| 1-29 | 63x62 관련 크기 섞인 lot 수 / 섞인 다른 크기 웨이퍼의 라벨 수 | 8 / 0 | 8 / 0 | 일치 | results2/13_edgering_63x62_same_size.csv | 원본 전체에서 크기가 섞인 lot 수는 세지 않았음 |
| 1-30 | 902장에는 크기 섞인 lot 없음 | 0 | 0 / 520 | 일치 | results2/08_report.md |  |
| 2-1 | 38x36 Edge-Ring lot 수 / 38x38 Edge-Ring lot 수 | 수십 개 / 4 | 89 / 4 | 일치 | results2/12_edgering_lot_share_summary.csv, results2/13_type_lot_concentration.csv |  |
| 3-1 | 후보 24개 중 30장 이상 유형이 3개 이하 / 4~6개인 크기 수 | 16 / 8 | 16 / 8 | 일치 | results2/13_type_lot_concentration.csv, results2/12_candidates.csv |  |
| 3-2 | 30장 이상 유형: 주로 Edge-Loc·Loc | Edge-Loc·Loc | Loc 18, Edge-Loc 17, Edge-Ring 7, Center 7, Scratch 7, Donut 2, Random 2 | 일치 | results2/13_type_lot_concentration.csv, results2/12_candidates.csv |  |
| 3-3 | Center·Scratch·Edge-Ring 각 7 / Donut·Random 각 2 / Near-full 0 (크기 수) | 7/7/7 / 2/2 / 0 | Center 7 / Scratch 7 / Edge-Ring 7 / Donut 2 / Random 2 / Near-full 0 | 일치 | results2/13_type_lot_concentration.csv, results2/12_candidates.csv | 후보 24개 기준. 31개 전체 기준이면 Loc 20, Edge-Loc 20, Edge-Ring 12, Center 8, Scratch 8, Random 4, Donut 2 |
| 3-4 | 39x37 Donut / Edge-Ring / Near-full | 22 / 15 / 15 | 22 / 15 / 15 | 일치 | results2/12_defect_dominance_1000plus.csv |  |
| 3-5 | 902장 9개 유형 lot 단위 50회 평균 | 77.5% | 77.5% ± 2.0 (lot, B) | 일치 | results/04_lot_split_summary.md, README.md |  |
| N-1 | 상위 10개 크기, 원본 전체 811,457장 기준 | 44.4% | 전체 장수 상위 10개 크기 44.4%; 라벨 수 상위 10개(60.3%의 그 10개) 25.2%; 두 집합 다름 | 표현 보완 | results2/11_size_profile_all.csv (값으로 비율 계산) | 44.4%는 다른 10개 크기(전체 장수 기준)의 값. 문장대로 같은 10개라면 25.2% |
| N-2 | none 최다 28개 크기의 none 비율 | 64.0~98.5% | 28개, 64.0%~98.5% | 일치 | results2/11_size_profile_all.csv |  |
| N-3 | 라벨률 43x42 / 44x41 / 41x41 | 78.2% / 86.0% / 46.2% | 78.2% / 86.0% / 46.2% | 일치 | results2/15_sizes.csv | 25x27 라벨률 29.3%은 결론에 없음 |
| N-4 | 43x42 중앙값: 라벨 없음 / 라벨 Edge-Ring | 0.221 / 0.216 | 0.2210 / 0.2160 | 일치 | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| N-5 | 44x41 중앙값: 라벨 없음 / 라벨 none | 0.061 / 0.073 | 0.0610 / 0.0734 | 일치 | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| N-6 | 41x41 중앙값: 라벨 없음 / Edge-Ring / none | 0.077 / 0.160 / 0.046 | 0.0771 / 0.1596 / 0.0455 | 일치(반올림) | results2/15_sizes.csv, results2/15_defect_ratio.csv | 파일 값이 넷째 자리 5로 끝나 셋째 자리 반올림이 갈림 |
| N-7 | 25x27 중앙값: 라벨 없음 / 라벨 Center | 0.241 / 0.280 | 0.2408 / 0.2796 | 일치 | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| N-8 | 41x41 라벨 없는 맵만 있는 lot 수 | 65 | 65 | 일치 | results2/15_sizes.csv |  |
| N-9 | 25x27 lot 안 일부만 라벨 (예: 22장 중 3장) | 22장 중 3장 | Center lot 600개의 lot당 웨이퍼 중앙값 22, 라벨 중앙값 3 | 표현 보완 | results2/15_top_type_lot_summary.csv | 22와 3은 서로 다른 분포의 중앙값이라 실제 한 lot의 예가 아님. 'Center가 나온 lot 600개에서 lot당 웨이퍼 중앙값 22장, 라벨 중앙값 3장'이 정확 |
| N-10 | 7개 = 실제 경향 4 + 라벨링 영향 가능성 3 | 4 + 3 | 13의 7개 크기 = 25x27, 38x36, 41x41, 43x42, 44x41, 53x52, 63x62; 문장의 분류 4 + 3 | 표현 보완 | results2/13_dominant_defect_sizes.csv, results2/15_judgement.md | 25x27은 15_judgement에서 '이 숫자만으로는 구분 안 됨'이라 '라벨링 영향 가능성 3'에 그대로 넣으면 같은 단락 안에서 말이 엇갈림. '라벨링 영향 가능성 2, 판단 보류 1' 또는 '3개는 라벨링 영향 가능성이 있거나 구분되지 않았다'로 |
| 4-2 | 시점·공정·설비·layer 정보 없음 | (없음) | 원본 열: dieSize, failureType, lotName, trainTestLabel, waferIndex, waferMap | 일치 | DATA_SOURCE.md (표 항목 줄) |  |
| 요약-1 | 대부분의 크기는 none이 다수 | (대부분) | 라벨 1,000장 이상 31개 중 28개 | 일치 | results2/11_size_profile_all.csv | 라벨 1,000장 이상 크기 기준임을 적으면 더 정확 |
| 요약-3 | 38x36 Edge-Ring 비율 | 99.8% | 99.8% | 일치 | results2/11_size_profile_all.csv |  |
| 요약-4 | 38x38 Edge-Ring 86장 중 상위 3 lot 비율 | 86 / 82.6% | 86 / 82.6% | 일치 | results2/13_type_lot_concentration.csv |  |
| 해석 | 만성 불량 vs 특이맵 후보, 제품별 기준선·lot 맥락 필요 | - | - | 해석 | - | 숫자 대조 대상 아님 |
| 요약-2 | 한 유형이 수십 개 lot에 걸쳐 거의 전부를 차지 | 수십 개 | 99% 이상인 크기 3개의 lot 수 61~89 | 일치 | results2/13_dominant_defect_sizes.csv |  |

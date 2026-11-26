# 14 최종 결론 숫자 대조 (스크립트 자동 생성, 원본 pkl 안 읽음, 모델 학습 없음)

- 판정: 일치 39, 표현 보완 2, 정성 판단 1, 해석 1

## 일치가 아닌 항목

| 번호 | 내용 | 결론에 적힌 값 | 파일에서 확인한 값 | 판정 | 출처 | 메모 |
|---|---|---|---|---|---|---|
| 1-18 | 38x36 라벨 없는 맵의 불량 칩 비율이 라벨된 맵과 거의 같음 | (정성) | 중앙값 0.1935 vs 0.1926, Q1 0.1814 vs 0.1814 | 정성 판단 | results2/12_edgering_sizes.csv | 사분위가 거의 같아 표현과 맞음 |
| 4-1 | 라벨률은 Edge-Ring 세 크기만 확인 | (세 크기만) | 라벨률 숫자는 11에 모든 크기가 있음 (43x42 78.2%, 41x41 46.2%, 25x27 29.3%, 44x41 86.0%). 라벨 있음/없음 비교(불량 칩 비율·lot 겹침)는 세 크기만 | 표현 보완 | results2/11_size_profile_all.csv | '라벨 있는 맵과 없는 맵의 비교는 세 크기만 했다'가 정확. 15에서 네 크기를 확인하면 갱신 필요 |
| 요약-2 | 한 유형이 수십~수백 개 lot에 걸쳐 거의 전부를 차지 | 수십~수백 | 99% 이상인 크기 3개(38x36, 53x52, 63x62)의 lot 수 61~89 | 표현 보완 | results2/13_dominant_defect_sizes.csv | '거의 전부'인 크기는 수십 개 lot. 수백 개 lot(25x27 Center 600)은 77.6%라 '거의 전부'가 아님 |
| 해석 | 만성 불량 vs 특이맵 후보, 제품별 기준선·lot 맥락 필요 | - | - | 해석 | - | 숫자 대조 대상 아님 |

## 전체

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
| 4-1 | 라벨률은 Edge-Ring 세 크기만 확인 | (세 크기만) | 라벨률 숫자는 11에 모든 크기가 있음 (43x42 78.2%, 41x41 46.2%, 25x27 29.3%, 44x41 86.0%). 라벨 있음/없음 비교(불량 칩 비율·lot 겹침)는 세 크기만 | 표현 보완 | results2/11_size_profile_all.csv | '라벨 있는 맵과 없는 맵의 비교는 세 크기만 했다'가 정확. 15에서 네 크기를 확인하면 갱신 필요 |
| 4-2 | 시점·공정·설비·layer 정보 없음 | (없음) | 원본 열: dieSize, failureType, lotName, trainTestLabel, waferIndex, waferMap | 일치 | DATA_SOURCE.md (표 항목 줄) |  |
| 요약-1 | 대부분의 크기는 none이 다수 | (대부분) | 라벨 1,000장 이상 31개 중 28개 | 일치 | results2/11_size_profile_all.csv | 라벨 1,000장 이상 크기 기준임을 적으면 더 정확 |
| 요약-2 | 한 유형이 수십~수백 개 lot에 걸쳐 거의 전부를 차지 | 수십~수백 | 99% 이상인 크기 3개(38x36, 53x52, 63x62)의 lot 수 61~89 | 표현 보완 | results2/13_dominant_defect_sizes.csv | '거의 전부'인 크기는 수십 개 lot. 수백 개 lot(25x27 Center 600)은 77.6%라 '거의 전부'가 아님 |
| 요약-3 | 38x36 Edge-Ring 비율 | 99.8% | 99.8% | 일치 | results2/11_size_profile_all.csv |  |
| 요약-4 | 38x38 Edge-Ring 86장 중 상위 3 lot 비율 | 86 / 82.6% | 86 / 82.6% | 일치 | results2/13_type_lot_concentration.csv |  |
| 해석 | 만성 불량 vs 특이맵 후보, 제품별 기준선·lot 맥락 필요 | - | - | 해석 | - | 숫자 대조 대상 아님 |

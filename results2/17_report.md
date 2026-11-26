# 17 최종 결론(16_final_conclusion.md) 바뀐 문장 대조 (스크립트 자동 생성, 원본 pkl 안 읽음)

- 숫자 판정: 일치 19, 일치(반올림) 1
- 판단 문장: 같은 방향 5 / 5, 결론에 문구 있음 5 / 5

## 숫자

| id | part | phrase | stated | found | verdict | phrase_in_text | source | note |
|---|---|---|---|---|---|---|---|---|
| C-1 | 크기 분포 | 44.4% | (삭제됨) | - | 일치 | False | results2/16_final_conclusion.md | 44.4가 결론 파일에 남아 있지 않은지 확인 |
| C-2 | 7개 분류 | 4개는 실제 경향에 가까웠고, 2개는 라벨링 영향 가능성이 있었으며, 1개(25×27)는 구분되지 않았다 | 7 / 4 / 2 / 1 | 7 / 4 / 2 / 1 | 일치 | True | results2/13_dominant_defect_sizes.csv, results2/15_judgement.md | 4 = 53x52, 38x36(12 숫자 기반) + 43x42, 44x41(15_judgement 실제 경향). 2 = 63x62(12) + 41x41(15). 1 = 25x27(15_judgement '라벨링 영향 가능성 (이 숫자만으로는 구분 안 됨)' → 결론은 '판단 보류') |
| C-3 | 43x42 | 라벨률 78.2% | 78.2% | 78.2% | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-4 | 43x42 | Edge-Ring이 나온 lot 37개 중 36개는 웨이퍼가 전부 라벨 | 37 / 36 | 37 / 36 | 일치 | True | results2/15_top_type_lot_summary.csv | '웨이퍼가 전부' = 그 lot의 43x42 웨이퍼 전부(15는 같은 크기만 셈, 43x42는 크기 섞인 lot 0개) |
| C-5 | 43x42 | 중앙값(0.221)도 라벨된 Edge-Ring 맵(0.216) | 0.221 / 0.216 | 0.221 / 0.216 | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-6 | 44x41 | 라벨률 86.0% | 86.0% | 86.0% | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-7 | 44x41 | (중앙값 0.061, Q3 0.071)이 라벨된 none 맵(0.073, 0.084) | 0.061 / 0.071 / 0.073 / 0.084 | 0.061 / 0.0712 / 0.0734 / 0.0836 | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-8 | 63x62 | 라벨률 36.4% | 36.4% | 36.4% | 일치 | True | results2/12_edgering_sizes.csv |  |
| C-9 | 63x62 | 라벨 없는 맵만 있는 lot이 96개 | 96 | 96 | 일치 | True | results2/12_edgering_sizes.csv |  |
| C-10 | 63x62 | 중앙값(0.122)이 라벨된 맵(0.130) | 0.122 / 0.130 | 0.1225 / 0.1298 | 일치 | True | results2/12_edgering_sizes.csv | 라벨 없음 0.1225는 셋째 자리 반올림이 갈림 |
| C-11 | 63x62 | 하위 25%(Q1 0.050)는 라벨된 맵(0.122) | 0.050 / 0.122 | 0.0497 / 0.1222 | 일치 | True | results2/12_edgering_sizes.csv |  |
| C-12 | 41x41 | 라벨률 46.2% | 46.2% | 46.2% | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-13 | 41x41 | 라벨 없는 맵만 있는 lot이 많고(65개) | 65 | 65 | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-14 | 41x41 | 중앙값(0.077)은 라벨된 Edge-Ring 맵(0.160)보다 none 맵(0.046) | 0.077 / 0.160 / 0.046 | 0.0771 / 0.1596 / 0.0455 | 일치(반올림) | True | results2/15_sizes.csv, results2/15_defect_ratio.csv | none 0.0455는 셋째 자리 반올림이 갈림 |
| C-15 | 41x41 | Edge-Ring이 lot 단위로 나와 | 21 / 20 | 21 / 20 | 일치 | True | results2/15_top_type_lot_summary.csv | 근거: Edge-Ring lot 21개 중 20개가 라벨된 웨이퍼 전부 Edge-Ring |
| C-16 | 25x27 | Center가 나온 lot 600개 | 600 | 600 | 일치 | True | results2/15_top_type_lot_summary.csv |  |
| C-17 | 25x27 | 중앙값 22장인데 라벨된 웨이퍼는 중앙값 3장 | 22 / 3 | 22 / 3 | 일치 | True | results2/15_top_type_lot_summary.csv |  |
| C-18 | 25x27 | 중앙값(0.241)이 라벨된 Center 맵(0.280) | 0.241 / 0.280 | 0.2408 / 0.2796 | 일치 | True | results2/15_sizes.csv, results2/15_defect_ratio.csv |  |
| C-19 | 요약 | 라벨 1,000장 이상인 크기 중 대부분은 none이 다수 | 31 / 28 | 31 / 28 | 일치 | True | results2/11_size_profile_all.csv |  |
| C-20 | 요약 | 불량은 Edge-Loc·Loc 위주로 여러 유형이 섞여 | 24 / 20 | 24 / 20 | 일치 | True | results2/12_candidates.csv | 후보 24개 중 20개의 최다 불량 유형이 Edge-Loc 또는 Loc |

## 판단 문장

| id | size | sentence | same_direction | phrase_in_text | source |
|---|---|---|---|---|---|
| J-1 | 43x42 | 골라서 라벨했다는 신호는 보이지 않는다 | True | True | results2/15_judgement.md |
| J-2 | 44x41 | 불량 칩 비율로 보면 라벨 밖에 불량이 몰려 있다는 신호는 없다 | True | True | results2/15_judgement.md |
| J-3 | 41x41 | 라벨이 Edge-Ring lot 쪽에 치우쳤을 가능성이 있다 | True | True | results2/15_judgement.md |
| J-4 | 25x27 | 이 숫자만으로는 실제 경향과 구분되지 않는다 | True | True | results2/15_judgement.md |
| J-5 | 63x62 | 불량이 적은 웨이퍼가 라벨 밖에 더 남아 있어, 라벨이 Edge-Ring이 뚜렷한 lot 쪽에 치우쳤을 가능성이 있다 | True | True | results2/12_edgering_sizes.csv (Q1 0.0497 vs 0.1222, 판단 파일 없음) |

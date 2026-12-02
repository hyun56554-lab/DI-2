# Hotel California · 호텔 예약 취소 분석 (프로젝트 #1)

> 어떤 예약에 먼저 손을 써야 취소 손실을 줄일 수 있을까? 포르투갈 호텔 2곳(리스본 City · 알가르브 Resort)의 예약 데이터로, 예약 순간의 정보만으로 취소 위험과 손실을 줄 세워 확인 연락 · 보증금 · 오버부킹 대상을 정한다.

팀: 조현수(팀장) · 박소영 · 박근아 · 조상완

결과 수치와 해석은 발표자료와 각 노트북 출력에 있다. 이 문서는 **같은 결과를 다시 얻는 방법**만 다룬다.

---

## 1. 실행 환경

| 항목 | 버전 |
| :---- | :---- |
| Python | 3.12.11 |
| pandas | 2.3.1 |
| numpy | 2.0.1 |
| scikit-learn | 1.9.1 |
| lightgbm | 4.7.0 (City) |
| catboost | 1.2.10 (Resort) |
| scipy | 1.18.1 |
| statsmodels | 0.15.0 |
| matplotlib | 3.11.2 |
| pyarrow | 26.0.0 |
| jinja2 | 3.1.6 |
| koreanize-matplotlib | PART 3 한글 글꼴 |

```sh
pip install pandas numpy scikit-learn lightgbm catboost scipy statsmodels matplotlib pyarrow jinja2 koreanize-matplotlib
```

pandas 3.0 · Python 3.13에서도 같은 결과를 확인했다.

한글 글꼴: PART 3은 `koreanize-matplotlib`, City PART 4는 `Malgun Gothic` · `AppleGothic` · `NanumGothic` · `Noto Sans CJK KR` 중 설치된 것을 자동으로 쓴다.

## 2. 데이터 받기

- 데이터: **Hotel Booking Demand** (António, de Almeida & Nunes, 2019, *Data in Brief* 22, 41–49, [DOI](https://doi.org/10.1016/j.dib.2018.11.126), CC BY 4.0)
- 파일: `hotel_bookings.csv` (119,390행 × 32열) → `data/raw/hotel_bookings.csv`에 넣는다 (없으면 두 노트북의 PART 1이 Kaggle · 공개 사본에서 자동으로 내려받는다)
- 같은 파일인지 확인 (SHA-256):

```
7c2ae42a7353905ea136e5c2287f17c92c5435826598bfbb8491c6f0c7b1fc06
```

```sh
# Windows PowerShell
Get-FileHash .\data\raw\hotel_bookings.csv -Algorithm SHA256
# Mac / Linux
shasum -a 256 data/raw/hotel_bookings.csv
```

외부 데이터 · 웹 스크래핑은 사용하지 않는다.

## 3. 폴더 구조

```
hotel_california/
├─ README.md
├─ HotelCalifornia_City_통합_01-04.ipynb      ← City 노트북 (PART 1~4)
├─ HotelCalifornia_Resort_통합_01-05.ipynb    ← Resort 노트북 (PART 1~5)
├─ data/
│  ├─ raw/hotel_bookings.csv                  ← 직접 받아 넣는다 (없으면 PART 1이 자동으로 받음)
│  └─ processed/                              ← PART 1이 만든다
│     ├─ hotels_clean.parquet
│     ├─ feature_lists.json                   (입력 변수 26개 · 누수 변수 16개 · 기간 규칙)
│     ├─ data_manifest.json                   (같은 데이터인지 확인용 요약)
│     ├─ decision_log.csv                     (전처리 판단 기록)
│     └─ eda_summary.json                     ← PART 2가 만든다
├─ reports/                                   ← PART 3 검정 결과 표 · Resort PART 4 기준 모델 표
│  └─ figures/                                ← PART 2 · 3 그림
└─ outputs/model/
   ├─ 04_model_3Folds/                        ← City PART 4 결과 (freeze.json 포함)
   └─ resort_*.csv                            ← Resort PART 5 결과 7개 (교차검증 · 평가 점수 · 95% 구간 · 계절별 · 정책 · 오버부킹 · 예측 확률)
```

## 4. 실행 방법

노트북은 **호텔별로 1개씩, 모두 2개**다. 각 노트북은 전처리부터 최종 평가까지 혼자서 끝까지 돈다. `hotel_california/` 폴더에서 열고 `Kernel → Restart & Run All` 한 번이면 된다 (상대 경로 사용).

| 노트북 | 파트 | 걸리는 시간 (참고) |
| :---- | :---- | :---- |
| `HotelCalifornia_City_통합_01-04.ipynb` | PART 1 전처리 → 2 탐색 분석 → 3 통계 검정 → 4 City 모델 (교차검증 → 동결 → 평가 1회 · 정책) | 약 2분 |
| `HotelCalifornia_Resort_통합_01-05.ipynb` | PART 1 전처리 → 2 탐색 분석 → 3 통계 검정 → 4 Resort 기준 모델 → 5 Resort 최종 모델 E (평가 1회 · 정책) | 약 4~15분 (CatBoost, 컴퓨터에 따라 다름) |

- PART 1~3(전처리 · 탐색 · 통계)은 두 노트북에 똑같이 들어 있다. 어느 노트북으로 돌려도 같은 결과가 나온다.
- 두 노트북은 서로의 결과를 읽지 않는다. 순서는 상관없다.
- Resort 노트북 맨 앞 '환경 점검' 셀은 없는 패키지를 자동으로 설치한다.
- 자주 생기는 문제: `The '.style' accessor requires jinja2` → `python -m pip install jinja2`

## 5. 제대로 돌았는지 확인하는 법

PART 2 · 3 · 4의 처음 출력이 아래와 같으면 같은 데이터다 (환불불가를 뺀 모델용 행 수).

```
City Hotel    train:  31,189행 × 26열, 취소율 27.57%
City Hotel    test :  35,102행 × 26열, 취소율 33.13%
Resort Hotel  train:  19,494행 × 26열, 취소율 22.28%
Resort Hotel  test :  18,832행 × 26열, 취소율 27.22%
```

| 노트북 · 파트 | 확인할 것 |
| :---- | :---- |
| 두 노트북 PART 1 | 팀 기준값 검증표가 모두 '일치' |
| City PART 4 · Resort PART 5 | 평가 표의 숫자가 발표자료 모델 장(City · Resort)의 숫자와 같은지 |

**평가 기간은 모델을 고르는 데 쓰지 않는다.** 노트북을 다시 실행하면 이미 동결된 모델의 평가를 재현할 뿐이다. 그 결과를 보고 모델이나 설정을 바꾸지 않는다. CatBoost는 CPU에 따라 소수점 끝자리가 아주 조금 다를 수 있다.

## 6. 분석 규칙 (재현할 때 바꾸지 않는 것)

| 항목 | City | Resort |
| :---- | :---- | :---- |
| 기간 | 학습 2015-07 ~ 2016-08 (14개월) · 평가 2016-09 ~ 2017-08 (12개월), 도착일 기준 | 같음 |
| 교차검증 | 시간순 3회 (확장 창): 겨울 2015-12 ~ 02 · 봄 2016-03 ~ 05 · 여름 2016-06 ~ 08 | 같음 |
| 모델 대상 | 환불불가 예약 제외 | 같음 |
| 입력 변수 | 공통 26개 + 주요 여행사 여부 | 공통 26개 + 여행사 ID · 같은 날 묶음 · 도착 추세 등 |
| 최종 모델 | LightGBM (M3) | 로지스틱(S) · CatBoost(H) 확률의 0.5 : 0.5 평균 (E) |
| 비교 기준 | 리드타임 순위 | 리드타임 + Isotonic 회귀 |
| 확률 보정 | Platt (교차검증 예측으로 맞춤) | 사용 안 함 |
| 판정 | 평가 기간 PR-AUC 차이(모델 − 리드타임) 95% 구간 > 0 | 같음 |
| 신뢰구간 | 도착 주 단위 묶음 부트스트랩 500회 | `dup_group_id` 단위 부트스트랩 1,000회 |
| 무작위 고정 | `random_state = 42` | CatBoost 시드 42 · 7 · 2026 평균 |

통계 검정(PART 3)은 학습 기간만 쓴다. 확인 검정 8개는 Bonferroni 0.00625, 탐색 검정은 Holm 보정.

## 7. 발표자료 숫자의 출처

| 발표 장 | 노트북 | 저장 위치 |
| :---- | :---- | :---- |
| 비즈니스 상황 · 데이터 개요 | PART 1 · 2 | `data/processed/` |
| 발견 (가설 검정 · 손님 유형) | PART 3 | `reports/` · `reports/figures/` |
| 모델 · 인사이트 · 제언 | City PART 4 · Resort PART 4 · 5 | `outputs/model/04_model_3Folds/` (City) · `outputs/model/resort_*.csv` (Resort) |

## 8. 재현할 때 알아둘 한계

전체 한계와 해석은 발표자료 '한계 및 후속'(16쪽)에 있다.

1. **관찰 데이터다.** 모델 점수와 검정 결과는 위험 신호이지 원인이 아니다. 확인 연락 · 보증금이 취소를 실제로 줄이는지는 실험으로 확인해야 한다.
2. **호텔 2곳 · 포르투갈 · 2015-07 ~ 2017-08 데이터다.** 다른 지역 · 다른 호텔 유형이나 지금 시점에 그대로 적용된다는 보장이 없다.
3. **예약 번호가 없다.** 원본 32개 열이 완전히 같은 행이 단체 예약인지 중복 입력인지 구분할 수 없어, 삭제하지 않고 `dup_group_id` 묶음으로 처리했다.
4. **노쇼는 취소에 포함된다.** 정답(`is_canceled`)은 취소와 노쇼를 함께 1로 센다. 둘은 대응 방법이 다를 수 있다.
5. **누수 변수는 자동으로 빠지지만 완전하지 않다.** 데이터는 예약의 마지막 상태를 기록한 것이라, 남은 변수에도 예약 뒤 수정된 값이 섞여 있을 수 있다. Resort의 같은 날 묶음 변수는 예약 순간에 알 수 있는지 확인하지 못했다.
6. **평가 기간의 취소율이 학습 기간보다 높다.** 순위 지표는 영향을 덜 받지만 예측 확률은 실제보다 낮게 나온다.
7. **금액은 추정이고 비용은 가정이다.** 놓친 매출(`adr × 숙박일수`), 손실 무게, 오버부킹 비용은 데이터에 없는 가정값이다.
8. **정책을 쓰면 데이터가 바뀐다.** 보증금이나 확인 연락을 시작하면 손님 행동이 달라져 과거 데이터로 배운 패턴이 맞지 않게 될 수 있다.
9. **두 호텔의 PR-AUC는 바로 비교하지 않는다.** 취소율과 구현이 다르다. 각 호텔의 리드타임 기준 대비 개선만 해석한다.
10. **패키지 버전이 다르면 숫자가 조금 달라질 수 있다.** 특히 LightGBM · CatBoost 버전이 다르면 선택 설정이 바뀔 수 있다.

## 9. 용어

| 용어 | 뜻 |
| :---- | :---- |
| 공통 시작 코드 | PART 1 마지막 셀. PART 2 이후가 똑같이 복사해 같은 데이터와 규칙을 읽는다 |
| 누수 변수 | 예약 순간에는 알 수 없는 값(예: 배정 객실). 모델에서 뺀다 |
| 환불불가 | `deposit_type = Non Refund`. 모델에서 제외 |
| 동결 | 평가 전에 모델 · 설정 · 판정 기준을 파일로 저장해 결과를 본 뒤 바꿀 수 없게 하는 것 |
| `dup_group_id` | 원본 32개 열이 완전히 같은 행들의 묶음. 삭제하지 않고 한 덩어리로 오차를 계산한다 |
| PR-AUC | 취소 예약을 얼마나 위쪽에 모아 줄 세우는지 (0 ~ 1). 판정 지표 |

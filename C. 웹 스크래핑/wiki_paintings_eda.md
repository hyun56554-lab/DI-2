# 미술 시장 최고가 그림 EDA

**큰 질문: 미술 시장 최고가 그림은 누구의 것이고, 누구에게 팔렸나?**

데이터: `wiki_paintings_raw.csv` (위키백과 *List of most expensive paintings* 표를 스크래핑한 원본)

| 단계 | 내용 |
|---|---|
| 0. 준비 | 라이브러리, 맑은 고딕 폰트 |
| 1. 불러오기 | 원본 확인 |
| 2. 정제 | 언어 표시 삭제 → `artist_clean` → `adjusted_musd`·`is_approx`·`is_minimum` → `sale_type` → `sale_year` |
| 3. 코딩 | `artist_gender`(작가 성별), `buyer_type`(구매자 유형) — **검토용 표 포함** |
| 4. EDA | ① 성별 ② 작가 상위 10명 ③ 구매자 유형 ④ 거래 방식별 가격 |
| 5. 정리 | 큰 질문에 대한 답 |

## 0. 준비 — 라이브러리와 한글 폰트


```python
import re

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 그래프 한글 폰트: 맑은 고딕 (Windows 기본 폰트)
plt.rcParams['font.family'] = 'Malgun Gothic'
# 한글 폰트에서 마이너스(-) 기호가 깨지는 것 방지
plt.rcParams['axes.unicode_minus'] = False

# 표가 잘리지 않도록 출력 옵션 조정
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', 200)
pd.set_option('display.width', 200)
```

## 1. 데이터 불러오기

원본은 그대로 두고(`raw`), 복사본(`df`)에 정제 결과를 새 열로 쌓아 갑니다.


```python
# 원본 CSV 불러오기
raw = pd.read_csv('wiki_paintings_raw.csv')

# 원본은 보존하고 복사본으로 작업
df = raw.copy()

print('행, 열:', df.shape)
df.head()
```

    행, 열: (127, 10)
    




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Adjusted (million USD)</th>
      <th>Original (million USD)</th>
      <th>Name</th>
      <th>Artist</th>
      <th>Year</th>
      <th>Date of sale</th>
      <th>Rank at sale</th>
      <th>Seller</th>
      <th>Buyer</th>
      <th>Auction house</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>$ 591.5</td>
      <td>$450.3</td>
      <td>Salvator Mundi</td>
      <td>Leonardo da Vinci (attribution disputed)</td>
      <td>c. 1500</td>
      <td>November 15, 2017</td>
      <td>1.0</td>
      <td>Dmitry Rybolovlev</td>
      <td>Badr bin Abdullah Al Saud</td>
      <td>Christie's , New York</td>
    </tr>
    <tr>
      <th>1</th>
      <td>~$ 407</td>
      <td>~$300</td>
      <td>Interchange</td>
      <td>Willem de Kooning</td>
      <td>1955</td>
      <td>September 2015</td>
      <td>1.0</td>
      <td>David Geffen Foundation</td>
      <td>Kenneth C. Griffin</td>
      <td>Private sale</td>
    </tr>
    <tr>
      <th>2</th>
      <td>$ 358 +</td>
      <td>$250 +</td>
      <td>The Card Players</td>
      <td>Paul Cézanne</td>
      <td>1892/93</td>
      <td>April 2011</td>
      <td>1.0</td>
      <td>George Embiricos</td>
      <td>State of Qatar</td>
      <td>Private sale</td>
    </tr>
    <tr>
      <th>3</th>
      <td>$ 285</td>
      <td>$210</td>
      <td>Nafea Faa Ipoipo (When Will You Marry?)</td>
      <td>Paul Gauguin</td>
      <td>1892</td>
      <td>September 2014</td>
      <td>2.0</td>
      <td>Rudolf Staechelin heirs</td>
      <td>State of Qatar</td>
      <td>Private sale</td>
    </tr>
    <tr>
      <th>4</th>
      <td>~$ 272</td>
      <td>~$200</td>
      <td>Number 17A</td>
      <td>Jackson Pollock</td>
      <td>1948</td>
      <td>September 2015</td>
      <td>4.0</td>
      <td>David Geffen Foundation</td>
      <td>Kenneth C. Griffin</td>
      <td>Private sale</td>
    </tr>
  </tbody>
</table>
</div>




```python
# 열별 자료형과 결측치 확인 — 가격·날짜가 모두 문자열이라 그대로는 계산할 수 없음
df.info()
```

    <class 'pandas.DataFrame'>
    RangeIndex: 127 entries, 0 to 126
    Data columns (total 10 columns):
     #   Column                  Non-Null Count  Dtype  
    ---  ------                  --------------  -----  
     0   Adjusted (million USD)  127 non-null    str    
     1   Original (million USD)  127 non-null    str    
     2   Name                    127 non-null    str    
     3   Artist                  127 non-null    str    
     4   Year                    127 non-null    str    
     5   Date of sale            127 non-null    str    
     6   Rank at sale            51 non-null     float64
     7   Seller                  111 non-null    str    
     8   Buyer                   79 non-null     str    
     9   Auction house           127 non-null    str    
    dtypes: float64(1), str(9)
    memory usage: 10.1 KB
    

## 2. 정제

### 2-1. 언어 표시 `[ de ]` 지우기 (모든 열)

**기준**: 대괄호 안에 영문 소문자 2~3글자만 있는 `[ de ]`, `[ sv ]`, `[ zh ]` 형태를 삭제하고 앞뒤 공백을 정리합니다.

**이유**: 위키백과에서 "다른 언어판 문서 링크" 표시가 스크래핑할 때 글자로 딸려 들어온 것입니다.
이름의 일부가 아니므로 남겨 두면 `Untitled`와 `Untitled [ de ]`처럼 같은 값이 다르게 집계됩니다.


```python
# 언어 표시 패턴: '[' + 공백(선택) + 영문 소문자 2~3자 + 공백(선택) + ']'
LANG_TAG = r'\s*\[\s*[a-z]{2,3}\s*\]'

changed = []  # (열, 정제 전, 정제 후) 기록
for col in df.columns:
    s = df[col]
    # 문자열 열만 대상 (pandas 버전에 따라 dtype이 object 또는 str)
    if not pd.api.types.is_string_dtype(s):
        continue
    mask = s.str.contains(LANG_TAG, regex=True, na=False)
    for before in s[mask]:
        changed.append((col, before, re.sub(LANG_TAG, '', before).strip()))
    # 실제로 지우기
    df[col] = s.str.replace(LANG_TAG, '', regex=True).str.strip()

print(f'언어 표시 삭제: {len(changed)}건')
pd.DataFrame(changed, columns=['열', '정제 전', '정제 후'])
```

    언어 표시 삭제: 9건
    




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>열</th>
      <th>정제 전</th>
      <th>정제 후</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Name</td>
      <td>False Start [ de ]</td>
      <td>False Start</td>
    </tr>
    <tr>
      <th>1</th>
      <td>Name</td>
      <td>Ten Views Of Lingbi Rock [ zh ]</td>
      <td>Ten Views Of Lingbi Rock</td>
    </tr>
    <tr>
      <th>2</th>
      <td>Name</td>
      <td>Untitled [ de ]</td>
      <td>Untitled</td>
    </tr>
    <tr>
      <th>3</th>
      <td>Name</td>
      <td>1949-A-No. 1 [ de ]</td>
      <td>1949-A-No. 1</td>
    </tr>
    <tr>
      <th>4</th>
      <td>Name</td>
      <td>Blossoming Meadow [ de ]</td>
      <td>Blossoming Meadow</td>
    </tr>
    <tr>
      <th>5</th>
      <td>Seller</td>
      <td>Jacques Koerfer [ de ] heirs</td>
      <td>Jacques Koerfer heirs</td>
    </tr>
    <tr>
      <th>6</th>
      <td>Seller</td>
      <td>Fredrik Roos [ sv ]</td>
      <td>Fredrik Roos</td>
    </tr>
    <tr>
      <th>7</th>
      <td>Seller</td>
      <td>WestSpiel [ de ]</td>
      <td>WestSpiel</td>
    </tr>
    <tr>
      <th>8</th>
      <td>Seller</td>
      <td>Anna-Maria [ de ] and Stephen Kellen Foundation</td>
      <td>Anna-Maria and Stephen Kellen Foundation</td>
    </tr>
  </tbody>
</table>
</div>



### 2-2. 작가명 괄호 떼기 → `artist_clean`

**기준**: `Artist`에서 괄호와 그 안의 내용(예: `(attribution disputed)`)을 지워 `artist_clean`을 만듭니다. 원본 `Artist` 열은 그대로 둡니다.

**이유**: 괄호 안은 "작가 귀속에 이견이 있다"는 **설명**이지 이름이 아닙니다.
그대로 두면 `Leonardo da Vinci`와 `Leonardo da Vinci (attribution disputed)`가 다른 작가로 세어집니다.


```python
# 괄호(와 앞 공백)를 지운 작가명
df['artist_clean'] = df['Artist'].str.replace(r'\s*\(.*?\)', '', regex=True).str.strip()

# 바뀐 행만 확인
df.loc[df['Artist'] != df['artist_clean'], ['Name', 'Artist', 'artist_clean']]
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Name</th>
      <th>Artist</th>
      <th>artist_clean</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Salvator Mundi</td>
      <td>Leonardo da Vinci (attribution disputed)</td>
      <td>Leonardo da Vinci</td>
    </tr>
  </tbody>
</table>
</div>



### 2-3. 가격 → `adjusted_musd`, `is_approx`, `is_minimum`

`Adjusted (million USD)`는 **물가를 반영해 현재 가치로 환산한 가격**(백만 달러)입니다.
1987년 거래와 2022년 거래를 같은 기준에서 비교할 수 있어 이후 모든 가격 분석에 이 열을 씁니다.

| 원본 예시 | `adjusted_musd` | 표시 열 |
|---|---|---|
| `$ 591.5` | 591.5 | — |
| `~$ 407` | 407 | `is_approx = True` (추정가) |
| `$ 358 +` | 358 | `is_minimum = True` (최소 금액, 실제는 더 높음) |

**기준**: 문자열에서 **처음 나오는 숫자** 하나만 꺼냅니다. `~`가 있으면 `is_approx`, `+`가 있으면 `is_minimum`을 True로 둡니다.

**이유**: `~`와 `+`는 "정확한 금액이 아니다"라는 정보입니다. 숫자만 남기면 이 사실이 사라지므로 별도 열로 기록해,
결과를 해석할 때 주의하거나 필요하면 정확한 값만 골라 분석할 수 있게 합니다.


```python
ADJ = 'Adjusted (million USD)'

def first_number(text):
    """문자열에서 처음 나오는 숫자 하나를 float으로 반환. 없으면 NaN."""
    if pd.isna(text):
        return np.nan
    m = re.search(r'\d+(?:\.\d+)?', str(text))
    return float(m.group()) if m else np.nan

# 숫자 열
df['adjusted_musd'] = df[ADJ].apply(first_number)

# 특수 기호 표시
df['is_approx'] = df[ADJ].str.contains('~', regex=False)
df['is_minimum'] = df[ADJ].str.contains('+', regex=False)

# 원본이 '$ 숫자' 형태가 아니었던 행만 확인
plain = df[ADJ].str.fullmatch(r'\$ ?\d+(?:\.\d+)?')
df.loc[~plain, ['Name', ADJ, 'adjusted_musd', 'is_approx', 'is_minimum']]
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Name</th>
      <th>Adjusted (million USD)</th>
      <th>adjusted_musd</th>
      <th>is_approx</th>
      <th>is_minimum</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>1</th>
      <td>Interchange</td>
      <td>~$ 407</td>
      <td>407.0</td>
      <td>True</td>
      <td>False</td>
    </tr>
    <tr>
      <th>2</th>
      <td>The Card Players</td>
      <td>$ 358 +</td>
      <td>358.0</td>
      <td>False</td>
      <td>True</td>
    </tr>
    <tr>
      <th>4</th>
      <td>Number 17A</td>
      <td>~$ 272</td>
      <td>272.0</td>
      <td>True</td>
      <td>False</td>
    </tr>
    <tr>
      <th>40</th>
      <td>Anna's Light</td>
      <td>$ 146.1 +</td>
      <td>146.1</td>
      <td>False</td>
      <td>True</td>
    </tr>
    <tr>
      <th>81</th>
      <td>Darmstadt Madonna</td>
      <td>~$ 107</td>
      <td>107.0</td>
      <td>True</td>
      <td>False</td>
    </tr>
  </tbody>
</table>
</div>



### 2-4. 거래 방식 → `sale_type`

**기준**: `Auction house`가 `Private sale`로 시작하면 **개인 거래**, 그 밖은 **경매**.

**이유**: `Private sale`, `Private sale via Christie's`, `Private sale, estimated price`처럼 뒤에 붙는 말이 제각각이지만
모두 "공개 경매가 아닌 거래"라는 점은 같습니다. 경매사가 중개한 경우(`via Christie's`)도 공개 경매에 부쳐진 것이 아니므로 개인 거래로 봅니다.


```python
# 'Private sale'로 시작하면 개인 거래, 아니면 경매
df['sale_type'] = np.where(df['Auction house'].str.startswith('Private sale', na=False), '개인 거래', '경매')

# 원본 표기별로 어떻게 분류됐는지 확인
df.groupby(['sale_type', 'Auction house']).size().rename('건수').to_frame()
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th>건수</th>
    </tr>
    <tr>
      <th>sale_type</th>
      <th>Auction house</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="14" valign="top">개인 거래</th>
      <th>Private sale</th>
      <td>19</td>
    </tr>
    <tr>
      <th>Private sale via Acquavella Galleries Inc., New York</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Christie's</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Christoph Graf Douglas</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Hervé Aaron</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Larry Gagosian</th>
      <td>3</td>
    </tr>
    <tr>
      <th>Private sale via Philippe Ségalot</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Richard Gray</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Richard Gray.</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Sotheby's</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Steven Mazoh</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Thomas Ammann , Fine Art Zurich</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Private sale via Yves Bouvier</th>
      <td>3</td>
    </tr>
    <tr>
      <th>Private sale, estimated price</th>
      <td>1</td>
    </tr>
    <tr>
      <th rowspan="15" valign="top">경매</th>
      <th>Beijing Poly Auction</th>
      <td>3</td>
    </tr>
    <tr>
      <th>Binoche et Godeau Paris</th>
      <td>1</td>
    </tr>
    <tr>
      <th>China Guardian Auctions</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Christie's , New York</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Christie's, London</th>
      <td>4</td>
    </tr>
    <tr>
      <th>Christie's, New York</th>
      <td>43</td>
    </tr>
    <tr>
      <th>Christie's, New York.</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Christie’s, New York</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Philips, New York</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Phillips de Pury &amp; Company</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Sotheby's , New York</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Sotheby's, Hong Kong</th>
      <td>1</td>
    </tr>
    <tr>
      <th>Sotheby's, London</th>
      <td>4</td>
    </tr>
    <tr>
      <th>Sotheby's, New York</th>
      <td>27</td>
    </tr>
    <tr>
      <th>Sotheby's, New York.</th>
      <td>1</td>
    </tr>
  </tbody>
</table>
</div>



### 2-5. 거래 연도 → `sale_year`

**기준**: `Date of sale`에서 **4자리 연도**만 꺼냅니다.

**이유**: `November 15, 2017`, `September 2015`, `2013`처럼 형식이 섞여 있어 날짜형으로 한 번에 바꾸면 일부가 실패합니다.
연도는 모든 형식에 들어 있으므로 연도만 꺼내는 것이 단순하고 손실이 없습니다.


```python
# 4자리 연도 추출 → 정수(결측 허용 Int64)
df['sale_year'] = pd.to_numeric(df['Date of sale'].str.extract(r'(\d{4})')[0], errors='coerce').astype('Int64')

# 형식이 서로 다른 예시
df.drop_duplicates(subset='sale_year')[['Date of sale', 'sale_year']].head(6)
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Date of sale</th>
      <th>sale_year</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>November 15, 2017</td>
      <td>2017</td>
    </tr>
    <tr>
      <th>1</th>
      <td>September 2015</td>
      <td>2015</td>
    </tr>
    <tr>
      <th>2</th>
      <td>April 2011</td>
      <td>2011</td>
    </tr>
    <tr>
      <th>3</th>
      <td>September 2014</td>
      <td>2014</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2013</td>
      <td>2013</td>
    </tr>
    <tr>
      <th>7</th>
      <td>February 1, 2016</td>
      <td>2016</td>
    </tr>
  </tbody>
</table>
</div>



### 2-6. 정제 점검 — 숫자로 못 바꾼 값

새로 만든 숫자 열(`adjusted_musd`, `sale_year`)이 비어 있는 행을 출력합니다. 0개면 모두 정상 변환된 것입니다.


```python
num_cols = ['adjusted_musd', 'sale_year']
print(df[num_cols].isna().sum().to_string())

failed = df[df[num_cols].isna().any(axis=1)]
print(f'\n변환 실패 행: {len(failed)}개')
if len(failed):
    display(failed[[ADJ, 'Date of sale'] + num_cols])
else:
    print('→ 모든 값이 숫자로 변환되었습니다.')
```

    adjusted_musd    0
    sale_year        0
    
    변환 실패 행: 0개
    → 모든 값이 숫자로 변환되었습니다.
    

## 3. 코딩

### 3-1. 작가 성별 → `artist_gender`

**기준**: 작가 한 명당 한 번씩 성별을 코딩합니다(남성 / 여성 / 미상).
작품 행마다 코딩하지 않고 **작가 목록 → 사전(dict)** 으로 만든 뒤 `map`으로 붙입니다.
사전에 없는 작가는 자동으로 **미상**이 됩니다.

**이유**: 같은 작가가 여러 행에 나오므로 작가 단위로 한 번만 정하면 일관성이 보장되고, 검토도 작가 수(43명)만큼만 하면 됩니다.
코딩 근거는 각 작가의 널리 알려진 전기 정보입니다.

> **검토 요청**: 아래 표의 `비고`에 '확인 권장'이 붙은 작가는 상대적으로 덜 알려져 있어 직접 확인해 주세요.
> 수정이 필요하면 `GENDER` 사전의 값만 바꾸고 다시 실행하면 됩니다.


```python
# 작가별 성별 코딩 사전 (작가명은 artist_clean 기준)
GENDER = {
    'Amedeo Modigliani': '남성',   'Andy Warhol': '남성',         'Barnett Newman': '남성',
    'Claude Monet': '남성',        'Clyfford Still': '남성',      'Cy Twombly': '남성',
    'David Hockney': '남성',       'Edvard Munch': '남성',        'Edward Hopper': '남성',
    'Fernand Léger': '남성',       'Francis Bacon': '남성',       'Georges Seurat': '남성',
    'Gustav Klimt': '남성',        'Hans Holbein': '남성',        'Henri Matisse': '남성',
    'Jackson Pollock': '남성',     'Jasper Johns': '남성',        'Jean-Michel Basquiat': '남성',
    'Kazimir Malevich': '남성',    'Leonardo da Vinci': '남성',   'Lucian Freud': '남성',
    'Mark Rothko': '남성',         'Pablo Picasso': '남성',       'Paul Cézanne': '남성',
    'Paul Gauguin': '남성',        'Peter Paul Rubens': '남성',   'Pierre-Auguste Renoir': '남성',
    'Pontormo': '남성',            'Qi Baishi': '남성',           'Rembrandt': '남성',
    'René Magritte': '남성',       'Robert Rauschenberg': '남성', 'Roy Lichtenstein': '남성',
    'Sandro Botticelli': '남성',   'Thomas Eakins': '남성',       'Titian': '남성',
    'Vincent van Gogh': '남성',    'Wang Meng': '남성',           'Wang Shaofei': '남성',
    'Willem de Kooning': '남성',   'Wu Bin': '남성',              'Zao Wou-Ki': '남성',
    'Édouard Manet': '남성',
}
# 덜 알려져 있어 사용자가 직접 확인하면 좋은 작가
CHECK = {'Wang Shaofei'}

# 사전에 없는 작가는 '미상'
df['artist_gender'] = df['artist_clean'].map(GENDER).fillna('미상')
```


```python
# 검토용 표: 작가 이름 / 코딩 결과 / 데이터 속 작품 수 / 비고
gender_review = (df.groupby('artist_clean')
                   .agg(artist_gender=('artist_gender', 'first'), 작품수=('Name', 'size'))
                   .reset_index()
                   .rename(columns={'artist_clean': '작가'}))
gender_review['비고'] = np.where(gender_review['작가'].isin(CHECK), '확인 권장', '')

print(f'작가 {len(gender_review)}명 —', gender_review['artist_gender'].value_counts().to_dict())
gender_review
```

    작가 43명 — {'남성': 43}
    




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>작가</th>
      <th>artist_gender</th>
      <th>작품수</th>
      <th>비고</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Amedeo Modigliani</td>
      <td>남성</td>
      <td>4</td>
      <td></td>
    </tr>
    <tr>
      <th>1</th>
      <td>Andy Warhol</td>
      <td>남성</td>
      <td>9</td>
      <td></td>
    </tr>
    <tr>
      <th>2</th>
      <td>Barnett Newman</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>3</th>
      <td>Claude Monet</td>
      <td>남성</td>
      <td>5</td>
      <td></td>
    </tr>
    <tr>
      <th>4</th>
      <td>Clyfford Still</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>5</th>
      <td>Cy Twombly</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>6</th>
      <td>David Hockney</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>7</th>
      <td>Edvard Munch</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>8</th>
      <td>Edward Hopper</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>9</th>
      <td>Fernand Léger</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>10</th>
      <td>Francis Bacon</td>
      <td>남성</td>
      <td>5</td>
      <td></td>
    </tr>
    <tr>
      <th>11</th>
      <td>Georges Seurat</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>12</th>
      <td>Gustav Klimt</td>
      <td>남성</td>
      <td>7</td>
      <td></td>
    </tr>
    <tr>
      <th>13</th>
      <td>Hans Holbein</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>14</th>
      <td>Henri Matisse</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>15</th>
      <td>Jackson Pollock</td>
      <td>남성</td>
      <td>3</td>
      <td></td>
    </tr>
    <tr>
      <th>16</th>
      <td>Jasper Johns</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>17</th>
      <td>Jean-Michel Basquiat</td>
      <td>남성</td>
      <td>4</td>
      <td></td>
    </tr>
    <tr>
      <th>18</th>
      <td>Kazimir Malevich</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>19</th>
      <td>Leonardo da Vinci</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>20</th>
      <td>Lucian Freud</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>21</th>
      <td>Mark Rothko</td>
      <td>남성</td>
      <td>9</td>
      <td></td>
    </tr>
    <tr>
      <th>22</th>
      <td>Pablo Picasso</td>
      <td>남성</td>
      <td>18</td>
      <td></td>
    </tr>
    <tr>
      <th>23</th>
      <td>Paul Cézanne</td>
      <td>남성</td>
      <td>4</td>
      <td></td>
    </tr>
    <tr>
      <th>24</th>
      <td>Paul Gauguin</td>
      <td>남성</td>
      <td>4</td>
      <td></td>
    </tr>
    <tr>
      <th>25</th>
      <td>Peter Paul Rubens</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>26</th>
      <td>Pierre-Auguste Renoir</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>27</th>
      <td>Pontormo</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>28</th>
      <td>Qi Baishi</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>29</th>
      <td>Rembrandt</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>30</th>
      <td>René Magritte</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>31</th>
      <td>Robert Rauschenberg</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>32</th>
      <td>Roy Lichtenstein</td>
      <td>남성</td>
      <td>2</td>
      <td></td>
    </tr>
    <tr>
      <th>33</th>
      <td>Sandro Botticelli</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>34</th>
      <td>Thomas Eakins</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>35</th>
      <td>Titian</td>
      <td>남성</td>
      <td>3</td>
      <td></td>
    </tr>
    <tr>
      <th>36</th>
      <td>Vincent van Gogh</td>
      <td>남성</td>
      <td>11</td>
      <td></td>
    </tr>
    <tr>
      <th>37</th>
      <td>Wang Meng</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>38</th>
      <td>Wang Shaofei</td>
      <td>남성</td>
      <td>1</td>
      <td>확인 권장</td>
    </tr>
    <tr>
      <th>39</th>
      <td>Willem de Kooning</td>
      <td>남성</td>
      <td>5</td>
      <td></td>
    </tr>
    <tr>
      <th>40</th>
      <td>Wu Bin</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>41</th>
      <td>Zao Wou-Ki</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
    <tr>
      <th>42</th>
      <td>Édouard Manet</td>
      <td>남성</td>
      <td>1</td>
      <td></td>
    </tr>
  </tbody>
</table>
</div>



### 3-2. 구매자 유형 → `buyer_type`

**기준**: `Buyer` 원문에 아래 키워드 규칙을 **위에서부터 차례로** 적용해 처음 걸린 유형으로 분류합니다.

| 순서 | 유형 | 키워드 |
|---|---|---|
| 0 | 미상 | `Buyer`가 빈칸 |
| 1 | 국가·왕족 | State of, Sheikh, bin, Al Thani, Al Saud |
| 2 | 미술관·공공기관 | Museum, Rijksmuseum, Getty, National Galleries, Louvre |
| 3 | 기업 | Co, Corp, company, Holdings, TV |
| 4 | 익명 | Anonymous, Private collector, Unidentified, collector |
| 5 | 개인 | 위 어디에도 안 걸린 나머지 |

**매칭 방식과 이유**
- **대소문자 무시 + 단어 단위(`\b`) 매칭**: 짧은 키워드를 부분 문자열로 찾으면 오분류가 생깁니다.
  예) `Co` → `Steven A. **Co**hen`이 기업으로, `bin` → `Ro**bin**` 같은 이름이 왕족으로 잡힘.
  단어 경계를 걸면 `Hunan TV & Broadcast Intermediary Co`의 `Co`만 잡힙니다.
- `Al Thani`는 `Al-Thani`처럼 하이픈 표기도 함께 잡도록 공백/하이픈을 모두 허용합니다.
- **순서가 중요**: 한 원문이 여러 유형에 걸릴 수 있으므로 더 구체적인 유형(국가·왕족, 기관)을 먼저 적용합니다.
- `(suspected)`(추정) 표시는 유형 판단에 영향을 주지 않으므로 그대로 둡니다. 예) `The State of Qatar (suspected)` → 국가·왕족.

규칙이 자동 분류이므로 **원문과 결과를 나란히 놓은 검토표**를 아래에 둡니다. 어떤 키워드에 걸렸는지(`matched`)도 함께 보여 줍니다.


```python
# (유형, 키워드 목록) — 위에서부터 차례로 적용
BUYER_RULES = [
    ('국가·왕족',       ['State of', 'Sheikh', 'bin', 'Al[ -]Thani', 'Al Saud']),
    ('미술관·공공기관', ['Museum', 'Rijksmuseum', 'Getty', 'National Galleries', 'Louvre']),
    ('기업',            ['Co', 'Corp', 'company', 'Holdings', 'TV']),
    ('익명',            ['Anonymous', 'Private collector', 'Unidentified', 'collector']),
]

def classify_buyer(text):
    """Buyer 원문 → (유형, 걸린 키워드). 대소문자 무시, 단어 단위 매칭."""
    if pd.isna(text) or str(text).strip() == '':
        return '미상', ''
    for label, keywords in BUYER_RULES:
        for kw in keywords:
            m = re.search(rf'\b{kw}\b', text, flags=re.IGNORECASE)
            if m:
                return label, m.group()
    return '개인', ''

result = df['Buyer'].apply(classify_buyer)
df['buyer_type'] = result.str[0]
df['buyer_matched'] = result.str[1]   # 어떤 키워드에 걸렸는지 (검토용)
```


```python
# 검토용 표: Buyer 원문(중복 제거) / 분류 결과 / 걸린 키워드 / 등장 횟수
buyer_review = (df.assign(Buyer=df['Buyer'].fillna('(빈칸)'))
                  .groupby(['buyer_type', 'Buyer', 'buyer_matched'])
                  .size().rename('건수').reset_index()
                  .rename(columns={'buyer_matched': 'matched'}))

# 유형 순서대로 정렬
order = ['국가·왕족', '미술관·공공기관', '기업', '익명', '개인', '미상']
buyer_review['buyer_type'] = pd.Categorical(buyer_review['buyer_type'], categories=order, ordered=True)
buyer_review.sort_values(['buyer_type', '건수'], ascending=[True, False]).reset_index(drop=True)
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>buyer_type</th>
      <th>Buyer</th>
      <th>matched</th>
      <th>건수</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>국가·왕족</td>
      <td>State of Qatar</td>
      <td>State of</td>
      <td>3</td>
    </tr>
    <tr>
      <th>1</th>
      <td>국가·왕족</td>
      <td>Sheikh Hamad bin Khalifa Al-Thani</td>
      <td>Sheikh</td>
      <td>2</td>
    </tr>
    <tr>
      <th>2</th>
      <td>국가·왕족</td>
      <td>Badr bin Abdullah Al Saud</td>
      <td>bin</td>
      <td>1</td>
    </tr>
    <tr>
      <th>3</th>
      <td>국가·왕족</td>
      <td>Hamad bin Jassim bin Jaber Al Thani</td>
      <td>bin</td>
      <td>1</td>
    </tr>
    <tr>
      <th>4</th>
      <td>국가·왕족</td>
      <td>The State of Qatar (suspected)</td>
      <td>State of</td>
      <td>1</td>
    </tr>
    <tr>
      <th>5</th>
      <td>미술관·공공기관</td>
      <td>Getty Museum</td>
      <td>Museum</td>
      <td>3</td>
    </tr>
    <tr>
      <th>6</th>
      <td>미술관·공공기관</td>
      <td>National Galleries of Scotland &amp; National Gall...</td>
      <td>National Galleries</td>
      <td>2</td>
    </tr>
    <tr>
      <th>7</th>
      <td>미술관·공공기관</td>
      <td>Museum of Modern Art New York</td>
      <td>Museum</td>
      <td>1</td>
    </tr>
    <tr>
      <th>8</th>
      <td>미술관·공공기관</td>
      <td>Philadelphia Museum of Art</td>
      <td>Museum</td>
      <td>1</td>
    </tr>
    <tr>
      <th>9</th>
      <td>미술관·공공기관</td>
      <td>Rijksmuseum</td>
      <td>Rijksmuseum</td>
      <td>1</td>
    </tr>
    <tr>
      <th>10</th>
      <td>미술관·공공기관</td>
      <td>Rijksmuseum and Louvre</td>
      <td>Rijksmuseum</td>
      <td>1</td>
    </tr>
    <tr>
      <th>11</th>
      <td>기업</td>
      <td>Hunan TV &amp; Broadcast Intermediary Co</td>
      <td>Co</td>
      <td>1</td>
    </tr>
    <tr>
      <th>12</th>
      <td>기업</td>
      <td>Yasuo Goto, Yasuda Comp./Sompo Holdings</td>
      <td>Holdings</td>
      <td>1</td>
    </tr>
    <tr>
      <th>13</th>
      <td>익명</td>
      <td>Anonymous</td>
      <td>Anonymous</td>
      <td>4</td>
    </tr>
    <tr>
      <th>14</th>
      <td>익명</td>
      <td>Anonymous (private collection represented by a...</td>
      <td>Anonymous</td>
      <td>1</td>
    </tr>
    <tr>
      <th>15</th>
      <td>익명</td>
      <td>Anonymous buyer</td>
      <td>Anonymous</td>
      <td>1</td>
    </tr>
    <tr>
      <th>16</th>
      <td>익명</td>
      <td>Private collector</td>
      <td>Private collector</td>
      <td>1</td>
    </tr>
    <tr>
      <th>17</th>
      <td>익명</td>
      <td>Russian private collector</td>
      <td>private collector</td>
      <td>1</td>
    </tr>
    <tr>
      <th>18</th>
      <td>익명</td>
      <td>Taiwanese collector</td>
      <td>collector</td>
      <td>1</td>
    </tr>
    <tr>
      <th>19</th>
      <td>익명</td>
      <td>Unidentified buyer in China</td>
      <td>Unidentified</td>
      <td>1</td>
    </tr>
    <tr>
      <th>20</th>
      <td>개인</td>
      <td>Dmitry Rybolovlev</td>
      <td></td>
      <td>6</td>
    </tr>
    <tr>
      <th>21</th>
      <td>개인</td>
      <td>Steven A. Cohen</td>
      <td></td>
      <td>6</td>
    </tr>
    <tr>
      <th>22</th>
      <td>개인</td>
      <td>Kenneth C. Griffin</td>
      <td></td>
      <td>3</td>
    </tr>
    <tr>
      <th>23</th>
      <td>개인</td>
      <td>Ryoei Saito</td>
      <td></td>
      <td>2</td>
    </tr>
    <tr>
      <th>24</th>
      <td>개인</td>
      <td>Walter H. Annenberg</td>
      <td></td>
      <td>2</td>
    </tr>
    <tr>
      <th>25</th>
      <td>개인</td>
      <td>Xin Li-Cohen</td>
      <td></td>
      <td>2</td>
    </tr>
    <tr>
      <th>26</th>
      <td>개인</td>
      <td>Alan Bond</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>27</th>
      <td>개인</td>
      <td>Alice Walton</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>28</th>
      <td>개인</td>
      <td>Andrey Melnichenko</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>29</th>
      <td>개인</td>
      <td>Boris Ivanishvili</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>30</th>
      <td>개인</td>
      <td>David Martinez</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>31</th>
      <td>개인</td>
      <td>Elaine Wynn, ex-wife of Steve Wynn</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>32</th>
      <td>개인</td>
      <td>Guido Barilla (suspected)</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>33</th>
      <td>개인</td>
      <td>Harry Smith</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>34</th>
      <td>개인</td>
      <td>Hasso Plattner</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>35</th>
      <td>개인</td>
      <td>Joseph Lau</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>36</th>
      <td>개인</td>
      <td>Ken Griffin</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>37</th>
      <td>개인</td>
      <td>Kenneth Thomson</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>38</th>
      <td>개인</td>
      <td>Larry Gagosian</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>39</th>
      <td>개인</td>
      <td>Laurence Escalante</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>40</th>
      <td>개인</td>
      <td>Leon Black</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>41</th>
      <td>개인</td>
      <td>Leonard Blavatnik (suspected)</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>42</th>
      <td>개인</td>
      <td>Liu Yiqian</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>43</th>
      <td>개인</td>
      <td>Mitsukoshi</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>44</th>
      <td>개인</td>
      <td>Patti Wong , on behalf of a Hong Kong buyer</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>45</th>
      <td>개인</td>
      <td>Philip Niarchos</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>46</th>
      <td>개인</td>
      <td>Pierre Chen</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>47</th>
      <td>개인</td>
      <td>Reinhold Würth</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>48</th>
      <td>개인</td>
      <td>Roman Abramovich</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>49</th>
      <td>개인</td>
      <td>Ronald Lauder , Neue Galerie</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>50</th>
      <td>개인</td>
      <td>Stavros Niarchos</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>51</th>
      <td>개인</td>
      <td>Steve Wynn</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>52</th>
      <td>개인</td>
      <td>The Nahmad family</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>53</th>
      <td>개인</td>
      <td>Tomonori Tsurumaki</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>54</th>
      <td>개인</td>
      <td>Yusaku Maezawa</td>
      <td></td>
      <td>1</td>
    </tr>
    <tr>
      <th>55</th>
      <td>미상</td>
      <td>(빈칸)</td>
      <td></td>
      <td>48</td>
    </tr>
  </tbody>
</table>
</div>



**검토 메모** — 규칙은 지시대로 적용했고, 아래는 규칙상 '개인'으로 분류됐지만 실제로는 다르게 볼 여지가 있는 원문입니다.
바꾸려면 `BUYER_RULES`에 키워드를 추가하고 다시 실행하면 됩니다.

- `Ronald Lauder , Neue Galerie` — 개인(로널드 로더)과 그가 세운 미술관(Neue Galerie)이 함께 적힘. `Galerie`는 키워드에 없음.
- `Mitsukoshi` — 일본 백화점(기업)이지만 키워드에 걸리지 않음.
- `Larry Gagosian` — 개인 이름이지만 갤러리 대표(딜러)로서 구매했을 가능성.
- `Patti Wong , on behalf of a Hong Kong buyer` — 대리인 이름이 적힌 사례로, 실제 구매자는 익명에 가까움.

## 4. EDA

> 가격은 모두 `adjusted_musd`(물가 반영, 백만 달러)를 사용합니다.

### 4-1. 작가 성별별 작품 수와 비율


```python
# 성별별 작품 수와 비율 (데이터에 없는 범주도 0으로 표시)
gender_counts = df['artist_gender'].value_counts().reindex(['남성', '여성', '미상'], fill_value=0)
pd.DataFrame({'작품 수': gender_counts,
              '비율': (gender_counts / gender_counts.sum()).map('{:.1%}'.format)})
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>작품 수</th>
      <th>비율</th>
    </tr>
    <tr>
      <th>artist_gender</th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>남성</th>
      <td>127</td>
      <td>100.0%</td>
    </tr>
    <tr>
      <th>여성</th>
      <td>0</td>
      <td>0.0%</td>
    </tr>
    <tr>
      <th>미상</th>
      <td>0</td>
      <td>0.0%</td>
    </tr>
  </tbody>
</table>
</div>



**해석**: 이 목록의 127점 전부가 남성 작가의 작품이고, 여성 작가 작품은 한 점도 없습니다.
이 데이터에서 가장 싼 작품도 물가 반영 8,000만 달러가 넘으므로(최솟값 83.6), 미술 시장 최상단의 성별 편중이 극단적이라는 것을 보여 줍니다.

### 4-2. 작가별 작품 수 상위 10명

10위에 같은 건수의 작가가 여러 명이면 임의로 자르지 않고 **동점자를 모두** 보여 줍니다(`keep='all'`).
상위 10명 비중은 정확히 10명(`head(10)`) 기준으로 계산합니다.


```python
# 작가별 작품 수
artist_counts = df['artist_clean'].value_counts()

# 상위 10위 (동점자 포함)
top_artists = artist_counts.nlargest(10, keep='all')

# 상위 10명이 전체에서 차지하는 비율
total = len(df)
top10_sum = artist_counts.head(10).sum()
print(f'전체 {total}점, 작가 {artist_counts.size}명')
print(f'상위 10명 작품 수: {top10_sum}점 → 전체의 {top10_sum / total:.1%}')
print(f'(10위 동점자 포함 {len(top_artists)}명 기준: {top_artists.sum()}점 → {top_artists.sum() / total:.1%})')
print(f'1점만 있는 작가: {(artist_counts == 1).sum()}명')

top_artists.rename('작품 수').to_frame()
```

    전체 127점, 작가 43명
    상위 10명 작품 수: 77점 → 전체의 60.6%
    (10위 동점자 포함 12명 기준: 85점 → 66.9%)
    1점만 있는 작가: 22명
    




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>작품 수</th>
    </tr>
    <tr>
      <th>artist_clean</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>Pablo Picasso</th>
      <td>18</td>
    </tr>
    <tr>
      <th>Vincent van Gogh</th>
      <td>11</td>
    </tr>
    <tr>
      <th>Mark Rothko</th>
      <td>9</td>
    </tr>
    <tr>
      <th>Andy Warhol</th>
      <td>9</td>
    </tr>
    <tr>
      <th>Gustav Klimt</th>
      <td>7</td>
    </tr>
    <tr>
      <th>Willem de Kooning</th>
      <td>5</td>
    </tr>
    <tr>
      <th>Francis Bacon</th>
      <td>5</td>
    </tr>
    <tr>
      <th>Claude Monet</th>
      <td>5</td>
    </tr>
    <tr>
      <th>Paul Cézanne</th>
      <td>4</td>
    </tr>
    <tr>
      <th>Paul Gauguin</th>
      <td>4</td>
    </tr>
    <tr>
      <th>Amedeo Modigliani</th>
      <td>4</td>
    </tr>
    <tr>
      <th>Jean-Michel Basquiat</th>
      <td>4</td>
    </tr>
  </tbody>
</table>
</div>




```python
fig, ax = plt.subplots(figsize=(9, 5.5))

# 가로 막대: 많은 작가가 위로 오도록 오름차순 정렬
data = top_artists.sort_values()
bars = ax.barh(data.index, data.values, color='#4C72B0')
ax.bar_label(bars, padding=3)   # 막대 끝에 숫자

ax.set_title(f'작가별 작품 수 상위 10위 (10위 동점 포함 {len(top_artists)}명)')
ax.set_xlabel('작품 수(점)')
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
plt.show()
```


    
![png](wiki_paintings_eda_files/wiki_paintings_eda_30_0.png)
    


### 4-3. 구매자 유형별 건수와 비율


```python
# 유형별 건수와 비율 (정해 둔 순서대로, 없는 유형은 0)
bt_counts = df['buyer_type'].value_counts().reindex(order, fill_value=0)
bt_table = pd.DataFrame({'건수': bt_counts,
                         '비율': (bt_counts / bt_counts.sum()).map('{:.1%}'.format)})
bt_table
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>건수</th>
      <th>비율</th>
    </tr>
    <tr>
      <th>buyer_type</th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>국가·왕족</th>
      <td>8</td>
      <td>6.3%</td>
    </tr>
    <tr>
      <th>미술관·공공기관</th>
      <td>9</td>
      <td>7.1%</td>
    </tr>
    <tr>
      <th>기업</th>
      <td>2</td>
      <td>1.6%</td>
    </tr>
    <tr>
      <th>익명</th>
      <td>10</td>
      <td>7.9%</td>
    </tr>
    <tr>
      <th>개인</th>
      <td>50</td>
      <td>39.4%</td>
    </tr>
    <tr>
      <th>미상</th>
      <td>48</td>
      <td>37.8%</td>
    </tr>
  </tbody>
</table>
</div>




```python
fig, ax = plt.subplots(figsize=(8, 4.5))

# 건수 많은 순으로 정렬해 막대그래프
data = bt_counts.sort_values(ascending=False)
# '미상'(빈칸)은 정보가 없는 범주라 회색으로 구분
colors = ['#B0B0B0' if k == '미상' else '#4C72B0' for k in data.index]
bars = ax.bar(data.index, data.values, color=colors)
ax.bar_label(bars, labels=[f'{v}건\n({v / total:.0%})' for v in data.values], padding=3)

ax.set_title('구매자 유형별 건수')
ax.set_ylabel('건수')
ax.set_ylim(0, data.max() * 1.2)
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
plt.show()
```


    
![png](wiki_paintings_eda_files/wiki_paintings_eda_33_0.png)
    



```python
# 참고: 구매자가 알려진 거래만 놓고 본 비율 (미상 제외)
known = bt_counts.drop('미상')
(known / known.sum()).map('{:.1%}'.format).rename('미상 제외 비율').to_frame()
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>미상 제외 비율</th>
    </tr>
    <tr>
      <th>buyer_type</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>국가·왕족</th>
      <td>10.1%</td>
    </tr>
    <tr>
      <th>미술관·공공기관</th>
      <td>11.4%</td>
    </tr>
    <tr>
      <th>기업</th>
      <td>2.5%</td>
    </tr>
    <tr>
      <th>익명</th>
      <td>12.7%</td>
    </tr>
    <tr>
      <th>개인</th>
      <td>63.3%</td>
    </tr>
  </tbody>
</table>
</div>




```python
# 참고: 구매자 유형 × 거래 방식 — '미상'이 어디에 몰려 있나?
pd.crosstab(df['buyer_type'], df['sale_type'], margins=True, margins_name='합계').reindex(order + ['합계'])
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th>sale_type</th>
      <th>개인 거래</th>
      <th>경매</th>
      <th>합계</th>
    </tr>
    <tr>
      <th>buyer_type</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>국가·왕족</th>
      <td>4</td>
      <td>4</td>
      <td>8</td>
    </tr>
    <tr>
      <th>미술관·공공기관</th>
      <td>7</td>
      <td>2</td>
      <td>9</td>
    </tr>
    <tr>
      <th>기업</th>
      <td>0</td>
      <td>2</td>
      <td>2</td>
    </tr>
    <tr>
      <th>익명</th>
      <td>2</td>
      <td>8</td>
      <td>10</td>
    </tr>
    <tr>
      <th>개인</th>
      <td>22</td>
      <td>28</td>
      <td>50</td>
    </tr>
    <tr>
      <th>미상</th>
      <td>1</td>
      <td>47</td>
      <td>48</td>
    </tr>
    <tr>
      <th>합계</th>
      <td>36</td>
      <td>91</td>
      <td>127</td>
    </tr>
  </tbody>
</table>
</div>




```python
# 참고: 구매자 유형별 평균·중앙값 가격
(df.groupby('buyer_type')['adjusted_musd']
   .agg(건수='count', 평균='mean', 중앙값='median')
   .round(1).reindex(order))
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>건수</th>
      <th>평균</th>
      <th>중앙값</th>
    </tr>
    <tr>
      <th>buyer_type</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>국가·왕족</th>
      <td>8</td>
      <td>246.5</td>
      <td>196.6</td>
    </tr>
    <tr>
      <th>미술관·공공기관</th>
      <td>9</td>
      <td>138.9</td>
      <td>106.0</td>
    </tr>
    <tr>
      <th>기업</th>
      <td>2</td>
      <td>103.0</td>
      <td>103.0</td>
    </tr>
    <tr>
      <th>익명</th>
      <td>10</td>
      <td>119.1</td>
      <td>110.0</td>
    </tr>
    <tr>
      <th>개인</th>
      <td>50</td>
      <td>158.4</td>
      <td>142.2</td>
    </tr>
    <tr>
      <th>미상</th>
      <td>48</td>
      <td>115.9</td>
      <td>104.1</td>
    </tr>
  </tbody>
</table>
</div>



**해석**
- 구매자가 기록된 거래 중에서는 **개인**(리볼로블레프, 스티븐 A. 코언, 켄 그리핀 등)이 약 63%로 가장 많습니다.
- **미상 48건 중 47건이 경매**입니다. 경매에서는 낙찰자를 공개하지 않는 경우가 많기 때문으로, 개인 거래(36건 중 미상 1건)와 대조적입니다.
  따라서 "경매 = 개인 구매자가 적다"가 아니라 "경매는 구매자가 기록되지 않은 경우가 많다"로 읽어야 합니다.
- **국가·왕족**은 8건뿐이지만 평균 가격이 가장 높습니다(살바토르 문디, 카타르 왕실 구매작 등 초고가 거래 포함).
- **미술관·공공기관** 9건 중 7건은 개인 거래입니다(국립미술관끼리 공동 구매, 게티 미술관 등).

### 4-4. 거래 방식별 건수와 평균·중앙값 가격


```python
# 거래 방식별 건수, 평균, 중앙값, 최댓값
by_type = (df.groupby('sale_type')['adjusted_musd']
             .agg(건수='count', 평균='mean', 중앙값='median', 최댓값='max')
             .round(1))
by_type['비율'] = (by_type['건수'] / by_type['건수'].sum()).map('{:.1%}'.format)
by_type
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>건수</th>
      <th>평균</th>
      <th>중앙값</th>
      <th>최댓값</th>
      <th>비율</th>
    </tr>
    <tr>
      <th>sale_type</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>개인 거래</th>
      <td>36</td>
      <td>177.5</td>
      <td>154.9</td>
      <td>407.0</td>
      <td>28.3%</td>
    </tr>
    <tr>
      <th>경매</th>
      <td>91</td>
      <td>128.7</td>
      <td>111.4</td>
      <td>591.5</td>
      <td>71.7%</td>
    </tr>
  </tbody>
</table>
</div>




```python
# 평균이 극단값에 끌려가는지 확인: 거래 방식별 최고가 3건
for t, g in df.groupby('sale_type'):
    print(f'[{t}] 최고가 3건')
    print(g.nlargest(3, 'adjusted_musd')[['Name', 'artist_clean', 'adjusted_musd', 'is_approx', 'is_minimum']].to_string(index=False), '\n')
```

    [개인 거래] 최고가 3건
                                       Name      artist_clean  adjusted_musd  is_approx  is_minimum
                                Interchange Willem de Kooning          407.0       True       False
                           The Card Players      Paul Cézanne          358.0      False        True
    Nafea Faa Ipoipo (When Will You Marry?)      Paul Gauguin          285.0      False       False 
    
    [경매] 최고가 3건
                                Name      artist_clean  adjusted_musd  is_approx  is_minimum
                      Salvator Mundi Leonardo da Vinci          591.5      False       False
    Les Femmes d'Alger ("Version O")     Pablo Picasso          243.6      False       False
       Portrait of Elisabeth Lederer      Gustav Klimt          236.4      False       False 
    
    


```python
# 참고: 거래 방식별로 추정가(~)·최소금액(+) 행이 몇 건인지
df.groupby('sale_type')[['is_approx', 'is_minimum']].sum()
```




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>is_approx</th>
      <th>is_minimum</th>
    </tr>
    <tr>
      <th>sale_type</th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>개인 거래</th>
      <td>3</td>
      <td>2</td>
    </tr>
    <tr>
      <th>경매</th>
      <td>0</td>
      <td>0</td>
    </tr>
  </tbody>
</table>
</div>



**해석**
- 개인 거래는 건수로는 약 28%뿐이지만 **평균·중앙값 모두 경매보다 높습니다.** 전체 2~4위(Interchange, The Card Players, Nafea Faa Ipoipo)가 모두 개인 거래입니다.
- 경매 최고가는 1위 *살바토르 문디*(591.5)지만, 이 한 건을 빼면 경매 상위권은 200대 중반에서 멈춥니다.
- 평균과 중앙값을 함께 본 이유: 가격 분포는 초고가 몇 건 때문에 오른쪽 꼬리가 길어, 평균이 끌려 올라갑니다. 중앙값은 그 영향을 덜 받습니다.
- 주의: 추정가(`~`)·최소 금액(`+`) 5건은 모두 개인 거래입니다. 개인 거래 가격은 공식 낙찰가가 아니라 보도된 금액이라 정확도가 낮습니다.

## 5. 정리 — 큰 질문에 대한 답

| 질문 | 결과 |
|---|---|
| **누구의 그림인가?** | 127점 **전부 남성 작가**. 작가 43명 중 상위 10명이 60.6%를 차지하고, 피카소 한 명이 18점(14%). 반면 22명은 1점뿐인 "소수 집중 + 긴 꼬리" 구조 |
| **누구에게 팔렸나?** | 구매자가 알려진 거래 중 **개인 컬렉터가 약 63%**로 가장 많음. 국가·왕족은 건수는 적지만 평균가가 가장 높음. 구매자 미상 48건은 거의 모두 경매 |
| **어떻게 거래됐나?** | 경매가 약 72%로 다수지만, **개인 거래가 평균·중앙값 가격은 더 높음** |

**한계**
- `artist_gender`는 작가 전기 정보로 직접 코딩한 값이고, `buyer_type`은 키워드 규칙에 따른 자동 분류입니다. 3절의 검토표로 확인이 필요합니다.
- 경매 구매자 상당수가 공개되지 않아, 구매자 유형 비율은 "공개된 거래" 기준입니다.
- 위키백과 목록은 공개된 거래만 담고 있어 비공개 개인 거래는 빠져 있을 수 있습니다.

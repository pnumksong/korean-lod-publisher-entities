# 데이터 준비

1_data_preparation의 코드는 대상 도서를 선정하고, 출판사 개체화에 사용하는 표를 생성함.

## 실행 준비

- 리포지터리의 최상위 폴더에서 bash로 모든 명령을 실행하며, 이후의 명령에서도 변수를 사용하므로 같은 셸에서 실행해야 함.

1. 변수를 지정하고 폴더를 생성함.

```bash
PY="python -I -B -X utf8"
D=data/prepared; E=output/entification; G=output/graph; Q=output/query_results; R=output/analysis_results
mkdir -p data/raw $D $E $G $Q $R output/paper
```

2. [원자료](../README.md#원자료)를 다운로드하여 data/raw에 저장함.
3. 출판사 등록정보 csv의 이름을 publishers.csv로 변경함.
4. 출판사 등록정보를 압축하고 변수를 지정함.

```bash
gzip data/raw/publishers.csv

BOOK=data/raw/book_ttl_20261008.zip
ORG=data/raw/Organization_ttl_20261008.zip
REG=data/raw/publishers.csv.gz
RANGE=data/raw/RangeMessage.xml
COND=paper/conditions.json
```

- 다른 버전을 사용할 때에는 BOOK과 ORG에 다운로드한 파일의 이름을 지정해야 함.
- COND에는 대상 도서의 조건 파일을 지정하며, paper/conditions.json은 논문의 조건임.

## 실행 명령

```bash
$PY 1_data_preparation/01_select_books.py $BOOK $COND $D/selected
$PY 1_data_preparation/02_book_table.py $D/books_selected.tsv $(ls -v $D/selected/part_*.ttl.gz)
$PY 1_data_preparation/03_domestic_filter.py $D/books_selected.tsv $D/books.tsv $D/domestic_filter.md
$PY 1_data_preparation/04_book_notes.py $D/selected $D/book_notes.tsv
$PY 1_data_preparation/05_isbn_by_book.py $D/books_selected.tsv $RANGE $D/isbn_by_book.tsv
$PY 1_data_preparation/06_org_table.py $ORG $D/books_selected.tsv $D
$PY 1_data_preparation/07_authority_links.py $ORG $D/authority_links.tsv
$PY 1_data_preparation/08_registrant_publishers.py $BOOK $RANGE $D
$PY 1_data_preparation/09_first_year.py $BOOK $D/publisher_first_year.tsv
$PY 1_data_preparation/10_registry_table.py $REG $D/registry.tsv.gz
```

### 도서 선정(01_select_books.py)

- 코드는 국가서지 LOD의 오프라인 자료(nlon:OfflineMaterial)에서 조건 파일에 맞는 도서를 선정함.
- 논문에서는 KDC 분류기호가 81로 시작하는 한국문학(KDC 810) 도서를 선정하였음.
- 다른 도서를 대상으로 실행하려면 [대상 도서 조건](#대상-도서-조건)에 따라 조건 파일을 작성하여 COND에 지정해야 함.

### 국내 발행이 아닌 출판물 제외(03_domestic_filter.py)

- 코드는 국내 ISBN이 있는 도서를 모두 남김.
  - 국내 ISBN은 13자리이면 978-89나 979-11로, 10자리이면 89로 시작함.
- 국내 ISBN이 없는 도서가 다음 가운데 하나에 해당하면 제외함.
  - 발행지에 외국 발행지 목록(코드의 FOREIGN_PLACES, 16개)의 지명이 포함됨
  - 국외 ISBN만 있고 발행지가 국내 지명이 아님
  - 유효한 ISBN이 없고 발행지가 모두 국외 지명임
- 선정한 도서의 발행지에서 국내 지명과 국외 지명을 구분하므로, 선정한 도서가 달라지면 국내 지명과 국외 지명도 달라짐.
  - 국내 지명: 국내 ISBN이 있는 도서의 발행지
  - 국외 지명: 국외 ISBN만 있는 도서의 발행지 가운데 국내 지명이 아닌 것
- 위의 기준으로 제외되지 않는 국외 도서도 있으며, 논문의 대상 도서에는 발행지가 국외인 도서 29권(靜岡, Madrid, القاهرة(카이로) 등)이 남아 있어 논문의 수에도 포함됨.

### 논문과 코드 차이: 국외 ISBN만 있는 도서

- 논문은 국외 ISBN만 있는 도서를 제외하였다고 기재하였으나(데이터 수집 및 정제 절), 코드는 발행지가 국내 지명인 도서를 제외하지 않음.
- 논문의 대상 도서에는 국외 ISBN만 있는 도서 32권이 포함되어 있으며, 32권 가운데 발행지가 카이로인 5권은 위의 29권에도 포함됨.

### 전체 자료 사용(08, 09)

코드는 대상 도서가 아닌 도서에서도 발행자번호 공유, 첫 발행 연도, 도서 수를 확인함.

| 스크립트 | 사용 자료 | 확인 정보 |
|---|---|---|
| 08_registrant_publishers.py | 오프라인 자료 전체 | 발행자번호 공유 |
| 09_first_year.py | 국가서지 LOD 도서 전체 | 첫 발행 연도, 도서 수 |

## 대상 도서 조건

조건 파일은 도서의 속성과 비교 방법을 기재한 JSON 파일임.

### 조건 파일 예시

1_data_preparation/conditions_example.json은 다음 조건을 모두 충족하는 도서의 조건 파일임.

- 한국 소설(KDC 813)임
- 2010년부터 2020년까지 발행됨
- 주제어에 청소년을 포함하거나, 발행처 값에 창비 또는 문학동네를 포함함

```json
{
  "all": [
    {"property": "kdc", "prefix": "813"},
    {"property": "year", "from": 2010, "to": 2020},
    {"any": [
      {"property": "keyword", "contains": "청소년"},
      {"property": "publisher", "contains": ["창비", "문학동네"]}
    ]}
  ]
}
```

논문에 사용한 버전에서는 1,250권이 선정됨.

### 비교 방법

| 비교 방법 | 의미 |
|---|---|
| equals | 값이 일치 |
| prefix | 값의 앞부분이 일치 |
| contains | 값에 문자열을 포함 |
| from, to | 숫자의 범위(양 끝 포함)<br>한쪽만 지정 가능 |
| exists | 값의 유무(true, false) |

- 조건마다 비교 방법을 1가지만 지정하며, from과 to는 함께 지정할 수 있음.
- equals, prefix, contains에는 값을 목록으로 지정할 수 있으며, 코드는 목록의 값 가운데 하나라도 맞는 도서를 선정함.
- 도서 1권에 값이 여러 개이면 코드는 하나라도 맞는 도서를 선정함.

### 조건 조합

- all은 모든 조건을 충족하는 도서를 선정함.
- any는 조건 가운데 1개 이상을 충족하는 도서를 선정함.
- all과 any는 중첩할 수 있음.

### 속성

| property | 국가서지 LOD의 속성 | 값 | 값이 있는 도서의 비율 |
|---|---|---|---|
| kdc | nlon:kdc | KDC 분류기호 | 77.9% |
| ddc | nlon:ddc | DDC 분류기호 | 75.2% |
| subject | dcterms:subject | 주제명 전거의 식별자(예: nlk:KSH1998041436) | 58.3% |
| keyword | nlon:keyword | 주제어 | 31.6% |
| year | nlon:issuedYear | 발행 연도 | 99.9% |
| publisher | dc:publisher | 발행처 값 | 100.0% |
| author | dc:creator | 저자 | 86.0% |

- 비율은 논문에 사용한 버전의 오프라인 자료 2,968,882권을 기준으로 함.
- 코드는 속성의 값을 비교하는 조건에서 값이 없는 도서를 선정하지 않음.
- 표에 없는 속성도 접두어가 있는 이름으로 지정할 수 있음(예: nlon:titleOfSeries).
- 다음 명령은 속성마다 값이 있는 도서의 수와 비율을 집계함.

```bash
$PY 1_data_preparation/00_count_properties.py $BOOK $D/properties.tsv
```

### 출판사 조건

- 출판사의 조건은 개체화 전의 발행처 값에 적용되므로 표기가 다른 도서는 선정되지 않음.
- 이형 표기까지 대상으로 하려면 표기를 목록으로 지정해야 함.

### 저자 조건

- 저자를 이름(dc:creator)이나 전거의 식별자(dcterms:creator)로 지정할 수 있음.
  - 이어령의 식별자로 지정하는 예: `{"property": "dcterms:creator", "equals": "nlk:KAC200103042"}`
- 저자 이름의 표기는 도서에 따라 다를 수 있으므로(예: 톨스토이, Tolstoy), 이름으로 지정할 때에는 표기를 목록으로 지정해야 함.
- 이름으로 지정하면 이름이 같은 다른 저자의 도서도 선정됨.
- 전거 데이터의 속성(예: 저자의 생년)은 조건으로 지정할 수 없으므로, 전거 데이터에서 식별자를 조회하여 지정해야 함.

### 오프라인 자료 전체 선정

- 조건을 `{}`로 작성하면 코드는 오프라인 자료 전체를 선정하지만, 다음 이유로 전체를 한 번에 개체화하는 것은 권장하지 않음.
  - 국외에서 발행된 도서의 일부가 국내 발행 도서로 남음.
  - 메모리 16GB인 컴퓨터에서는 실행하기 어려움.
- KDC 분류기호가 없는 도서만 선정하는 경우에도 국외에서 발행된 도서가 많이 남음.

### 조건 변경

1. 변수 COND의 파일을 변경함.
2. 변수 D, E, G, Q, R의 폴더를 변경함.
3. mkdir 명령을 다시 실행함.
4. GraphDB를 사용하면 기존 저장소를 삭제함.
5. 1_data_preparation부터 4_analysis_results까지의 명령을 실행함.

- 01_select_books.py는 다른 조건의 결과가 있는 폴더를 지정하면 실행을 중단함.
- 07부터 10까지의 결과는 원자료의 버전에 따라서만 달라지므로, 같은 버전에서 조건만 변경할 때에는 다시 실행하는 대신 다음 파일을 새 폴더에 복사하여 사용할 수 있음.
  - authority_links.tsv
  - registrant_publishers_all.tsv
  - publisher_first_year.tsv
  - registry.tsv.gz

### 조건 변경과 GraphDB 저장소

- 적재 스크립트는 저장소에 트리플을 추가하므로, 조건을 변경한 뒤 기존 저장소를 그대로 사용하면 앞 조건의 트리플이 남음.
- 조건을 변경하면 기존 저장소를 삭제한 뒤 [3_semantic_search](../3_semantic_search/README.md)와 [4_analysis_results](../4_analysis_results/README.md)의 명령으로 다시 생성해야 함.
- 두 조건의 저장소를 함께 두려면 삭제하는 대신 다음 이름을 변경해야 함.
  - 설정 파일의 rep:repositoryID
  - 명령의 저장소 이름
- 두 조건의 저장소를 3개씩 모두 두면 6개가 되어 GraphDB Free의 한도(5개)를 넘음.
- 적재 스크립트는 적재 기록(Q 폴더에 있는 load_로 시작하는 tsv 파일)에 완료로 기록된 부분을 다시 적재하지 않으므로, 같은 조건으로 저장소를 다시 생성할 때에는 적재 기록을 삭제해야 함.

### 저자별 출판사 확인

- 코드는 대상 도서에 있는 출판사 사이에서만 관계를 판정하고 대상에 따라 근거가 되는 도서도 달라지므로, 대상이 다르면 같은 두 출판사의 판정이 논문과 다를 수 있음.
- 논문의 판정에 따라 확인하려면 한국문학(KDC 810) 도서와 저자의 도서를 함께 선정해야 함.

다음은 이어령의 도서를 함께 선정하는 조건임.

```json
{
  "any": [
    {"property": "kdc", "prefix": "81"},
    {"property": "author", "contains": "이어령"}
  ]
}
```

1. 조건을 JSON 파일로 저장함.
2. 저장한 파일을 COND에 지정하고 [조건 변경](#조건-변경)의 순서에 따라 실행함.
3. [저자별 출판사 조회](../3_semantic_search/README.md#저자별-출판사-조회)의 질의로 출판사를 확인함.

- 논문에 사용한 버전으로 실행한 결과는 다음과 같음.
  - 333,424권이 선정됨(국내 발행이 아닌 출판물을 제외하기 전).
  - 논문의 임프린트와 계열사 관계 1,425쌍이 모두 같게 판정됨.
- 다른 저자를 함께 선정한 경우의 결과를 확인하지 않았음.

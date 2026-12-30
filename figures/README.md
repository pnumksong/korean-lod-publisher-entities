# 출판 그룹과 출판사 그림

그림 27장은 논문에 사용한 버전의 원자료에서 한국문학(KDC 810) 도서의 출판사를 개체화한 결과를 나타냄.

| 파일 이름 | 그림 | 수 |
|---|---|---|
| group_으로 시작 | 주요 출판 그룹 | 17장 |
| case_로 시작 | 논문에서 예로 든 출판사<br>(하위 출판사가 있는 출판 그룹도 있음) | 10장 |

- 그림마다 png 파일과 pdf 파일이 있으며 내용은 같음.
- 다운로드한 pdf 파일에서 도서의 서명을 선택하면 국가서지 LOD의 도서 페이지로 연결됨.
- 발행처 표기와 판정은 코드를 실행하여 생성한 개체화 결과(output/entification)의 forms.tsv와 relations.tsv에서 확인할 수 있음.
- 그림을 작성하는 코드는 리포지터리에 없음.
- 그림을 이용할 때 표시할 출처와 라이선스는 [라이선스](../README.md#라이선스)에 있음.
- 판정 결과를 이용하기 전에 [판정 결과 유의점](../README.md#판정-결과-유의점)을 확인할 것을 권장함.

## 그림 예시: 창비 출판 그룹

![창비 출판 그룹의 판정 결과](group_changbi.png)

| 출판사, 표기 | 판정 |
|---|---|
| 창작과비평사와 한자로 표기된 후보 2개 | 창비에 병합 |
| 창비교육 | 창비의 계열사 |
| 토닥스토리 | 창비의 임프린트 |
| 책깃 | 창비교육의 임프린트 |
| 부산점자도서관 | 관계 후보에서 제외 |

## 그림 구성

- 위의 상자가 모출판사이고, 선으로 연결된 아래의 상자가 임프린트나 계열사임.
- 건수는 발행처 값의 수이고, 권수는 도서의 수임.
- 파란색 테두리 안의 출판사는 같은 출판 그룹에 포함됨.
- 초록색 테두리의 건수는 최상위 출판사와 병합한 후보의 건수를 합한 수임(예: 창비 병합 후 3,117건).

| 표시 | 의미 |
|---|---|
| <img src="symbols/top_publisher.png" width="90" alt="남색 상자"> | 최상위 출판사 |
| <img src="symbols/affiliate.png" width="90" alt="파란색 상자와 실선"> | 계열사<br>등록 유무로 판정한 결과이며 법인인지는 확인하지 않았음<br>연결된 등록이 모두 영업 중이 아닌 계열사는 계열사(영업 중단)로 표시<br>출판 그룹 확정에서 연결한 출판사는 등록 유무와 관계없이 계열사로 표시(논문의 출판사 개체화 결과 절) |
| <img src="symbols/imprint.png" width="90" alt="주황색 상자와 파선"> | 임프린트 |
| <img src="symbols/subgroup.png" width="90" alt="연한 파란색 바탕"> | 최상위 출판사가 아니면서 임프린트나 계열사를 둔 출판사와 아래에 연결된 출판사<br>바탕의 위쪽에 출판사의 이름과 산하의 수를 표시(예: 한겨레엔과 산하 3곳) |
| <img src="symbols/name_form.png" width="90" alt="타원"> | 도서에 기재된 발행처 표기 |
| <img src="symbols/merged_candidate.png" width="90" alt="초록색 상자와 화살표"> | 이형 표기로 판정하여 최상위 출판사에 병합한 후보<br>(화살표는 병합의 방향이며 이형 표기로 판정한 상대 후보를 가리킴) |
| <img src="symbols/merged_form.png" width="90" alt="초록색 타원"> | 병합한 후보의 발행처 표기<br>(최상위 출판사가 아닌 출판사에 병합한 후보에는 초록색 상자가 없음) |
| <img src="symbols/outside_group.png" width="90" alt="회색 점선 상자"> | 출판 그룹에 포함되지 않은 출판사와 사유 |
| <img src="symbols/shared_number.png" width="90" alt="노란색 줄"> | 두 출판사의 도서에 모두 있는 발행자번호 |

### 상자 이름

- 상자의 이름은 후보의 대표 이름임.
- 단체명 전거의 대표 이름을 사용한 상자도 있어, 상자의 이름이 타원의 표기와 다를 수 있음(예: 표기 '東亞日報社'의 상자 이름은 '동아일보사. 편집부').

### 도서 예

- 그림은 타원의 바깥에 타원의 표기가 기재된 도서를 1권씩 표시함.
  - 도서마다 서명(국가서지 LOD의 식별자)과 ISBN을 기재하고, ISBN의 발행자번호를 빨간색으로 표시함.
  - ISBN이 없는 도서와 분해한 값만 있는 표기(예: 레드리버)의 도서에는 서명만 기재함.
- 최상위 출판사의 타원에는 발행자번호가 다른 도서를 더 표시하기도 하며, 발행자번호가 6개보다 많으면 도서가 많은 번호 6개에서 표시함.

### 회색 점선 상자

- 회색 점선 상자는 다음 출판사와 표기를 나타냄.
  - 관계 후보에서 제외한 출판사
  - 개체 구별(서로 다른 발행처로 판정한 결과)에 해당하는 출판사
  - 이형 표기로 판정되지 않아 별개의 출판사가 된 표기(통합되지 않은 표기)
- 개체 구별과 통합되지 않은 표기의 상자는 case_ 그림에만 있음.

### 등록 영업 상태

- 그림에 표시한 영업 상태(계열사의 영업 중단, 영업 중이 아닌 출판사 등록정보)는 알고리즘이 연결한 등록의 상태이므로, 출판사가 실제로 영업하는지와 다를 수 있음.
- 소재지를 이전한 출판사는 이전하기 전의 등록만 연결되기도 함(논문의 논의 및 결론 장).
  - 그림의 출판사 가운데 9곳(쌤앤파커스, 북노마드, 월드김영사, 타래, 로담, 동아북스, 위즈덤하우스, 어울마당, 넥서스)은 이전하기 전의 등록만 연결되었으나 이전한 곳의 등록이 영업 중임(2026-11-16에 다운로드한 출판사 등록정보 기준).

### 그림에서 제외한 판정

- relations.tsv에는 방향 미상 관계, 외부 협업 관계, 판정 대상 밖의 쌍 등 그림에 표시하지 않은 판정도 있음.
- 민음사 출판 그룹에는 방향 미상 관계 3쌍(황금가지와 민음인, 황금가지와 판미동, 민음인과 판미동)이 있음(논문의 출판사 개체화 결과 절).

## 판정 근거

- 그림은 판정 근거에 도서의 수와 실제 값(주기사항의 문구, 발행처 값, 발행자번호)을 함께 기재함.
- 임프린트와 계열사를 판정한 근거의 이름은 [relations.tsv 근거](../2_entification/README.md#relationstsv-근거signals-detail)의 표와 같음.
- 근거 1가지의 도서 수는 기준값(5권)보다 적을 수 있으며, 기준값을 적용하는 방법은 [evidence_min_books](../2_entification/README.md#evidence_min_books)에 있음.

### 발행자번호별 도서 수

- 발행자번호 공유의 권수에 포함되는 번호의 도서 수는 두 출판사 가운데 한쪽의 도서를 집계한 수임.
  - 같은 번호의 도서 가운데 발행처가 1곳만 기재된 도서가 적은 쪽을 집계함.
  - 상자의 출판사가 적은 쪽이면 이름을 생략하기도 하며, 상대 출판사가 적은 쪽이면 이름을 함께 기재함(예: 창비교육 상자의 창비 도서 87권).
  - 후보 2개 이상을 병합한 출판사에서는 후보 1개의 도서만 집계함.
    - 예: case_busan-braille의 위즈덤하우스 상자에서는 978-89-6247의 도서 182권 가운데 위즈덤하우스 미디어그룹의 35권만 집계함.
- 발행자번호 공유의 권수는 번호 2개에 모두 있는 도서를 1권으로 집계한 수이며, 국가서지 LOD 도서 전체로 표시한 권수는 번호마다 집계한 수를 합한 것임.
- 다음 번호의 도서 수는 출판사에 병합한 후보의 도서를 모두 집계한 수이며, 발행자번호 공유의 권수에 포함되지 않음.
  - 모출판사와는 겹치지 않으나 더 위에 있는 출판사와 겹치는 번호
    - 예: 한겨레출판 상자의 978-89-8431 186권은 한겨레출판 183권과 표기가 다른 '한겨례출판' 3권을 합한 수임.
  - 그림의 다음 항목에 있는 번호: 출판 그룹 확정에서 연결, ISBN 발행자번호, 나머지 겹치는 번호, 겹치지 않는 번호

### 판정 근거 표현

| 표현 | 의미 |
|---|---|
| 발행처 값 | dc:publisher에 입력된 글자 |
| + | +로 연결된 이름이 도서 1권에 각각 발행처 값으로 입력됨 |
| 겹치는 번호 5개 더 있음(0권) | 괄호 안은 위의 줄에서 집계한 도서를 제외한 수 |
| 나머지 겹치는 번호 | 두 출판사의 도서에 모두 있으나 근거로 집계하지 않은 번호 |
| 분해한 값<br>여러 이름이 기재된 값 | 여러 발행처를 나열한 발행처 값을 이름마다 구분하여 얻은 건수 |
| 출판 그룹 확정에서 연결 | 같은 출판사의 모출판사로 판정된 두 출판사를<br>출판 그룹 확정 단계에서 연결한 관계 |
| 출판사 등록정보 없음 | 이름이 같은 사업장이 출판사 등록정보에 없음 |
| 연결된 출판사 등록정보 없음 | 이름이 같은 사업장은 있으나 발행자번호, 기간, 소재지를 대조하여<br>출판사의 등록으로 결정하지 못함 |
| 연결된 출판사 등록정보가 영업 중이 아님 | 출판사에 연결된 등록이 모두 폐업, 전출 등의 상태임 |

## 그림 제목과 파일 이름

- 그림의 제목은 알고리즘이 결정한 최상위 출판사의 이름이며, 다음 5장에서는 파일 이름의 출판사가 하위 출판사로 판정되어 그림 제목의 출판사와 다름.

| 그림 | 파일 이름의 출판사 | 그림 제목의 출판사 | 최상위 출판사 결정 근거 |
|---|---|---|---|
| group_book21 | 북이십일 | 을파소 | 인허가일<br>(을파소 1998년, 북이십일 2003년) |
| group_factory-nine | 팩토리나인 | 에스에이엠티유 | 주기사항<br>(팩토리나인은 쌤앤파커스의 브랜드,<br>쌤앤파커스는 에스에이엠티유<br>미디어 사업본부의 출판 브랜드) |
| group_ofanhouse | 오팬하우스 | 셀러빗 | 인허가일<br>(셀러빗 2019년, 바이포엠 스튜디오 2020년,<br>오팬하우스 2024년) |
| case_sodam | 소담출판사 | 태일출판사 | 인허가일<br>(태일출판사 1988년, 소담출판사 2009년) |
| case_hanibook | 한겨레출판 | 씨네이십일 | 인허가일<br>(씨네이십일 2005년, 한겨레엔 2006년) |

- 쌤앤파커스, 바이포엠 스튜디오, 한겨레엔은 파일 이름의 출판사와 그림 제목의 출판사를 연결하는 하위 출판사임.
- 알고리즘은 주기사항에 관계가 기재되어 있지 않으면 등록과 첫 발행의 순서로 모출판사를 결정하므로, 북이십일과 을파소의 관계는 실제와 반대로 판정되었음.

## 그림 목록

- 하위 출판사의 수에는 아래 단계의 출판사가 모두 포함되며, 회색 점선 상자의 출판사는 포함되지 않음.
- 논문 열은 그림의 출판사가 논문에 예로 나오는 위치이며, 빈칸은 논문에 예로 들지 않은 출판 그룹임.

| 그림 | 그림 제목의 출판사 | 하위 출판사 | 논문 |
|---|---|---|---|
| group_changbi [png](group_changbi.png), [pdf](group_changbi.pdf) | 창비 | 3곳 | 표기 정규화, 출판사 개체화 결과<br><그림 3> 창비 출판 그룹의 판정 결과 |
| group_munhakdongne [png](group_munhakdongne.png), [pdf](group_munhakdongne.pdf) | 문학동네 | 24곳 | 출판사 개체화 결과, 시맨틱 검색 평가<br><그림 4> 문학동네 출판 그룹의 판정 결과 |
| group_doosan-donga [png](group_doosan-donga.png), [pdf](group_doosan-donga.pdf) | 두산동아 | 1곳 | 출판사 개체화 결과<br><그림 5> 이름에 ‘동아’가 들어간<br>출판사의 판정 결과 |
| group_balhae [png](group_balhae.png), [pdf](group_balhae.pdf) | 발해 | 8곳 | 출판사 개체화 결과<br><그림 5> 이름에 ‘동아’가 들어간<br>출판사의 판정 결과 |
| group_donga-ilbo [png](group_donga-ilbo.png), [pdf](group_donga-ilbo.pdf) | 동아일보사 | 1곳 | 출판사 개체화 결과<br><그림 5> 이름에 ‘동아’가 들어간<br>출판사의 판정 결과 |
| group_dasan [png](group_dasan.png), [pdf](group_dasan.pdf) | 다산북스 | 13곳 | 출판사 개체화 결과 |
| group_book21 [png](group_book21.png), [pdf](group_book21.pdf) | 을파소 | 9곳 | 표기 정규화 |
| group_woongjin [png](group_woongjin.png), [pdf](group_woongjin.pdf) | 웅진씽크빅 | 23곳 | 표기 정규화 |
| group_minumsa [png](group_minumsa.png), [pdf](group_minumsa.pdf) | 민음사 | 6곳 | 출판사 개체화 결과 |
| group_gimmyoung [png](group_gimmyoung.png), [pdf](group_gimmyoung.pdf) | 김영사 | 5곳 |  |
| group_daewon [png](group_daewon.png), [pdf](group_daewon.pdf) | 대원씨아이 | 14곳 |  |
| group_mirae-n [png](group_mirae-n.png), [pdf](group_mirae-n.pdf) | 미래엔 | 6곳 |  |
| group_nexus [png](group_nexus.png), [pdf](group_nexus.pdf) | 넥서스 | 13곳 |  |
| group_seoulmunhwasa [png](group_seoulmunhwasa.png), [pdf](group_seoulmunhwasa.pdf) | 서울문화사 | 10곳 |  |
| group_kstudy [png](group_kstudy.png), [pdf](group_kstudy.pdf) | 한국학술정보 | 9곳 |  |
| group_factory-nine [png](group_factory-nine.png), [pdf](group_factory-nine.pdf) | 에스에이엠티유 | 9곳 |  |
| group_ofanhouse [png](group_ofanhouse.png), [pdf](group_ofanhouse.pdf) | 셀러빗 | 9곳 |  |
| case_eoullim [png](case_eoullim.png), [pdf](case_eoullim.pdf) | 어울림 출판사 | 없음 | 연구의 배경과 목적 |
| case_hallym [png](case_hallym.png), [pdf](case_hallym.pdf) | 한림 | 1곳 | 표기 정규화 |
| case_bookk [png](case_bookk.png), [pdf](case_bookk.pdf) | 부크크 | 없음 | 표기 정규화 |
| case_samtoh [png](case_samtoh.png), [pdf](case_samtoh.pdf) | 샘터사 | 없음 | 표기 정규화 |
| case_chungeoram [png](case_chungeoram.png), [pdf](case_chungeoram.pdf) | 청어람 | 3곳 | 표기 정규화 |
| case_sodam [png](case_sodam.png), [pdf](case_sodam.pdf) | 태일출판사 | 1곳 | 이형 표기 판정, 출판사 전거 데이터 작성 |
| case_moonji [png](case_moonji.png), [pdf](case_moonji.pdf) | 문학과지성사 | 없음 | 출판사 개체화 결과 |
| case_gamoonbee [png](case_gamoonbee.png), [pdf](case_gamoonbee.pdf) | 가문비 | 2곳 | 출판사 개체화 결과 |
| case_hanibook [png](case_hanibook.png), [pdf](case_hanibook.pdf) | 씨네이십일 | 4곳 | 출판사 개체화 결과 |
| case_busan-braille [png](case_busan-braille.png), [pdf](case_busan-braille.pdf) | 부산점자도서관 | 없음 | 출판사 개체화 결과<br><표 5> 창비 출판 그룹의 판정 근거 |

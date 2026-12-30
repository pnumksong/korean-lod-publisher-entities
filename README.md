# korean-lod-publisher-entities

- 논문은 국립중앙도서관 국가서지 LOD에 문자열로 기술된 발행처에서 출판 개체를 식별하고 출판 개체 사이에 관계를 부여하여, 출판사 개체화를 통한 시맨틱 검색의 가능성을 확인하였음.
- 코드는 논문의 출판사 개체화와 시맨틱 검색 평가를 수행함.

## 목차

- [논문](#논문)
- [코드](#코드)
- [수록 자료](#수록-자료)
- [판정 결과 유의점](#판정-결과-유의점)
- [문의](#문의)
- [폴더 구성](#폴더-구성)
- [원자료](#원자료)
- [실행 환경](#실행-환경)
- [라이선스](#라이선스)
- [폴더별 README](#폴더별-readme)

## 논문

- 송민건, 이수상 (2026). 국가서지 LOD의 출판사 개체화 연구: 한국문학 분야의 도서를 중심으로. 한국도서관·정보학회지, 57(4).
- 영문 제목: Entification of publishers in the National Library of Korea Linked Open Data: Focusing on Books in Korean Literature

## 코드

- 대상: 도서에 기재된 발행처 값(`dc:publisher` 문자열)
- 처리: 발행처 값을 출판사 개체로 식별하고, 출판사 사이에 임프린트와 계열사의 관계를 부여함
- 결과: 개체화 결과 파일, SPARQL로 질의할 수 있는 RDF 그래프
- 태그 v1.0의 코드로 집계한 값은 논문의 값과 모두 같음([논문 값 재현](paper/README.md)).

## 수록 자료

- 수록한 자료: 코드, 기준값, 사전, 출판사 판정 결과의 그림, 창비 출판 그룹의 트리플 예시
- 수록하지 않은 자료: 원자료, 전체 결과
  - 원자료를 다운로드하여 코드를 실행하면 전체 결과를 얻을 수 있음.
- 코드와 그림은 연구자가 설계한 알고리즘을 바탕으로 생성형 인공지능(Anthropic의 Claude Opus 5.5)을 활용하여 생성하였고, 연구자가 검토하였음(논문의 출판사 개체화 절).

## 판정 결과 유의점

- 발행처 표기의 병합과 출판사 사이의 관계는 알고리즘의 판정 결과로 실제 출판사 관계와 다를 수 있음.
- 관계의 방향이 실제와 반대로 판정되기도 함(논문의 논의 및 결론 장).
- 논문은 판정의 정확도를 측정하지 못하였음(논문의 논의 및 결론 장).

## 문의

연구나 코드에 관한 의견이나 문의를 논문에 기재된 제1저자의 메일 주소(mgs207@pusan.ac.kr)로 보내 주시면 확인하겠습니다.

## 폴더 구성

| 폴더 | 내용 | 논문의 장절 |
|---|---|---|
| [1_data_preparation](1_data_preparation/README.md) | 대상 도서 선정, 개체화에 필요한 표 생성 | 데이터 수집 및 정제 |
| [2_entification](2_entification/README.md) | 출판사 개체화 | 출판사 개체화 |
| [3_semantic_search](3_semantic_search/README.md) | 출판사 그래프 생성, GraphDB 적재, 질의 | 분석 방법, 시맨틱 검색 평가 |
| [4_analysis_results](4_analysis_results/README.md) | 결과 표의 수를 Python과 SPARQL로 집계 | 분석 결과 |
| [paper](paper/README.md) | 실행 결과와 논문의 값 대조 | 전체 |
| [figures](figures/README.md) | 출판 그룹과 출판사의 판정 결과 그림 27장 | 연구의 배경과 목적, 출판사 개체화,<br>출판사 개체화 결과, 시맨틱 검색 평가 |
| data | 원자료(raw), 1_data_preparation의 결과(prepared) | |
| output | 개체화 결과(entification)<br>출판사 그래프(graph)<br>질의 결과(query_results)<br>집계 결과(analysis_results)<br>대조 결과(paper) | |

- 1_data_preparation부터 4_analysis_results까지 번호 순서로 실행해야 함.
- paper의 스크립트는 논문과 같은 원자료와 대상으로 실행한 결과를 대조할 때에만 사용함.
- data와 output은 실행할 때 생성하는 폴더이며 git의 추적 대상이 아님.

## 원자료

| 원자료 | 다운로드 주소 | 논문에 사용한 버전 |
|---|---|---|
| 국가서지 LOD 도서 | [국가서지 LOD 데이터셋 다운로드](https://lod.nl.go.kr/home/dataset/datadownload.do)의<br>서지 데이터 | 2026-10-08<br>book_ttl_20261008.zip |
| 국가서지 LOD 단체명 전거 | 국가서지 LOD 데이터셋 다운로드의<br>전거 데이터 | 2026-10-08<br>Organization_ttl_20261008.zip |
| 출판사 등록정보 | 공공데이터포털<br>[전국출판업소표준데이터](https://www.data.go.kr/data/15124675/standard.do)에서<br>안내하는 지방행정 인허가 데이터<br>개방의 전국 파일(csv) | 2026-11-16 다운로드<br>153,274건 |
| ISBN 발행자번호 구간표 | ISBN 국제기구의 [RangeMessage.xml](https://www.isbn-international.org/range_file_generation) | 2026-11-05 |

### 원자료 갱신

- 논문의 분석에 활용한 원자료는 계속해서 갱신되며 지난 버전의 다운로드는 제공되지 않으나, 최신 버전의 원자료로 코드를 실행하여 그에 맞는 결과를 확인할 수 있음.
- 다른 버전으로 실행한 결과의 수는 논문과 다르므로, [논문 값 재현](paper/README.md)의 대조는 논문에 사용한 버전에서만 할 수 있음.

### 이용 조건

| 원자료 | 이용 조건 |
|---|---|
| 국가서지 LOD | "공공누리 제1유형 및 크리에이티브 커먼즈 라이선스 CC0 1.0 조건에 따라"<br>이용할 수 있음(데이터셋 다운로드 페이지의 안내) |
| 출판사 등록정보 | 이용허락범위에 제한이 없음 |
| ISBN 발행자번호 구간표 | 허가 없이 재배포할 수 없으므로<br>ISBN 국제기구에서 직접 다운로드해야 함 |

## 실행 환경

| 항목 | 내용 |
|---|---|
| 운영체제 | Windows의 Git Bash에서 확인하였으며 다른 운영체제에서는 확인하지 않았음 |
| Python | 3.12에서 확인하였으며 표준 라이브러리만 사용함 |
| 필수 명령 | bash, gzip, curl |
| GraphDB | 질의에 필요하며 GraphDB Free 12를 기준으로 함 |
| 디스크 | 원자료 약 1.2GB(다운로드한 크기)<br>실행 결과 약 1.3GB(GraphDB 저장소 제외) |
| 메모리 | 개체화 단계에서 최대 약 4.6GB |
| 실행 시간 | GraphDB를 제외한 전체 과정: 연구자 PC 기준 약 12분 소요<br>GraphDB에 적재하고 질의하는 과정: 연구자 PC 기준 약 50분 소요 |

- 실행 결과의 크기, 메모리, 실행 시간은 한국문학(KDC 810) 도서(선정한 도서 333,009권)를 기준으로 함.
- 전체 과정을 위해서 메모리 5GB, 디스크 3GB 이상의 여유를 확보하여 진행할 것을 권장함(GraphDB 제외).
- 개체화 코드는 대상 도서를 모두 메모리에 불러와 실행하므로, 도서와 발행처 표기가 많을수록 메모리 사용량이 증가함.

### GraphDB

- GraphDB 홈페이지에서 무료 라이선스를 신청하여 설치해야 함.
- 논문에서는 GraphDB Free 11.4.1을 사용하였으며, 12.0.0에서 집계한 값도 논문의 값과 모두 같음.
- GraphDB가 없어도 개체화와 Python 집계는 실행할 수 있음.
- GraphDB Free에서는 저장소를 5개까지 사용할 수 있으며, 5개를 넘으면 저장소는 생성되지만 적재와 질의가 실패함.
- 전체 과정을 위해서 저장소 3개 이상의 여유를 확보하여 진행할 것을 권장함.

## 라이선스

| 대상 | 라이선스 |
|---|---|
| 코드, 질의, 설정, 기준값, 사전, 어휘(vocabulary.ttl)<br>논문과의 대조에 사용하는 표(value_map.tsv)<br>README.md(폴더의 README.md를 포함함) | MIT([LICENSE](LICENSE)) |
| 사전 가운데 hanja_readings.tsv와 hanja_variants.tsv | Unicode License v3 함께 적용<br>([LICENSE-UNICODE](LICENSE-UNICODE))<br>Unicode Unihan Database 18.0.0에서 작성 |
| figures의 그림<br>창비 출판 그룹의 트리플 예시(changbi.ttl)<br>코드로 생성한 개체화 결과와 출판사 그래프 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

CC BY 4.0을 적용한 자료를 이용할 때에는 다음을 출처로 표시해야 함.

- 리포지터리: https://github.com/pnumksong/korean-lod-publisher-entities
- 원자료: 국립중앙도서관 국가서지 LOD, 공공데이터포털 전국출판업소표준데이터

## 폴더별 README

- 실행 순서
  - [실행 준비](1_data_preparation/README.md#실행-준비)
  - [데이터 준비](1_data_preparation/README.md#실행-명령)
  - [출판사 개체화](2_entification/README.md#실행-명령)
  - [출판사 그래프와 질의](3_semantic_search/README.md)
  - [결과 집계](4_analysis_results/README.md)
- [대상 도서 조건](1_data_preparation/README.md#대상-도서-조건)
- [출판사 개체화 알고리즘](2_entification/README.md#알고리즘)
- 결과 파일
  - [개체화 결과](2_entification/README.md#개체화-결과outputentification)
  - [출판사 그래프](3_semantic_search/README.md#출판사-그래프outputgraph)
- [논문 값 재현](paper/README.md)
- [그림](figures/README.md)

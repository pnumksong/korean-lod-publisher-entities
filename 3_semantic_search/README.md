# 출판사 그래프와 질의

3_semantic_search의 코드는 개체화 결과로 출판사 그래프를 생성하고, GraphDB에 적재하여 질의함.

- 2_entification의 명령을 실행한 뒤 같은 셸에서 다음 명령을 실행해야 함([실행 준비](../1_data_preparation/README.md#실행-준비)).

## 그래프 생성

```bash
$PY 3_semantic_search/build_publisher_graph.py $E $G
$PY 3_semantic_search/link_authorities.py $E $G $G/authority_links.ttl
gzip -k $G/publisher_graph.ttl
```

출판사 그래프는 GraphDB 없이 생성할 수 있음.

## 저장소 생성, 적재, 질의

```bash
DB=http://localhost:7200
curl -X POST $DB/rest/repositories -F "config=@3_semantic_search/graphdb_config_before.ttl"
curl -X POST $DB/rest/repositories -F "config=@3_semantic_search/graphdb_config_after.ttl"
$PY 3_semantic_search/load_turtle.py $DB publisher_before $Q/load_before.tsv 20000 $D/selected/part_*.ttl.gz
$PY 3_semantic_search/load_turtle.py $DB publisher_after $Q/load_after.tsv 20000 $D/selected/part_*.ttl.gz \
    $G/vocabulary.ttl $G/publisher_graph.ttl $G/authority_links.ttl
$PY 3_semantic_search/run_queries.py $DB publisher_before 3_semantic_search/queries/semantic_search.rq $Q/semantic_search_before.md
for q in semantic_search published_under publisher_graph_values; do
    $PY 3_semantic_search/run_queries.py $DB publisher_after 3_semantic_search/queries/$q.rq $Q/$q.md
done
```

- GraphDB를 먼저 실행해야 하며, GraphDB의 주소가 명령에 있는 주소와 다르면 변수 DB의 값을 변경해야 함.
- 위의 명령은 개체화 전(publisher_before)과 후(publisher_after)의 저장소를 각각 생성함.
- 논문은 두 저장소에 같은 질의를 적용하여 시맨틱 검색의 결과를 비교하였음(분석 방법 절, <표 6> 개체화 전과 후의 시맨틱 검색 결과).
- 저장소 생성 명령은 성공하면 아무것도 출력하지 않음.
- 설정 파일은 규칙 집합 OWL 2 RL(owl2-rl)을 적용하고 owl:sameAs 추론을 사용하지 않음.
- load_turtle.py는 출판사 그래프를 기본 그래프에 적재함.
  - 이름 있는 그래프(named graph)에 적재하면 추론된 트리플만 집계하는 질의의 값이 달라짐.

## 질의 파일

| 질의 파일(queries) | 저장소 | 내용 |
|---|---|---|
| semantic_search.rq | 전, 후 | 탐색과 추론의 결과<br>(논문의 <표 6> 개체화 전과 후의 시맨틱 검색 결과) |
| published_under.rq | 후 | 상위 출판사와 연결된 도서, 방향 미상 관계,<br>모출판사가 2개 이상인 출판사의 수 |
| publisher_graph_values.rq | 후 | 출판사 그래프의 출판사, 발행처 표기, 관계, 출판 그룹 등의 수 |

- 질의마다 번호와 제목, 결과가 Q 폴더의 md 파일에 기록됨.
- 생성한 그래프에는 후보 연결(npub:publisherAgentCandidate)이 없으므로, semantic_search.rq의 A3은 A2와 값이 같고 C4는 값이 0임.
- semantic_search.rq의 D3은 D2와 조건이 같으므로 값도 같음.

## 저자별 출판사 조회

다음 질의는 publisher_after 저장소에서 특정 저자(예: 이어령)의 도서를 발행한 출판사를 조회함.

```sparql
### 1 | 이어령의 도서를 발행한 출판사
PREFIX dc: <http://purl.org/dc/elements/1.1/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX npub: <https://pnumksong.github.io/korean-lod-publisher-entities/ns#>
SELECT ?name (COUNT(DISTINCT ?book) AS ?books)
WHERE {
  ?book dc:creator ?author ; npub:publisherAgent ?publisher .
  ?publisher rdfs:label ?name .
  FILTER(CONTAINS(STR(?author), "이어령"))
}
GROUP BY ?publisher ?name
ORDER BY DESC(?books) ?name
```

- 질의를 파일(예: author.rq)로 저장하고 다음 명령으로 실행함.
  - `$PY 3_semantic_search/run_queries.py $DB publisher_after author.rq $Q/author.md`
  - 질의의 첫 줄은 run_queries.py에 필요한 번호와 제목임.
- 논문의 조건으로 생성한 저장소에는 한국문학(KDC 810) 도서만 있으므로, 저자의 다른 도서까지 조회하려면 [저자별 출판사 확인](../1_data_preparation/README.md#저자별-출판사-확인)에 따라 도서를 함께 선정해야 함.

## 출판사 그래프(output/graph)

| 파일 | 내용 |
|---|---|
| vocabulary.ttl | 클래스와 속성의 선언 |
| publisher_graph.ttl | 출판사, 도서와 출판사의 연결, 출판사 사이의 관계 |
| authority_links.ttl | 출판사와 단체명 전거의 연결 |

- 네임스페이스는 `https://pnumksong.github.io/korean-lod-publisher-entities/ns#`이고 접두어는 `npub:`임.
- 관계를 이용하기 전에 [판정 결과 유의점](../README.md#판정-결과-유의점)을 확인할 것을 권장함.
- 출판사 그래프는 출판 개체와 기타 발행처를 구분하지 않고 발행처 개체를 모두 npub:Publisher로 나타냄(논문의 분석 방법 절).

### 어휘

- 3_semantic_search 폴더에도 같은 vocabulary.ttl이 있어, 코드를 실행하지 않아도 어휘를 확인할 수 있음.
- 출판사와 단체명 전거를 연결하는 다음 속성 3개의 선언은 3_semantic_search/link_authorities.py가 작성하는 authority_links.ttl에 있음.
  - npub:authorityLink, npub:authorityRecord, npub:otherAuthorityRecord

### 주요 속성

| 속성 | 관계 |
|---|---|
| npub:publisherAgent | 도서와 출판사 |
| npub:imprintOf | 임프린트와 모출판사 |
| npub:affiliateOf | 계열사와 모출판사 |
| npub:ancestorPublisher | 출판사와 상위 출판사(추론) |
| npub:publishedUnder | 도서와 상위 출판사(추론) |

### npub:evidence 값

- npub:evidence의 값은 관계의 근거를 나타내며, 값의 의미는 [relations.tsv 근거](../2_entification/README.md#relationstsv-근거signals-detail)의 표에 있음.

### npub:directionBasis 값

- npub:directionBasis의 값은 모출판사를 결정한 기준을 나타내며, 기준의 순서는 [관계 판정](../2_entification/README.md#마-관계-판정)에 있음.
- 출판 그룹 확정에서 추가한 관계의 값은 `출판 그룹 확정`임.

### npub:relGrade 값

- npub:relGrade의 값은 relations.tsv의 grade 열을 옮긴 것이며, 논문의 임프린트와 계열사 관계는 값이 모두 `후보`임.
- `후보`는 확정되지 않은 관계라는 의미가 아님([grade 열](../2_entification/README.md#grade-열)).

# 결과 집계

4_analysis_results의 코드는 논문의 결과 표에 있는 수를 Python과 SPARQL로 집계함.

- 3_semantic_search의 명령을 실행한 뒤 같은 셸에서 다음 명령을 실행해야 함([실행 준비](../1_data_preparation/README.md#실행-준비)).
- <표 5>(창비 출판 그룹의 판정 근거)의 수는 paper의 case_counts.py로 집계함.

## Python 집계

```bash
for n in tables_1_4 table_2_authority table_notes; do
    $PY 4_analysis_results/python/$n.py $E $D > $R/$n.txt
done
$PY 4_analysis_results/python/search_and_inference.py $E > $R/search_and_inference.txt
$PY 4_analysis_results/python/search_pairs.py $D/selected $G/publisher_graph.ttl.gz > $R/search_pairs.txt
```

## SPARQL 집계

```bash
$PY 4_analysis_results/sparql/build_stage_graphs.py $E $D $G $G/stages.nq
curl -X POST $DB/rest/repositories -F "config=@4_analysis_results/sparql/graphdb_config_stages.ttl"
$PY 4_analysis_results/sparql/load_nquads.py $DB publisher_stages $Q/load_stages.tsv 20000 $G/stages.nq
$PY 3_semantic_search/load_turtle.py $DB publisher_stages $Q/load_stages_graph.tsv 20000 $G/publisher_graph.ttl
$PY 4_analysis_results/sparql/run_stage_queries.py $DB publisher_stages 4_analysis_results/sparql/stage_queries.rq $Q/stage_queries.tsv
```

- SPARQL 집계는 Python 집계와 같은 수가 나오는지 확인하는 용도임.
- 질의는 Python으로 판정한 결과를 집계하며, 판정을 다시 수행하지 않음.
- 위의 명령은 개체화의 단계별 결과를 이름 있는 그래프로 변환하여 별도의 저장소에 적재함.
- 첫 명령(build_stage_graphs.py)은 GraphDB 없이 실행할 수 있음.
- GraphDB의 주소에는 [저장소 생성, 적재, 질의](../3_semantic_search/README.md#저장소-생성-적재-질의)에서 지정한 변수 DB를 사용함.

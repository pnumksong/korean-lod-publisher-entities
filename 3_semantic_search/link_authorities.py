# 출판사 그래프의 출판사와 국가서지 LOD 단체명 전거를 연결함
# 사용: python -I -B -X utf8 link_authorities.py <output/entification> <output/graph> <출력 authority_links.ttl>
import csv
import sys
from collections import defaultdict

csv.field_size_limit(10**9)
run, graph_dir, outp = sys.argv[1:4]
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE))
P = {r['entity']: r['publisher'] for r in rd(graph_dir + '/publisher_map.tsv')}
rep, oth = {}, defaultdict(set)
for r in rd(run + '/forms.tsv'):
    e = r['entity']
    if e and r['publisher_auth'] and e in P:
        rep.setdefault(P[e], set()).add(r['publisher_auth'])
        oth[P[e]] |= set(r['publisher_auth_other'].split())
L = ['@prefix npub: <https://pnumksong.github.io/korean-lod-publisher-entities/ns#> .', '@prefix nlk: <http://lod.nl.go.kr/resource/> .', '@prefix owl: <http://www.w3.org/2002/07/owl#> .',
     '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .', '',
     'npub:authorityLink a owl:ObjectProperty ; rdfs:domain npub:Publisher ; rdfs:label "단체명 전거 연결"@ko ; rdfs:comment "출판사와 국가서지 LOD 단체명 전거 레코드"@ko .',
     'npub:authorityRecord a owl:ObjectProperty ; rdfs:subPropertyOf npub:authorityLink ; rdfs:label "대표 전거"@ko .',
     'npub:otherAuthorityRecord a owl:ObjectProperty ; rdfs:subPropertyOf npub:authorityLink ; rdfs:label "나머지 전거"@ko .', '']
n_rep = n_oth = 0
bad = 0
for p in sorted(rep):
    if len(rep[p]) != 1:
        bad += 1
    for i in sorted(rep[p]):
        L.append('npub:publisher\\/%s npub:authorityRecord nlk:%s .' % (p, i.split(':', 1)[1]))
        n_rep += 1
    for i in sorted(oth[p] - rep[p]):
        L.append('npub:publisher\\/%s npub:otherAuthorityRecord nlk:%s .' % (p, i.split(':', 1)[1]))
        n_oth += 1
open(outp, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('출판사', len(rep), '대표 전거 트리플', n_rep, '나머지 전거 트리플', n_oth, '대표 전거가 1건이 아닌 출판사', bad)

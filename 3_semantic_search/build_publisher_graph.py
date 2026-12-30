# 개체화 결과로 출판사 그래프(어휘, 출판사, 도서와 출판사의 연결, 출판사 사이의 관계)를 생성함
# 사용: python -I -B -X utf8 build_publisher_graph.py <output/entification> <output/graph>
# 출력: vocabulary.ttl, publisher_graph.ttl, publisher_map.tsv(후보 → 발행처 개체), graph_stats.json
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

run, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
csv.field_size_limit(10**9)
VERSION = json.load(open(os.path.join(run, 'run_record.json'), encoding='utf-8'))['version']


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def lit(s):
    s = s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
    return '"' + s + '"'


def det(d, k):
    m = re.search(r'(?:^|;)' + re.escape(k) + r'=([^;]*)', d)
    return m.group(1) if m else ''


forms = rd(os.path.join(run, 'forms.tsv'))
rels = rd(os.path.join(run, 'relations.tsv'))
links = rd(os.path.join(run, 'book_links.tsv'))
ename, eforms = {}, defaultdict(list)
for r in forms:
    if r['entity']:
        ename.setdefault(r['entity'], r['entity_name'])
        eforms[r['entity']].append(r['form'])
nlink = Counter(r['entity'] for r in links if r['entity'])
par = {e: e for e in ename}


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


SAME = ('같은 개체 후보', '대등 표기 후보')
nsame = 0
for r in rels:
    a, b = r['subject'], r['object']
    if r['relation'] in SAME and a in par and b in par:
        nsame += 1
        ra, rb = find(a), find(b)
        if ra != rb:
            par[rb] = ra
comp = defaultdict(list)
for e in ename:
    comp[find(e)].append(e)
P = {}
for root, es in comp.items():
    rep = sorted(es, key=lambda e: (-nlink[e], e))[0]
    for e in es:
        P[e] = rep
NS = 'https://pnumksong.github.io/korean-lod-publisher-entities/ns#'
pref = ('@prefix npub: <%s> .\n@prefix nlk: <http://lod.nl.go.kr/resource/> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n'
        '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n@prefix foaf: <http://xmlns.com/foaf/0.1/> .\n') % NS
st = Counter()
with open(os.path.join(out, 'publisher_graph.ttl'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(pref + '\n')
    for rep in sorted(set(P.values())):
        es = sorted(comp[find(rep)])
        lines = ['npub:publisher\\/%s a npub:Publisher' % rep, '    rdfs:label %s' % lit(ename[rep])]
        for e in es:
            lines.append('    npub:entityId %s' % lit(e))
        for fm in sorted({x for e in es for x in eforms[e]}):
            lines.append('    npub:variantLabel %s' % lit(fm))
        f.write(' ;\n'.join(lines) + ' .\n\n')
        st['publishers'] += 1
        st['publisher_entities'] += len(es)
    seen = set()
    j = Counter()
    for r in links:
        b = r['book']
        if not b.startswith('nlk:'):
            st['links_skipped_book_id'] += 1
            continue
        loc = b[4:]
        k = (loc, r['value_no'])
        idx = j[k]
        j[k] += 1
        s = 'npub:stmt\\/%s_%s_%d' % (loc, r['value_no'], idx)
        lines = ['%s a npub:PublisherStatement' % s, '    npub:sourceLiteral %s' % lit(r['publisher_value']), '    npub:linkGrade %s' % lit(r['grade'])]
        if r['part'] != r['publisher_value']:
            lines.append('    npub:valuePart %s' % lit(r['part']))
        e = r['entity']
        if e:
            lines.append('    npub:resolvedTo npub:publisher\\/%s' % P[e])
        f.write(' ;\n'.join(lines) + ' .\n')
        f.write('%s npub:publisherStatement %s .\n' % (b, s))
        st['statements'] += 1
        st['statements_grade_' + r['grade']] += 1
        if e and r['grade'] in ('자동', '후보', '연결'):
            prop = 'npub:publisherAgent' if r['grade'] in ('자동', '연결') else 'npub:publisherAgentCandidate'
            key = (b, prop, P[e])
            if key not in seen:
                seen.add(key)
                f.write('%s %s npub:publisher\\/%s .\n' % (b, prop, P[e]))
                st['direct_' + prop[5:]] += 1
        f.write('\n')
    KIND = {'브랜드 → 모출판사': ('npub:imprintOf', '임프린트'), '계열 → 모출판사': ('npub:affiliateOf', '계열사'), '계열(영업 중단) → 모출판사': ('npub:affiliateOf', '계열사(영업 중단)'), '방향을 결정하지 않은 관계': ('npub:relatedWithoutDirection', '방향을 결정하지 않은 관계')}
    seen_r = set()
    n = 0
    for r in rels:
        if r['relation'] not in KIND:
            continue
        a, b = r['subject'], r['object']
        if a not in P or b not in P:
            st['rel_skipped_nonentity'] += 1
            continue
        pa, pb = P[a], P[b]
        if pa == pb:
            st['rel_skipped_same_publisher'] += 1
            continue
        prop, kname = KIND[r['relation']]
        n += 1
        node = 'npub:rel\\/R%05d' % n
        lines = ['%s a npub:PublisherRelation' % node, '    npub:relSubject npub:publisher\\/%s' % pa, '    npub:relObject npub:publisher\\/%s' % pb,
                 '    npub:relKind %s' % lit(kname), '    npub:rule %s' % lit(r['rule']), '    npub:relGrade %s' % lit(r['grade']),
                 '    npub:directionBasis %s' % lit(det(r['detail'], '방향 근거'))]
        for ev in [x for x in det(r['detail'], '근거').split('+') if x]:
            lines.append('    npub:evidence %s' % lit(ev))
        if prop == 'npub:affiliateOf':
            sy, bb = det(r['detail'], '전환 연도'), det(r['detail'], '전환 전 도서 수')
            if sy.isdigit():
                lines.append('    npub:switchYear %s^^xsd:gYear' % lit(sy))
            if bb.isdigit():
                lines.append('    npub:booksBefore %s^^xsd:integer' % lit(bb))
        f.write(' ;\n'.join(lines) + ' .\n')
        key = (pa, prop, pb)
        if key not in seen_r:
            seen_r.add(key)
            f.write('npub:publisher\\/%s %s npub:publisher\\/%s .\n' % (pa, prop, pb))
            st['direct_' + prop[5:]] += 1
        f.write('\n')
        st['relations_' + kname] += 1
with open(os.path.join(out, 'publisher_map.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('entity\tpublisher\n')
    for e in sorted(P):
        f.write('%s\t%s\n' % (e, P[e]))
VOC = pref + '''
<https://pnumksong.github.io/korean-lod-publisher-entities/ns> a owl:Ontology ;
    rdfs:label "국가서지 LOD 출판사 개체화 연구용 어휘"@ko ;
    owl:versionInfo "''' + VERSION + '''" ;
    rdfs:comment "dc:publisher 문자열을 변경하지 않고 출판사 개체와 관계를 추가하는 연구용 어휘이며, 관계는 모두 알고리즘의 판정 결과임"@ko .

npub:Publisher a owl:Class ; rdfs:subClassOf foaf:Organization ; rdfs:label "출판사"@ko ;
    rdfs:comment "같은 출판사로 판정한 후보(이형 표기, 출판사명 변경, 다른 문자 표기)를 병합한 출판사 개체"@ko .
npub:PublisherStatement a owl:Class ; rdfs:label "발행처 값 해석"@ko ;
    rdfs:comment "도서의 dc:publisher 값마다 해석한 출판사와 연결 등급을 나타냄(여러 발행처를 나열한 값은 분해한 이름마다 나타냄)"@ko .
npub:PublisherRelation a owl:Class ; rdfs:label "출판사 관계"@ko ;
    rdfs:comment "임프린트, 계열사, 방향을 결정하지 않은 관계마다 근거와 속성을 나타냄(방향을 결정하지 않은 관계에서는 relSubject와 relObject의 순서에 의미가 없음)"@ko .
npub:Imprint a owl:Class ; rdfs:subClassOf npub:Publisher ; rdfs:label "임프린트"@ko .
npub:Affiliate a owl:Class ; rdfs:subClassOf npub:Publisher ; rdfs:label "계열사"@ko .

npub:publisherAgent a owl:ObjectProperty ; rdfs:range npub:Publisher ; rdfs:label "발행 주체(자동 연결)"@ko ;
    rdfs:comment "도서를 발행처 값으로 해석된 발행 주체 출판사에 연결함(명시 관계만, 속성 사슬 없음)"@ko .
npub:publisherAgentCandidate a owl:ObjectProperty ; rdfs:range npub:Publisher ; rdfs:label "발행 주체(후보 연결)"@ko ;
    owl:propertyChainAxiom ( npub:publisherAgentCandidate npub:imprintOf ) ;
    rdfs:comment "도서를 발행 주체 출판사에 연결함(표기의 연결 등급이 후보인 연결)"@ko .
npub:parentPublisher a owl:ObjectProperty ; rdfs:domain npub:Publisher ; rdfs:range npub:Publisher ; rdfs:label "모출판사"@ko .
npub:publishedUnder a owl:ObjectProperty ; rdfs:range npub:Publisher ; rdfs:label "산하 계열사 출판"@ko ;
    owl:propertyChainAxiom ( npub:publisherAgent npub:ancestorPublisher ) ;
    rdfs:comment "도서를 발행 주체 출판사의 상위 출판사에 연결함(임프린트, 계열사, 계열사(영업 중단) 관계의 모든 단계)"@ko .
npub:imprintOf a owl:ObjectProperty ; rdfs:subPropertyOf npub:parentPublisher ; rdfs:domain npub:Imprint ; rdfs:label "임프린트의 모출판사"@ko .
npub:affiliateOf a owl:ObjectProperty ; rdfs:subPropertyOf npub:parentPublisher ; rdfs:domain npub:Affiliate ; rdfs:label "계열사의 모출판사"@ko .
npub:childPublisher a owl:ObjectProperty ; owl:inverseOf npub:parentPublisher ; rdfs:label "하위 출판사"@ko .
npub:ancestorPublisher a owl:ObjectProperty, owl:TransitiveProperty ; rdfs:domain npub:Publisher ; rdfs:range npub:Publisher ; rdfs:label "상위 출판사"@ko ;
    rdfs:comment "모출판사 관계를 모든 단계로 확장함(이행 속성, OWL 2 RL prp-trp). parentPublisher는 이행 속성이 아님"@ko .
npub:parentPublisher rdfs:subPropertyOf npub:ancestorPublisher .
npub:sameGroupAs a owl:ObjectProperty ; owl:propertyChainAxiom ( npub:parentPublisher npub:childPublisher ) ; rdfs:label "같은 출판 그룹"@ko ;
    rdfs:comment "같은 모출판사를 둔 출판사를 연결하며, 자기 자신과의 트리플도 생김(속성 사슬, OWL 2 RL prp-spo2)"@ko .
npub:relatedWithoutDirection a owl:ObjectProperty, owl:SymmetricProperty ; rdfs:domain npub:Publisher ; rdfs:range npub:Publisher ; rdfs:label "방향을 결정하지 않은 관계"@ko ;
    rdfs:comment "임프린트와 계열사 관계가 순환하여 방향을 결정하지 않은 두 출판사를 연결하며, parentPublisher의 하위 속성이 아니므로 상위 출판사, 같은 출판 그룹, 산하 계열사 출판의 추론에 포함되지 않음"@ko .
npub:hasImprint a owl:ObjectProperty ; owl:inverseOf npub:imprintOf ; rdfs:subPropertyOf npub:childPublisher ; rdfs:label "임프린트"@ko .
npub:hasAffiliate a owl:ObjectProperty ; owl:inverseOf npub:affiliateOf ; rdfs:subPropertyOf npub:childPublisher ; rdfs:label "계열사"@ko .
npub:publisherStatement a owl:ObjectProperty ; rdfs:range npub:PublisherStatement ; rdfs:label "발행처 값 해석"@ko .
npub:resolvedTo a owl:ObjectProperty ; rdfs:domain npub:PublisherStatement ; rdfs:range npub:Publisher ; rdfs:label "해석된 출판사"@ko .
npub:relSubject a owl:ObjectProperty ; rdfs:domain npub:PublisherRelation ; rdfs:label "관계의 하위 출판사"@ko .
npub:relObject a owl:ObjectProperty ; rdfs:domain npub:PublisherRelation ; rdfs:label "관계의 모출판사"@ko .
npub:sourceLiteral a owl:DatatypeProperty ; rdfs:label "원 문자열"@ko .
npub:valuePart a owl:DatatypeProperty ; rdfs:label "분해한 이름"@ko .
npub:linkGrade a owl:DatatypeProperty ; rdfs:label "연결 등급"@ko .
npub:variantLabel a owl:DatatypeProperty ; rdfs:label "발행처 표기"@ko .
npub:entityId a owl:DatatypeProperty ; rdfs:label "후보 번호(실행할 때 생성)"@ko .
npub:relKind a owl:DatatypeProperty ; rdfs:label "관계의 종류"@ko .
npub:evidence a owl:DatatypeProperty ; rdfs:label "근거의 종류"@ko .
npub:directionBasis a owl:DatatypeProperty ; rdfs:label "방향 근거"@ko .
npub:rule a owl:DatatypeProperty ; rdfs:label "규칙"@ko .
npub:relGrade a owl:DatatypeProperty ; rdfs:label "관계 등급"@ko .
npub:switchYear a owl:DatatypeProperty ; rdfs:label "전환 연도(인허가 연도)"@ko .
npub:booksBefore a owl:DatatypeProperty ; rdfs:label "전환 전 도서 수"@ko .
'''
open(os.path.join(out, 'vocabulary.ttl'), 'w', encoding='utf-8', newline='\n').write(VOC)
st['entities'] = len(ename)
st['same_rows_used'] = nsame
st['merged_publishers_with_2plus'] = sum(1 for es in comp.values() if len(es) > 1)
rec = dict(version=VERSION, run=run, stats=dict(sorted(st.items())))
json.dump(rec, open(os.path.join(out, 'graph_stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(rec['stats'], ensure_ascii=False, indent=1))

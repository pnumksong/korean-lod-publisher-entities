# 입력과 개체화의 단계별 결과를 이름 있는 그래프(N-Quads)로 변환함
# 판정 결과와 근거만 변환하며, 미리 집계한 수는 없음
# 그래프
#   input: 입력
#   normalization: 가. 표기 정규화
#   authority_registry: 나. 단체명 전거 및 출판사 등록정보 대조
#   variant_judgment: 다. 이형 표기 판정
#   entity_merge: 라. 발행처 개체 병합
#   relation_judgment: 마. 관계 판정과 바. 출판 그룹 확정
# 사용: python -I -B -X utf8 build_stage_graphs.py <output/entification> <data/prepared> <output/graph> <출력 stages.nq>
import csv, os, sys, json
from collections import Counter
csv.field_size_limit(10**9)
run, inp, graph_dir, out = sys.argv[1:5]
NP = 'https://pnumksong.github.io/korean-lod-publisher-entities/ns#'
NLK = 'http://lod.nl.go.kr/resource/'
RDF_TYPE = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type'
LABEL = 'http://www.w3.org/2000/01/rdf-schema#label'
G = {k: '<%sgraph/%s>' % (NP, k) for k in ('input', 'normalization', 'authority_registry', 'variant_judgment', 'entity_merge', 'relation_judgment')}


def rd(p, q=csv.QUOTE_NONE):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=q))


def lit(s):
    s = s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
    return '"' + s + '"'


def ilit(n):
    return '"%d"^^<http://www.w3.org/2001/XMLSchema#integer>' % n


def iri(s):
    return '<' + s + '>'


def nlk(x):
    assert x.startswith('nlk:'), x
    return iri(NLK + x[4:])


def p(n):
    return iri(NP + n)


st = Counter()
fo = open(out, 'w', encoding='utf-8', newline='\n')


def q(s, pr, o, g):
    fo.write('%s %s %s %s .\n' % (s, pr, o, G[g]))
    st[g] += 1


kr = rd(os.path.join(inp, 'books.tsv'))
keep = {r['id'] for r in kr}
for r in rd(os.path.join(inp, 'books_selected.tsv')):
    q(nlk(r['id']), p('prefilterResult'), lit('남김' if r['id'] in keep else '제외'), 'input')
for r in kr:
    q(nlk(r['id']), p('inputValueCount'), ilit(len([x for x in r['publisher'].split(' | ') if x.strip()])), 'input')
seen = set()
for r in rd(os.path.join(inp, 'isbn_by_book.tsv')):
    if r['registrant'] and r['book_id'] in keep and (r['book_id'], r['registrant']) not in seen:
        seen.add((r['book_id'], r['registrant']))
        q(nlk(r['book_id']), p('isbnRegistrant'), lit(r['registrant']), 'input')

F = rd(os.path.join(run, 'forms.tsv'))
FID = {}
for i, r in enumerate(F, 1):
    f = p('form/F%05d' % i)
    FID[r['form']] = f
    q(f, iri(RDF_TYPE), p('PublisherForm'), 'normalization')
    q(f, p('formText'), lit(r['form']), 'normalization')
    q(f, p('splitKind'), lit(r['value_kind']), 'normalization')
    if r['normalized_name']:
        q(f, p('normalizedName'), lit(r['normalized_name']), 'normalization')
    if r['entity']:
        q(f, p('inCandidate'), p('candidate/' + r['entity']), 'normalization')
    for x in [y.strip() for y in r['value_parts'].split('|') if y.strip()]:
        q(f, p('splitPart'), lit(x), 'normalization')
j = Counter()
miss = 0
for r in rd(os.path.join(run, 'book_links.tsv')):
    loc = r['book'][4:]
    k = (loc, r['value_no'])
    s = p('stmt/%s_%s_%d' % (loc, r['value_no'], j[k]))
    j[k] += 1
    q(s, p('ofBook'), nlk(r['book']), 'normalization')
    q(s, p('valueNo'), ilit(int(r['value_no'])), 'normalization')
    q(s, p('partText'), lit(r['part']), 'normalization')
    if r['part'] in FID:
        q(s, p('toForm'), FID[r['part']], 'normalization')
    else:
        miss += 1
    if r['entity']:
        q(s, p('toCandidate'), p('candidate/' + r['entity']), 'normalization')
st['stmt_without_form'] = miss

E = {}
for r in F:
    if r['entity']:
        E.setdefault(r['entity'], r)
for e, r in sorted(E.items()):
    c = p('candidate/' + e)
    q(c, iri(RDF_TYPE), p('Candidate'), 'authority_registry')
    q(c, iri(LABEL), lit(r['entity_name']), 'authority_registry')
    q(c, p('authStatus'), lit(r['identifier_status']), 'authority_registry')
    for x in r['identifier'].split():
        q(c, p('authority'), nlk(x), 'authority_registry')
    if r['official_reg_names'].strip():
        q(c, p('officialRegName'), lit(r['official_reg_names'].strip()), 'authority_registry')
    q(c, p('publisherType'), lit(r['publisher_type']), 'authority_registry')
    for x in r['rules'].split():
        q(c, p('rule'), lit(x), 'authority_registry')

PM = {r['entity']: r['publisher'] for r in rd(os.path.join(graph_dir, 'publisher_map.tsv'))}
pa = {}
for e, r in sorted(E.items()):
    q(p('candidate/' + e), p('mergedInto'), p('publisher/' + PM[e]), 'entity_merge')
    if r['publisher_auth']:
        pa.setdefault(PM[e], set()).add(r['publisher_auth'])
for x, s_ in sorted(pa.items()):
    for a in sorted(s_):
        q(p('publisher/' + x), p('representativeAuthority'), nlk(a), 'entity_merge')
st['publisher_auth_multi'] = sum(len(v) > 1 for v in pa.values())

RES = {'같은 개체 후보', '대등 표기 후보', '다른 개체'}
for i, r in enumerate(rd(os.path.join(run, 'relations.tsv')), 1):
    g = 'variant_judgment' if r['relation'] in RES else 'relation_judgment'
    n = p('judgment/J%05d' % i)
    q(n, iri(RDF_TYPE), p('PairJudgment'), g)
    q(n, p('judgmentSubject'), p('candidate/' + r['subject']), g)
    q(n, p('judgmentObject'), p('candidate/' + r['object']), g)
    q(n, p('judgmentLabel'), lit(r['relation']), g)
    q(n, p('judgmentGrade'), lit(r['grade']), g)
    q(n, p('judgmentReason'), lit(r['reason']), g)
    q(n, p('judgmentRule'), lit(r['rule']), g)
    d = r['detail']
    for k_, v_ in (kv.split('=', 1) for kv in d.split(';') if '=' in kv):
        if k_ == '근거':
            for x in v_.split('+'):
                if x:
                    q(n, p('evidence'), lit(x), g)
        elif k_ == '방향 근거':
            q(n, p('directionBasis'), lit(v_), g)
        elif k_ == '사유':
            q(n, p('reason'), lit(v_), g)
        elif k_ == '변경 전 판정':
            q(n, p('previousLabel'), lit(v_), g)
fo.close()
print(json.dumps(dict(st), ensure_ascii=False, indent=1))

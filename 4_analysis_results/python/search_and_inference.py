# 논문의 시맨틱 검색 평가 절에 있는 탐색과 추론의 값을 SPARQL 질의와 같은 정의로 개체화 결과에서 집계함
# 사용: python -I -B -X utf8 search_and_inference.py <output/entification>
import csv, gzip, os, sys
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
p = sys.argv[1]
def rd(f):
    q = p + '/' + f
    h = open(q, encoding='utf-8', newline='') if os.path.exists(q) else gzip.open(q + '.gz', 'rt', encoding='utf-8', newline='')
    return csv.DictReader(h, delimiter='\t', quoting=csv.QUOTE_NONE)
forms = list(rd('forms.tsv'))
pub = {r['entity']: r['publisher'] for r in forms if r['entity']}
nm = {r['entity']: r['entity_name'] for r in forms}
KIND = {'브랜드 → 모출판사': 'imp', '계열 → 모출판사': 'aff', '계열(영업 중단) → 모출판사': 'aff'}
par, kind = {}, {}
for r in rd('relations.tsv'):
    if r['relation'] in KIND and r['subject'] in pub and r['object'] in pub:
        c, q = pub[r['subject']], pub[r['object']]
        par[c] = q
        kind[c] = KIND[r['relation']]
def anc(c):
    out, x, seen = [], c, set()
    while x in par and x not in seen:
        seen.add(x)
        x = par[x]
        out.append(x)
    return out
A = {c: anc(c) for c in par}
pairs = sum(len(v) for v in A.values())
print('P1 상위 출판사와의 쌍', pairs, '하위 출판사', len(A), '상위 출판사', len({a for v in A.values() for a in v}))
print('P2 2단계 이상으로만 연결된 쌍', sum(max(0, len(v) - 1) for v in A.values()))
agent = defaultdict(set)
roles = Counter()
for r in rd('book_links.tsv'):
    roles[(r['role'], r['grade'])] += 1
    if r['grade'] == '연결' and r['entity'] in pub:
        agent[r['book']].add(pub[r['entity']])
print('book_links 역할과 등급', roles.most_common(6))
ch = defaultdict(set)
for c, q in par.items():
    ch[q].add(c)
pubbooks = defaultdict(set)
for b, s in agent.items():
    for g in s:
        pubbooks[g].add(b)
st, pr, rb = set(), set(), set()
for a, q in par.items():
    if kind[a] != 'imp':
        continue
    for c in ch[q]:
        if c != a:
            st.add(a); pr.add((a, c))
            rb |= {b for b in pubbooks[c] if a not in agent[b]}
print('B1 출발 임프린트', len(st), '쌍', len(pr), '도서', len(rb))
mh = [g for g in set(pub.values()) if nm.get(g) == '문학동네']
for g in mh:
    net = {c for c in A if g in A[c]} | {g}
    print('P3 문학동네 출판 그룹', len(net))
tri, bks, ups = 0, set(), set()
k2 = 0
for b, s in agent.items():
    new = set()
    for g in s:
        for a in A.get(g, []):
            if a not in s:
                new.add(a)
    if new:
        tri += len(new); bks.add(b); ups |= new
        if len(new) >= 2:
            k2 += 1
print('U2 트리플', tri, '도서', len(bks), '상위 출판사', len(ups))
print('U4 상위 출판사가 2개 이상인 도서', k2)

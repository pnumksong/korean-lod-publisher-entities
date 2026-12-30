# 표 1 ~ 표 4의 수를 개체화 결과에서 집계함
# 사용: python -I -B -X utf8 tables_1_4.py <output/entification> <data/prepared>
import csv, os, re, sys
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
DIRS = sys.argv[1:3]


def rd(n, q=csv.QUOTE_MINIMAL):
    with open(next(q for q in (os.path.join(d, n + '.tsv') for d in DIRS) if os.path.exists(q)), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=q))


class UF:
    def __init__(s):
        s.p = {}

    def f(s, x):
        s.p.setdefault(x, x)
        while s.p[x] != x:
            s.p[x] = s.p[s.p[x]]
            x = s.p[x]
        return x

    def u(s, a, b):
        s.p[s.f(a)] = s.f(b)


F, B, R = rd('forms'), rd('book_links'), rd('relations')
K = rd('books', csv.QUOTE_NONE)
p = print
p('## 표 1 표기 정규화 결과')
p('대상 도서', len({r['id'] for r in K}))
vals = {r['id']: [x for x in r['publisher'].split(' | ') if x.strip()] for r in K}
p('입력에서 발행처가 없는 도서', sum(not v for v in vals.values()), '/ 입력의 발행처 값', sum(map(len, vals.values())))
bv = {(r['book'], r['value_no']): r['publisher_value'] for r in B}
p('book_links 발행처 값(도서, 순번)', len(bv), '도서', len({b for b, _ in bv}))
link = defaultdict(set)
for r in B:
    link[r['book']].add(r['entity'])
p('연결된 개체가 없는 도서', sum(s == {''} for s in link.values()), '연결된 도서', sum(s != {''} for s in link.values()))
names = set(bv.values())
s1 = {r['form']: r['value_kind'] for r in F}
p('서로 다른 값', len(names), '분해하여 얻은 이름', len(set(s1) - names), 'forms 줄', len(F), '고유', len(s1))
nonpub = {r['publisher_value'] for r in B if not r['entity']}
dec = {f for f in s1 if s1[f] in ('여러 발행처를 나열한 값', '띄어쓰기로 구분한 값')}
p('출판사가 아닌 표기', len(nonpub), '분해 전의 값', len(dec), '남은 표기', len(set(s1) - nonpub - dec))
byE = defaultdict(list)
for r in F:
    if r['entity']:
        byE[r['entity']].append(r)
p('후보', len(byE))
E = {e: v[0] for e, v in byE.items()}

p('\n## 표 2 자료별 대응')
auth = {e for e, r in E.items() if r['identifier_status'] == '부여'}
reg = {e for e, r in E.items() if r['official_reg_names'].strip()}
p('전거', len(auth), Counter((r['identifier_status'], len(r['identifier'].split())) for r in E.values()))
p('등록', len(reg))
brg = defaultdict(set)
for r in rd('isbn_by_book', csv.QUOTE_NONE):
    if r['registrant']:
        brg[r['book_id']].add(r['registrant'])
val_n = Counter(b for b, _ in bv)
pt = defaultdict(list)
for r in B:
    pt[r['book']].append(r)
num = {k: set() for k in ('값이 1건인 도서', '값과 성분이 1건인 도서', '연결된 후보가 1개인 도서', '모든 도서')}
for b, rs in pt.items():
    if b not in brg:
        continue
    es = {r['entity'] for r in rs if r['entity']}
    num['모든 도서'] |= es
    if val_n[b] == 1:
        num['값이 1건인 도서'] |= es
    if len(rs) == 1:
        num['값과 성분이 1건인 도서'] |= es
    if len(es) == 1:
        num['연결된 후보가 1개인 도서'] |= es
for k, s in num.items():
    p('발행자번호,', k, len(s), '/ 대응 없음', len(set(E) - s - auth - reg))

p('\n## 표 2 유형', Counter(r['publisher_type'] for r in E.values()))
p('유형 규칙', Counter((r['publisher_type'], next(x for x in r['rules'].split() if x.startswith('R4.') and x != 'R4.9')) for r in E.values()))

p('\n## 쌍')


def key(r):
    return tuple(sorted((r['subject'], r['object'])))


for k, v in Counter(r['relation'] for r in R).most_common():
    p(k, v, '고유 쌍', len({key(r) for r in R if r['relation'] == k}))
RES = {'같은 개체 후보', '대등 표기 후보'}
DIF = '다른 개체'
rt = [r for r in R if r['relation'] not in RES and r['relation'] != DIF]
lt = [r for r in R if r['relation'] in RES or r['relation'] == DIF]
p('관계 판정 전체', len(rt), '고유 쌍', len({key(r) for r in rt}), '출판 그룹 확정에서 추가한 쌍', sum(r['reason'] == '출판 그룹 확정에서 추가한 관계' for r in rt))
p('이형 표기와 개체 구별 전체', len(lt), '고유 쌍', len({key(r) for r in lt}), '두 판정에 모두 있는 쌍', len({key(r) for r in lt} & {key(r) for r in rt}))
u = UF()
for r in R:
    if r['relation'] in RES:
        u.u(r['subject'], r['object'])
P = {e: r['publisher'] for e, r in E.items()}
p('이형 표기 쌍의 연결 요소', len({u.f(e) for e in E}), 'publisher 열의 값', len(set(P.values())), '서로 다른 조합', len({(u.f(e), P[e]) for e in E}))
p('대표 전거가 있는 발행처 개체', len({P[e] for e in E if E[e]['publisher_auth']}))

UP = {'브랜드 → 모출판사': '임프린트', '계열 → 모출판사': '계열사', '계열(영업 중단) → 모출판사': '계열사(중단)'}
rel = [r for r in R if r['relation'] in UP]


def ev(r):
    m = re.search(r'(?:^|;)근거=([^;]*)', r['detail'])
    return set(m.group(1).split('+')) if m else set()


p('\n## 표 3 소계', len(rel))
c = Counter()
for r in rel:
    v = ev(r)
    c['그룹 확정' if r['reason'] == '출판 그룹 확정에서 추가한 관계' else '주기' if '주기사항 기재' in v else '기재나 병기' if v & {'복수 발행처 기재', '병기'} else '나머지'] += 1
p(c, sum(c.values()))
p('나머지의 근거 조합', Counter('+'.join(sorted(ev(r))) for r in rel if r['reason'] != '출판 그룹 확정에서 추가한 관계' and not ev(r) & {'주기사항 기재', '복수 발행처 기재', '병기'}))


def reasons(r):
    return '/'.join(x[3:] for x in r['detail'].split(';') if x.startswith('사유='))


for k, v in Counter((r['relation'], r['rule'], r['reason'], reasons(r)) for r in rt if r['relation'] not in UP).most_common():
    p('  ', v, k)

p('\n## 표 4 출판사 개체화 결과')
par, kind = defaultdict(set), {}
for r in rel:
    a, b = P.get(r['subject'], r['subject']), P.get(r['object'], r['object'])
    par[a].add(b)
    kind[a] = UP[r['relation']]
p('하위 출판사', len(par), '모출판사가 2개 이상인 출판사', sum(len(v) > 1 for v in par.values()), Counter(kind.values()))
g = UF()
for a, s in par.items():
    for b in s:
        g.u(a, b)
mem = set(g.p)
comp = defaultdict(set)
for x in list(mem):
    comp[g.f(x)].add(x)
tops = {x for x in mem if x not in par}
p('그룹', len(comp), '최상위', len(tops), '그룹마다 최상위 모출판사 1개', all(len(x & tops) == 1 for x in comp.values()), '구성원', len(mem))
for b in sorted(comp.values(), key=lambda b: (-len(b), min(b)))[:3]:
    p('  큰 그룹', len(b), [E[t]['entity_name'] if t in E else t for t in sorted(b & tops)])
typ = defaultdict(set)
for e in E:
    typ[P[e]].add(E[e]['publisher_type'])
pubs = {x for x in typ if '출판사' in typ[x]}
p('출판 개체', len(pubs | mem), '단일 출판사', len(pubs - mem), '기타', len(set(typ) - pubs - mem))

p('\n## 관계와 이형 표기의 근거')
G = {'주기': {'주기사항 기재'}, '번호': {'발행자번호 공유(대상 도서)', '발행자번호 공유(국가서지 LOD 도서 전체)'}, '기재나 병기': {'복수 발행처 기재', '병기'}, '전화': {'등록 전화번호 일치'}}
ALL = set().union(*G.values())
for lab, S in (('모든 판정', R), ('임프린트와 계열사', rel), ('관계와 이형 표기(출판 그룹 확정에서 추가한 관계 제외)', [r for r in R if r['relation'] in UP or r['relation'] in RES])):
    m4 = [r for r in S if ev(r) & ALL]
    p(lab, '근거 4가지 가운데 1가지 이상이 있는 쌍', len(m4), {n: sum(bool(ev(r) & t) for r in m4) for n, t in G.items()}, dict(Counter(r['relation'] for r in m4)))
p('이형 표기의 근거 조합', Counter('+'.join(sorted(ev(r))) for r in R if r['relation'] in RES).most_common(14))

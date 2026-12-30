# <표 2>(대조, 이형 표기 판정, 발행처 개체 병합 결과)의 단체명 전거: 대조하여 부여한 후보와 병합한 뒤 연결한 후보(규칙 R9.1)를 구분함
# 사용: python -I -B -X utf8 table_2_authority.py <output/entification> <data/prepared>
import csv, os, sys
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
DIRS = sys.argv[1:3]


def rd(n, q=csv.QUOTE_MINIMAL):
    with open(next(q for q in (os.path.join(d, n + '.tsv') for d in DIRS) if os.path.exists(q)), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=q))


F, B = rd('forms'), rd('book_links')
E = {}
for r in F:
    if r['entity']:
        E.setdefault(r['entity'], r)
auth = {e for e, r in E.items() if r['identifier_status'] == '부여'}
r91 = {e for e, r in E.items() if 'R9.1' in r['rules'].split()}
print('전거가 부여된 후보', len(auth), '/ 규칙 R9.1(병합한 발행처 개체의 전거를 연결)이 기재된 후보', len(r91 & auth), '/ R9.1이 없는 후보', len(auth - r91))
print('R9.1 후보의 유형', Counter(E[e]['publisher_type'] for e in sorted(r91)))
print('R9.1 후보의 예', [(E[e]['entity_name'], E[e]['identifier'], E[E[e]['publisher']]['entity_name']) for e in sorted(r91)[:8]])
reg = {e for e, r in E.items() if r['official_reg_names'].strip()}
brg = defaultdict(set)
for r in rd('isbn_by_book', csv.QUOTE_NONE):
    if r['registrant']:
        brg[r['book_id']].add(r['registrant'])
pt = defaultdict(set)
for r in B:
    pt[r['book']].add(r['entity'])
num = set()
for b, es in pt.items():
    es = es - {''}
    if b in brg and len(es) == 1 and len([1 for r in ()]) == 0:
        num |= es
cnt = Counter(r['book'] for r in B)
num = {next(iter(pt[b] - {''})) for b in pt if b in brg and cnt[b] == 1 and pt[b] - {''}}
print('발행자번호', len(num))
print('대응 없음', len(set(E) - auth - reg - num), '/ R9.1을 제외한 대응 없음', len(set(E) - (auth - r91) - reg - num))
print('R9.1 후보 가운데 등록도 번호도 없는 후보', len(r91 - reg - num))

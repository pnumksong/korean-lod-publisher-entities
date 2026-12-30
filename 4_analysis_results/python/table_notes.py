# 표 1, 표 2, 표 4 비고의 수를 개체화 결과에서 집계함
# 사용: python -I -B -X utf8 table_notes.py <output/entification> <data/prepared>
import csv, os, sys
from collections import Counter, defaultdict
csv.field_size_limit(10**9)
DIRS = sys.argv[1:3]


def rd(n):
    with open(next(q for q in (os.path.join(d, n + '.tsv') for d in DIRS) if os.path.exists(q)), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


F, R = rd('forms'), rd('relations')
p = print

p('## 표 1 발행처 개체 후보: 표기 2개 이상이 통합된 후보')
fe = defaultdict(list)
for r in F:
    if r['entity']:
        fe[r['entity']].append(r['form'])
p('후보가 있는 표기', sum(map(len, fe.values())), '후보', len(fe))
multi = {e: v for e, v in fe.items() if len(v) > 1}
p('표기가 2개 이상인 후보', len(multi), '통합된 표기', sum(map(len, multi.values())), '줄어든 수', sum(map(len, multi.values())) - len(multi))
p('표기가 1개인 후보', len(fe) - len(multi))
p('후보마다 표기 수의 분포', sorted(Counter(len(v) for v in fe.values()).items())[:8])

p()
p('## 표 2 발행처 개체: 후보 2개 이상이 병합된 개체')
ep = {}
for r in F:
    if r['entity']:
        if r['entity'] in ep and ep[r['entity']] != r['publisher']:
            p('!! 후보의 발행처 개체 번호가 표기마다 다름', r['entity'])
        ep[r['entity']] = r['publisher']
pe = defaultdict(set)
for e, x in ep.items():
    pe[x].add(e)
p('후보', len(ep), '발행처 개체', len(pe), '발행처 개체 번호가 없는 후보', sum(not x for x in ep.values()))
mp = {x: v for x, v in pe.items() if len(v) > 1}
p('후보가 2개 이상인 발행처 개체', len(mp), '병합된 후보', sum(map(len, mp.values())), '줄어든 수', sum(map(len, mp.values())) - len(mp))
p('후보가 1개인 발행처 개체', len(pe) - len(mp))
p('개체마다 후보 수의 분포', sorted(Counter(len(v) for v in pe.values()).items())[:8])

p()
p('## 표 4 기타 발행처의 유형별 수')
s4 = {}
for r in F:
    if r['entity']:
        if r['entity'] in s4 and s4[r['entity']] != r['publisher_type']:
            p('!! 후보의 유형이 표기마다 다름', r['entity'])
        s4[r['entity']] = r['publisher_type']
typ = defaultdict(set)
for e, x in ep.items():
    typ[x].add(s4[e])
UP = {'브랜드 → 모출판사', '계열 → 모출판사', '계열(영업 중단) → 모출판사'}
mem = set()
for r in R:
    if r['relation'] in UP:
        mem.add(ep.get(r['subject'], r['subject']))
        mem.add(ep.get(r['object'], r['object']))
p('출판 그룹 구성원', len(mem), '발행처 개체에 없는 구성원', len(mem - set(pe)))
pubs = {x for x in typ if '출판사' in typ[x]}
other = set(typ) - pubs - mem
p('출판 개체', len(pubs | mem), '기타 발행처', len(other))
c = Counter(next(iter(typ[x])) if len(typ[x]) == 1 else '유형이 다른 후보를 병합' for x in sorted(other))
p('기타 발행처의 유형', dict(c), '합', sum(c.values()))
p('유형이 다른 후보를 병합한 기타 발행처의 유형 조합', Counter(' + '.join(sorted(typ[x])) for x in sorted(other) if len(typ[x]) > 1).most_common())
cm = Counter(next(iter(typ[x])) if len(typ[x]) == 1 else '유형이 다른 후보를 병합' for x in sorted(mem - pubs))
p('유형에 출판사가 없는 그룹 구성원', len(mem - pubs), dict(cm))

p()
p('## 표 2 이형 표기: 같은 개체 후보의 구성')
same = [r for r in R if r['relation'] == '같은 개체 후보']
succ = sum(r['reason'] == '이전 단체와 이후 단체의 전거' and r['rule'] == 'R6.8c' for r in same)
p('같은 개체 후보의 쌍', len(same), '이전 단체와 이후 단체', succ, '나머지', len(same) - succ)

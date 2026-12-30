# 논문의 표에 없는 수와 개별 사례의 수를 집계함
# 논문과 같은 원자료와 대상 도서(KDC 810)로 실행한 경우에만 사용함
# 사용: python -I -B -X utf8 case_counts.py <output/entification> <data/prepared> <registry.tsv.gz> <publisher_authority_types.tsv> <단체명 전거 zip>
import csv, gzip, io, os, re, sys, zipfile
from collections import defaultdict
csv.field_size_limit(10**9)
DIRS, REG, PT, OZ = sys.argv[1:3], *sys.argv[3:6]


def rd(n, q=csv.QUOTE_NONE):
    with open(next(q for q in (os.path.join(d, n + '.tsv') for d in DIRS) if os.path.exists(q)), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=q))


bad = []


def out(place, want, got):
    ok = '같음' if want == got else '다름'
    if want != got:
        bad.append(place)
    print(ok, '|', place, '| 집계', got, '| 논문', want)


F, B, R = rd('forms', csv.QUOTE_MINIMAL), rd('book_links', csv.QUOTE_MINIMAL), rd('relations', csv.QUOTE_MINIMAL)
ALL, KR, O = rd('books_selected'), rd('books'), rd('org_table')
IS = defaultdict(set)
for r in rd('isbn_by_book'):
    if r['registrant']:
        IS[r['book_id']].add(r['registrant'])
N = defaultdict(list)
for r in rd('book_notes'):
    N[r['book']].append(r['note'])
pubt = {x.strip() for x in open(PT, encoding='utf-8') if x.strip() and not x.startswith('#')}
pubt = {x.split('\t')[0] for x in pubt}
with gzip.open(REG, 'rt', encoding='utf-8', newline='') as f:
    G = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))

kbooks = {b for b, s in IS.items() if '978-89-992' in s}
forms = {v.strip() for r in ALL if r['id'] in kbooks for v in r['publisher'].split(' | ') if v.strip()}
out('연구의 배경과 목적: 978-89-992 도서의 발행처 표기', 10, len(forms))
print('   ', sorted(forms))
isp = lambda r: any(re.sub(r'[\s.]', '', t) in pubt for t in r['dctype'].split(' | '))
P = [r for r in O if isp(r)]
out('국내 출판사 정보 관리 현황: 출판기관 전거', 38718, len(P))
out('국내 출판사 정보 관리 현황: 이전 단체가 기록된 것', 65, sum(int(r['n_prev'] or 0) > 0 for r in P))
pid, later, cur = {r['id'] for r in P}, set(), None
with zipfile.ZipFile(OZ) as z:
    for line in io.TextIOWrapper(z.open([n for n in z.namelist() if n.endswith('.ttl')][0]), encoding='utf-8'):
        if line.startswith('nlk:'):
            cur = line.split()[0]
        if 'nlon:laterCorporate' in line and cur in pid:
            later.add(cur)
out('국내 출판사 정보 관리 현황: 이후 단체가 기록된 것(원자료)', 97, len(later))
out('데이터 수집 및 정제: 전거 레코드', 156214, len({r['id'] for r in O}))
out('데이터 수집 및 정제: 출판사 인허가 레코드', 153274, len(G))
a, k = {r['id']: r for r in ALL}, {r['id'] for r in KR}
out('데이터 수집 및 정제: 한국문학(KDC 810) 도서', 333009, len(a))
out('데이터 수집 및 정제: 분석 대상', 329613, len(k))
gone = [r for i, r in a.items() if i not in k]
out('데이터 수집 및 정제: 제외', 3396, len(gone))


def valid(x):
    d = x.replace('-', '').upper()
    if len(d) == 13 and d.isdigit() and d[:3] in ('978', '979'):
        return sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d)) % 10 == 0
    if len(d) == 10 and d[:9].isdigit() and (d[9].isdigit() or d[9] == 'X'):
        return sum((10 - i) * (10 if c == 'X' else int(c)) for i, c in enumerate(d)) % 11 == 0
    return False


w = sum(any(valid(x) for x in re.findall('(?<![0-9Xx])[0-9Xx-]{10,17}(?![0-9Xx])', r['isbn'] or '')) for r in gone)
out('데이터 수집 및 정제: 국외 ISBN만 있어 제외', 1991, w)
out('데이터 수집 및 정제: ISBN이 없고 발행지가 외국', 1405, len(gone) - w)

E = {}
for r in F:
    if r['entity']:
        E.setdefault(r['entity'], r)
ent = {r['form']: r['entity'] for r in F}
val, bk = defaultdict(int), defaultdict(set)
for r in F:
    if r['entity']:
        val[r['entity']] += int(r['book_values'])
for r in B:
    if r['entity']:
        bk[r['entity']].add(r['book'])
e = ent.__getitem__
co = lambda x, y: len(bk[e(x)] & bk[e(y)])
out('출판사 개체화 결과: 다산책방 값', 235, val[e('다산책방')])
out('출판사 개체화 결과: 다산책방과 다산북스 함께 기재', 231, co('다산책방', '다산북스'))
out('출판사 개체화 결과: 한국문인협회 값', 118, val[e('한국문인협회')])
out('출판사 개체화 결과: 한국문인협회와 月刊文學 출판부 함께 기재', 112, co('한국문인협회', '月刊文學 출판부'))
out('출판사 개체화 결과: 대표 전거가 있는 발행처 개체', 10006, len({r['publisher'] for r in E.values() if r['publisher_auth']}))
cb = [x for x in E if E[x]['publisher'] == E[e('창비')]['publisher']]
out('출판사 개체화 결과: 창비로 병합된 후보', 4, len(cb))
out('출판사 개체화 결과: 병합 후 창비 값', 3117, sum(val[x] for x in cb))
out('<표 5> 창비 출판 그룹의 판정 근거: 창비와 창비교육 함께 기재', 88, co('창비', '창비교육'))
out('<표 5> 창비 출판 그룹의 판정 근거: 병기 창비(창비교육)', 1, len({r['book'] for r in B if r['publisher_value'] == '창비(창비교육)'}))
yr = lambda n: [r['LCPMT_YMD'][:4] for r in G if r['BPLC_NM'].strip() == n]
out('<표 5> 창비 출판 그룹의 판정 근거: 주식회사창비 인허가 연도', ['2003'], yr('주식회사창비'))
out('<표 5> 창비 출판 그룹의 판정 근거: 주식회사 창비교육 인허가 연도', ['2014'], yr('주식회사 창비교육'))
nt = lambda s: len({b for b, v in N.items() if b in k and any(s in re.sub(r'\s+', ' ', x) for x in v)})
out('<표 5> 창비 출판 그룹의 판정 근거: 토닥스토리 주기', 2, nt('토닥스토리는 창비 그룹의 브랜드임'))
out('<표 5> 창비 출판 그룹의 판정 근거: 책깃 주기', 2, nt('책깃은 창비교육의 브랜드임'))
main = '978-89-364'
sh = lambda n: sum(main in IS[b] for b in bk[e(n)])
out('<표 5> 창비 출판 그룹의 판정 근거: 토닥스토리의 창비 발행자번호 도서', 7, sh('토닥스토리'))
out('<표 5> 창비 출판 그룹의 판정 근거: 부산점자도서관의 창비 발행자번호 도서', 1, sh('부산점자도서관'))
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 동아 값', 939, val[e('동아')])
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 동아출판 값', 20, val[e('동아출판')])
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 발해 값', 320, val[e('발해')])
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 동아앤발해 값', 434, val[e('동아&발해')])
rg = lambda n: [r['LCPMT_YMD'] for r in G if r['BPLC_NM'].strip() == n]
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 등록 도서출판 동아(사업장명과 인허가일로 구분)', 3, len(set(rg('도서출판 동아'))))
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 등록 동아출판(주)(사업장명과 인허가일로 구분)', 1, len(set(rg('동아출판(주)'))))
print('    레코드마다 집계한 수', len(rg('도서출판 동아')), len(rg('동아출판(주)')))
n1 = {x for b in bk[e('동아')] for x in IS[b]}
n2 = {x for b in bk[e('동아출판')] for x in IS[b]}
out('<그림 5> 이름에 ‘동아’가 들어간 출판사의 판정 결과: 동아와 동아출판이 대상 도서에서 함께 사용한 발행자번호', 0, len(n1 & n2))
out('출판사 개체화 결과: 어린이 가문비 도서', 2, len(bk[e('어린이 가문비')]))
out('출판사 개체화 결과: 가문비어린이 도서', 269, len(bk[e('가문비어린이')]))
tri = {e(x) for x in ('황금가지', '민음인', '판미동')}
out('출판사 개체화 결과: 황금가지, 민음인, 판미동의 방향 미상 관계', 3, sum({r['subject'], r['object']} <= tri and r['relation'] == '방향을 결정하지 않은 관계' for r in R))
pub = lambda x: E[x]['publisher']
out('출판사 개체화 결과: 공백을 제거해 통합된 창작과비평사 후보', 1, len({e('창작과 비평사'), e('창작과비평사')}))
alt = [r for r in R if r['relation'] == '대등 표기 후보' and r['subject'] in cb and r['object'] in cb]
out('출판사 개체화 결과: 창작과비평사와 한자 독음이 대응한 후보', 2, len({x for r in alt for x in (r['subject'], r['object'])} - {e('창작과비평사'), e('창비')}))
out('출판사 개체화 결과: 네 후보가 병합된 발행처 개체', 1, len({pub(x) for x in (e('창비'), e('창작과비평사'), e('創作과 批評社'), e('創作과比評社'))}))
same = [r for r in R if r['relation'] in ('같은 개체 후보', '대등 표기 후보')]
out('출판사 개체화 결과: 이형 표기 쌍의 두 후보가 다른 발행처 개체인 쌍', 0, sum(pub(r['subject']) != pub(r['object']) for r in same))
hm = e('한국헤밍웨이')
ext = [r for r in R if r['relation'] == '그룹 외부 연결' and hm in (r['subject'], r['object'])]
out('출판사 개체화 결과: 한국헤밍웨이의 외부 협업 관계', 2, len(ext))
name = lambda x: E[x]['entity_name']
print('   ', sorted((name(r['subject']), name(r['object'])) for r in R if hm in (r['subject'], r['object']) and r['relation'] != '관계 판정 대상 밖'))
UP = ('브랜드 → 모출판사', '계열 → 모출판사', '계열(영업 중단) → 모출판사')
grp = {pub(e('창비'))}
while True:
    more = {r['subject'] for r in R if r['relation'] in UP and r['object'] in grp} - grp
    if not more:
        break
    grp |= more
print('    창비 출판 그룹', sorted(name(x) for x in grp))
out('출판사 개체화 결과: 창비 출판 그룹에서 출판 그룹 확정으로 정리한 관계', 0, sum(r['rule'] in ('R6.15', 'R6.16') and {r['subject'], r['object']} & grp != set() for r in R))
nb = [int(m.group(1)) for r in R for m in [re.search('주기가 있는 도서 수=([0-9]+)', r['detail'])] if m and r['relation'] in UP]
out('출판사 개체화: 주기를 근거로 사용한 쌍의 주기 도서 수 최솟값', 1, min(nb))
out('출판사 개체화: 전거가 1건이 아닌데 부여로 기재된 후보', 0, sum((r['identifier_status'] == '부여') != (len(r['identifier'].split()) == 1) for r in E.values()))
print('다른 항목', len(bad), bad)

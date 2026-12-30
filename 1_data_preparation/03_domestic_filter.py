# 국내에서 발행되지 않은 도서를 제외함
# 사용: python -I -B -X utf8 03_domestic_filter.py <books_selected.tsv> <출력 books.tsv> <출력 보고 md>
# 유효한 ISBN은 자릿수와 검사 숫자가 맞는 번호임
# 1 국내 ISBN(978-89, 979-11, 89)이 하나라도 있으면 남김
# 2 국내 ISBN이 없고 발행지가 외국 발행지 목록(FOREIGN_PLACES)에 있으면 제외함
# 3 국외 ISBN만 있으면 발행지가 국내 지명이 아닐 때 제외함
# 4 유효한 ISBN이 없으면 발행지가 모두 국외 지명일 때 제외함
# 국내 지명과 국외 지명은 국내 ISBN이 있는 도서와 국외 ISBN만 있는 도서의 발행지에서 얻음
import csv, re, sys
from collections import Counter
csv.field_size_limit(10 ** 9)
BP, OUTT, OUTM = sys.argv[1:4]
FOREIGN_PLACES = ['연변', '延边', '延邊', '연길', '延吉', '목단강', '牡丹江', '흑룡강', '뉴욕', 'new york', 'los angeles', 'singapore', '동경', '東京', '도쿄', '京都']
def valid(d):
    if len(d) == 13 and d.isdigit() and d.startswith(('978', '979')):
        return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(d)) % 10 == 0
    if len(d) == 10 and d[:9].isdigit() and (d[9].isdigit() or d[9] == 'X'):
        return sum((10 - i) * (10 if c == 'X' else int(c)) for i, c in enumerate(d)) % 11 == 0
    return False
def kind(isbn):
    ks = set()
    for x in re.findall(r'(?<![0-9Xx])[0-9Xx\-]{10,17}(?![0-9Xx])', isbn or ''):
        d = x.replace('-', '').upper()
        if not valid(d):
            continue
        if len(d) == 13:
            ks.add('kr' if d.startswith(('97889', '97911')) else 'other')
        else:
            ks.add('kr' if d.startswith('89') else 'other')
    return ks
def pl(s):
    out = []
    for x in (s or '').split(' | '):
        x = re.sub(r'[\[\]?？]', '', x)
        x = re.sub(r'\s+', '', x).strip(',:;. ').lower()
        if x:
            out.append(x)
    return out
FD = [pl(w)[0] for w in FOREIGN_PLACES]
def indict(x):
    return any(w in x for w in FD)
rows = list(csv.DictReader(open(BP, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
DOM, FOR = Counter(), Counter()
for r in rows:
    ks = kind(r['isbn'])
    for x in pl(r['publicationPlace']):
        if 'kr' in ks:
            DOM[x] += 1
        elif ks:
            FOR[x] += 1
res, why = [], Counter()
dict_books = []
for r in rows:
    ks = kind(r['isbn'])
    ps = pl(r['publicationPlace'])
    dom_pl = any(x in DOM for x in ps)
    if 'kr' in ks:
        w = ''
    elif any(indict(x) for x in ps):
        w = '외국 발행지 목록의 지명이 포함됨'
    elif ks and not dom_pl:
        w = '국외 ISBN만 있고 발행지가 국내 지명이 아님'
    elif ks:
        w = ''
        why['국외 ISBN만 있으나 발행지가 국내여서 남김'] += 1
    elif ps and all(x in FOR and x not in DOM for x in ps):
        w = '유효한 ISBN이 없고 발행지가 모두 국외 지명임'
    else:
        w = ''
    why[w or '남김'] += 1
    if w:
        if w == '외국 발행지 목록의 지명이 포함됨' and not ((ks and not dom_pl) or (not ks and ps and all(x in FOR and x not in DOM for x in ps))):
            dict_books.append(r)
    else:
        res.append(r)
with open(OUTT, 'w', encoding='utf-8', newline='\n') as f:
    fn = list(rows[0].keys())
    f.write('\t'.join(fn) + '\n')
    for r in res:
        f.write('\t'.join(r[k] or '' for k in fn) + '\n')
o = open(OUTM, 'w', encoding='utf-8', newline='\n')
o.write('# 국내 발행이 아닌 도서의 제외\n\n- 외국 발행지 목록: %s\n\n' % ', '.join(FOREIGN_PLACES))
for k, v in why.most_common():
    o.write('- %s: %d\n' % (k, v))
o.write('\n## 외국 발행지 목록으로만 제외된 도서 %d\n\n| 도서 | 발행처 | 발행지 | ISBN | 발행 연도 |\n|---|---|---|---|---|\n' % len(dict_books))
for r in sorted(dict_books, key=lambda r: r['id']):
    o.write('| %s | %s | %s | %s | %s |\n' % (r['id'], r['publisher'].replace('|', '/'), r['publicationPlace'].replace('|', '/'), 'ISBN 없음' if not kind(r['isbn']) else '국외 ISBN만 있음', r['issuedYear']))
o.close()
print(dict(why.most_common()), '외국 발행지 목록으로만 제외', len(dict_books))
if not any(r['publisher'] for r in res):
    raise SystemExit('국내 발행 도서 가운데 발행처 값이 있는 도서가 없음')

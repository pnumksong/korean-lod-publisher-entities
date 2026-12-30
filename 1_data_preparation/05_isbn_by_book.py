# 도서의 ISBN마다 13자리 번호와 발행자번호를 출력함
# 4_analysis_results와 paper의 집계에 사용함
# 사용: python -I -B -X utf8 05_isbn_by_book.py <books_selected.tsv> <RangeMessage.xml> <출력 isbn_by_book.tsv>
import sys, csv, re
import xml.etree.ElementTree as ET
csv.field_size_limit(10**9)
bp, rm, outp = sys.argv[1:4]
root = ET.parse(rm).getroot()
def _rules(el):
    return [(r.findtext('Range').split('-')[0], r.findtext('Range').split('-')[1], int(r.findtext('Length'))) for r in el.find('Rules').findall('Rule')]
EAN = {e.findtext('Prefix'): _rules(e) for e in root.find('EAN.UCCPrefixes').findall('EAN.UCC')}
GRP = {g.findtext('Prefix'): _rules(g) for g in root.find('RegistrationGroups').findall('Group')}
def to13(v):
    v = v.upper()
    m = re.match(r'(97[89]\d{10})', v)
    if m:
        return m.group(1), v[13:].strip()
    m = re.match(r'(\d{9}[\dX])', v)
    if not m:
        return None, v
    c = '978' + m.group(1)[:9]
    return c + str((10 - sum((1 if k % 2 == 0 else 3) * int(x) for k, x in enumerate(c)) % 10) % 10), v[10:].strip()
def registrant(i):
    p, rest = i[:3], i[3:12]
    if p not in EAN:
        return ''
    gl = next((L for lo, hi, L in EAN[p] if lo <= rest[:7].ljust(7, '0') <= hi), 0)
    gp = f'{p}-{rest[:gl]}'
    if not gl or gp not in GRP:
        return ''
    r2 = rest[gl:]
    rl = next((L for lo, hi, L in GRP[gp] if lo <= r2[:7].ljust(7, '0') <= hi), 0)
    return f'{gp}-{r2[:rl]}' if rl else ''
rows, no = [], 0
for b in csv.DictReader(open(bp, encoding='utf-8'), delimiter='\t'):
    vals = [x.strip() for x in b['isbn'].split(' | ') if x.strip()]
    if not vals:
        no += 1
    for x in vals:
        i, q = to13(x)
        if not i:
            continue
        rows.append([i, registrant(i), q, (b['issuedYear'] or '')[:4], b['publisher'], b['publicationPlace'], b['id'], b['label']])
rows.sort(key=lambda r: (r[0], r[6]))
with open(outp, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['isbn13', 'registrant', 'qualifier', 'year', 'publisher', 'place', 'book_id', 'label'])
    w.writerows(rows)
print(f'ISBN 줄 {len(rows):,}, 서로 다른 ISBN {len({r[0] for r in rows}):,}, 발행자번호 {len({r[1] for r in rows if r[1]}):,}, ISBN 없는 도서 {no:,}')

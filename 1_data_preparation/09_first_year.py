# 국가서지 LOD 도서 전체에서 발행처 문자열마다 첫 발행 연도와 도서 수를 집계함
# 대상 도서 조건을 적용하지 않음
# 사용: python -I -B -X utf8 09_first_year.py <도서 zip> <출력 publisher_first_year.tsv>
import re
import sys
import zipfile

zp, outp = sys.argv[1:3]
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
first, nb = {}, {}
books = 0
with zipfile.ZipFile(zp) as z:
    for name in sorted(n for n in z.namelist() if n.endswith('.ttl')):
        with z.open(name) as fh:
            pubs, yr, cur = [], 0, None
            for raw in fh:
                line = raw.decode('utf-8', 'replace')
                s = line.strip()
                if not s:
                    if pubs:
                        books += 1
                        for p in pubs:
                            nb[p] = nb.get(p, 0) + 1
                            if yr and (p not in first or yr < first[p]):
                                first[p] = yr
                    pubs, yr, cur = [], 0, None
                    continue
                if s.startswith('@prefix'):
                    continue
                m = re.match(r'^(?:\S+\s+)?(dc:publisher|nlon:issuedYear)\s+(.*)$', s) if ('dc:publisher' in s or 'nlon:issuedYear' in s) else None
                if m:
                    cur = m.group(1)
                    rest = m.group(2)
                elif cur and s.startswith('"'):
                    rest = s
                else:
                    cur = None
                    continue
                vals = LIT.findall(rest)
                if cur == 'dc:publisher':
                    pubs.extend(vals)
                elif cur == 'nlon:issuedYear':
                    for v in vals:
                        if v[:4].isdigit():
                            y = int(v[:4])
                            yr = y if not yr or y < yr else yr
                if s.endswith(';') or s.endswith('.'):
                    cur = None
            if pubs:
                books += 1
                for p in pubs:
                    nb[p] = nb.get(p, 0) + 1
                    if yr and (p not in first or yr < first[p]):
                        first[p] = yr
        print(name, books, flush=True)
with open(outp, 'w', encoding='utf-8', newline='\n') as f:
    f.write('publisher\tfirst_year\tbooks\n')
    for p in sorted(nb):
        f.write('%s\t%s\t%d\n' % (p.replace('\t', ' '), first.get(p, ''), nb[p]))
print('도서', books, '발행처 문자열', len(nb))

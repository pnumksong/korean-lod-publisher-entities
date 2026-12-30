# 오프라인 자료(nlon:OfflineMaterial)에서 속성마다 값이 있는 도서의 수를 집계함
# 선정 조건을 작성할 때 참고함
# 사용: python -I -B -X utf8 00_count_properties.py <도서 zip> <출력 tsv>
# 출력의 열
#   property: 속성
#   books: 값이 있는 도서의 수
#   share: 오프라인 자료 가운데 비율(%)
#   example: 값의 예
import io, re, sys, zipfile
from collections import Counter

zp, outp = sys.argv[1:3]
PRED = re.compile(r'[ \t]+([\w.-]+:[\w.-]+)(?:[ \t]+([^,;.\s].*))?$')
books, example, total = Counter(), {}, 0
z = zipfile.ZipFile(zp)
for name in sorted(n for n in z.namelist() if n.endswith('.ttl')):
    with z.open(name) as raw:
        on, seen, wait = False, set(), ''
        for line in io.TextIOWrapper(raw, encoding='utf-8'):
            if line.startswith('nlk:'):
                books.update(seen)
                on, seen, wait = 'nlon:OfflineMaterial' in line, set(), ''
                total += on
                continue
            if not on:
                continue
            s = line.rstrip()
            if wait:
                example.setdefault(wait, s.strip())
                wait = ''
                continue
            m = PRED.match(s)
            if m:
                seen.add(m.group(1))
                if m.group(2):
                    example.setdefault(m.group(1), m.group(2))
                else:
                    wait = m.group(1)
        books.update(seen)
    print(name, total, flush=True)
with open(outp, 'w', encoding='utf-8', newline='\n') as f:
    f.write('property\tbooks\tshare\texample\n')
    for p, n in sorted(books.items(), key=lambda x: (-x[1], x[0])):
        f.write('%s\t%d\t%.1f\t%s\n' % (p, n, 100 * n / total, re.sub(r'\s*[;.,]$', '', example.get(p, '')).replace('\t', ' ')[:120]))
print('오프라인 자료', total)

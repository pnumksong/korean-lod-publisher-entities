# 단체명 전거에서 이전 단체, 이후 단체, 관련 단체의 연결을 추출함
# 사용: python -I -B -X utf8 07_authority_links.py <단체명 전거 zip> <출력 authority_links.tsv>
import io
import re
import sys
import zipfile
from collections import Counter

TAB = chr(9)
zp, outp = sys.argv[1:3]


def refs(b, p):
    m = re.search(re.escape(p) + r'\s+((?:nlk:\S+?\s*,\s*)*nlk:\S+?)\s*[;.]\s*$', b, re.M)
    return re.findall(r'nlk:\w+', m.group(1)) if m else []


z = zipfile.ZipFile(zp)
name = [n for n in z.namelist() if n.endswith('.ttl')][0]
text = io.TextIOWrapper(z.open(name), encoding='utf-8').read()
rows = set()
for b in re.split(r'\n(?=nlk:\S+\s)', text):
    m = re.match(r'(nlk:\S+)\s+a\s', b)
    if not m:
        continue
    i = m.group(1)
    for p, lab in (('nlon:previousCorporate', '이전 단체'), ('nlon:laterCorportate', '이후 단체'), ('nlon:laterCorporate', '이후 단체'), ('nlon:relatedOrganization', '관련 단체')):
        for o in refs(b, p):
            rows.add((i, lab, o))
with open(outp, 'w', encoding='utf-8', newline='') as f:
    f.write(TAB.join(['subject', 'link', 'object']) + chr(10))
    for r in sorted(rows):
        f.write(TAB.join(r) + chr(10))
print('연결', len(rows), dict(Counter(r[1] for r in rows)))

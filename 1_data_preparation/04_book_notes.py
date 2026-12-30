# 선정한 도서에서 관계 낱말이 있는 주기(dcterms:description)를 추출함
# 관계 낱말: 임프린트, 브랜드, 계열사, 자회사, 계열 출판사
# 사용: python -I -B -X utf8 04_book_notes.py <01의 출력 폴더> <출력 book_notes.tsv>
import glob
import gzip
import os
import re
import sys

TAB = chr(9)
ext, outp = sys.argv[1:3]
KEY = re.compile('임프린트|브랜드|계열사|자회사|계열 출판사|계열출판사')
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
rows = []
books = 0
for p in sorted(glob.glob(os.path.join(ext, 'part_*.ttl.gz'))):
    cur = ''
    indesc = False
    with gzip.open(p, 'rt', encoding='utf-8') as f:
        for line in f:
            if line.startswith('nlk:'):
                cur = line.split()[0]
                books += 1
                indesc = False
                continue
            s = line.strip()
            if s.startswith('dcterms:description'):
                indesc = True
            elif indesc and not s.startswith('"'):
                indesc = False
            if indesc:
                for lit in LIT.findall(line):
                    if KEY.search(lit):
                        rows.append((cur, lit.replace(TAB, ' ').strip()))
                if s.endswith(';') or s.endswith('.'):
                    indesc = False
rows = sorted(set(rows))
with open(outp, 'w', encoding='utf-8', newline='') as out:
    out.write('book' + TAB + 'note' + chr(10))
    for b, n in rows:
        out.write(b + TAB + n + chr(10))
print('도서 레코드', books, '| 관계 낱말이 있는 주기', len(rows), '| 도서', len({b for b, n in rows}), '| 저장', outp)

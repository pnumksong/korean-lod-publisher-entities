# 오프라인 자료 전체에서 ISBN 발행자번호마다 기재된 발행처, 도서 수, 사용 기간을 집계함
# 대상 도서 조건을 적용하지 않음
# 사용: python -I -B -X utf8 08_registrant_publishers.py <도서 zip> <RangeMessage.xml> <출력 폴더>
# 출력
#   registrant_publishers_all.tsv: 알고리즘의 입력
#   book_notes_all.tsv: 관계 낱말이 있는 주기
#   scan_summary.txt: 집계한 수
import io
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from multiprocessing import Pool

TAB = chr(9)
BS = chr(92)
LIT = '"(?:[^"' + BS + BS + ']|' + BS + BS + '.)*"'
LEGALW = ['(주)', '㈜', '주식회사', '(유)', '유한회사', '(사)', '사단법인', '(재)', '재단법인', '(株)']
KEY = re.compile('임프린트|브랜드|계열사|자회사|계열 출판사|계열출판사')
VAL = re.compile('"((?:[^"' + BS + BS + ']|' + BS + BS + '.)*)"')
PUB = re.compile('dc:publisher' + BS + 's+((?:' + LIT + BS + 's*,' + BS + 's*)*' + LIT + ')')
ISBN = re.compile('bibo:isbn' + BS + 's+((?:' + LIT + BS + 's*,' + BS + 's*)*' + LIT + ')')
DESC = re.compile('dcterms:description' + BS + 's+((?:' + LIT + BS + 's*,' + BS + 's*)*' + LIT + ')')
YEAR = re.compile('nlon:issuedYear' + BS + 's+"([0-9]{4})')
EAN = {}
GRP = {}


def load_ranges(rm):
    root = ET.parse(rm).getroot()

    def rules(el):
        return [(r.findtext('Range').split('-')[0], r.findtext('Range').split('-')[1], int(r.findtext('Length'))) for r in el.find('Rules').findall('Rule')]
    for e in root.find('EAN.UCCPrefixes').findall('EAN.UCC'):
        EAN[e.findtext('Prefix')] = rules(e)
    for g in root.find('RegistrationGroups').findall('Group'):
        GRP[g.findtext('Prefix')] = rules(g)


def registrant(v):
    v = v.upper()
    m = re.match('(97[89][0-9]{10})', v)
    if m:
        i = m.group(1)
    else:
        m = re.match('([0-9]{9}[0-9X])', v)
        if not m:
            return None
        c = '978' + m.group(1)[:9]
        i = c + str((10 - sum((1 if k % 2 == 0 else 3) * int(x) for k, x in enumerate(c)) % 10) % 10)
    p, rest = i[:3], i[3:12]
    if p not in EAN:
        return None
    gl = next((L for lo, hi, L in EAN[p] if lo <= rest[:7].ljust(7, '0') <= hi), 0)
    gp = '%s-%s' % (p, rest[:gl])
    if not gl or gp not in GRP:
        return None
    r2 = rest[gl:]
    rl = next((L for lo, hi, L in GRP[gp] if lo <= r2[:7].ljust(7, '0') <= hi), 0)
    return '%s-%s' % (gp, r2[:rl]) if rl else None


def n1(s):
    s = re.sub(BS + 's+', '', s)
    if s.startswith('['):
        s = s[1:]
    if s.endswith(']'):
        s = s[:-1]
    for w in LEGALW:
        s = s.replace(w, '')
    if s.startswith('도서출판'):
        s = s[4:]
    return s.lower()


def work(args):
    zp, member, rm = args
    load_ranges(rm)
    acc = {}
    notes = []
    st = Counter()
    z = zipfile.ZipFile(zp)
    block = []

    def flush():
        if not block or not block[0].startswith('nlk:'):
            return
        b = ''.join(block)
        if 'nlon:OfflineMaterial' not in b.split(';', 1)[0]:
            return
        st['레코드'] += 1
        bid = block[0].split()[0]
        md = DESC.search(b)
        if md and KEY.search(md.group(1)):
            for lit in VAL.findall(md.group(1)):
                if KEY.search(lit):
                    notes.append((bid, lit.replace(TAB, ' ').strip()))
        mi = ISBN.search(b)
        if not mi:
            return
        regs = {g for g in (registrant(x.strip()) for x in VAL.findall(mi.group(1))) if g}
        if not regs:
            st['ISBN은 있으나 발행자번호를 확인하지 못함'] += 1
            return
        st['발행자번호를 확인한 도서'] += 1
        mp = PUB.search(b)
        pubs = [x.strip() for x in VAL.findall(mp.group(1)) if x.strip()] if mp else []
        if not pubs:
            st['발행처 값 없음'] += 1
            return
        my = YEAR.search(b)
        y = int(my.group(1)) if my else 0
        solo = len(pubs) == 1
        for g in regs:
            for p in pubs:
                k = (g, n1(p))
                a = acc.get(k)
                if a is None:
                    acc[k] = [1, 1 if solo else 0, p, y, y]
                else:
                    a[0] += 1
                    a[1] += 1 if solo else 0
                    if y and (not a[3] or y < a[3]):
                        a[3] = y
                    if y > a[4]:
                        a[4] = y

    with io.TextIOWrapper(z.open(member), encoding='utf-8') as f:
        for line in f:
            if line.startswith('nlk:'):
                flush()
                block = [line]
            elif block:
                block.append(line)
        flush()
    return member, acc, notes, st


if __name__ == '__main__':
    zp, rm, outdir = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    members = sorted(n for n in zipfile.ZipFile(zp).namelist() if n.endswith('.ttl'))
    total = {}
    notes_all = []
    st_all = Counter()
    with Pool(5) as pool:
        for member, acc, notes, st in pool.imap(work, [(zp, m, rm) for m in members]):
            for k, a in acc.items():
                t = total.get(k)
                if t is None:
                    total[k] = a
                else:
                    t[0] += a[0]
                    t[1] += a[1]
                    if a[3] and (not t[3] or a[3] < t[3]):
                        t[3] = a[3]
                    if a[4] > t[4]:
                        t[4] = a[4]
            notes_all += notes
            st_all.update(st)
            print(member, dict(st), flush=True)
    with open(os.path.join(outdir, 'registrant_publishers_all.tsv'), 'w', encoding='utf-8', newline='') as out:
        out.write(TAB.join(['registrant', 'normalized_name', 'books', 'solo_books', 'form_example', 'first_year', 'last_year']) + chr(10))
        for (g, k) in sorted(total):
            a = total[(g, k)]
            out.write(TAB.join([g, k, str(a[0]), str(a[1]), a[2].replace(TAB, ' '), str(a[3]), str(a[4])]) + chr(10))
    notes_all = sorted(set(notes_all))
    with open(os.path.join(outdir, 'book_notes_all.tsv'), 'w', encoding='utf-8', newline='') as out:
        out.write('book' + TAB + 'note' + chr(10))
        for b, n in notes_all:
            out.write(b + TAB + n + chr(10))
    regs = {g for g, k in total}
    with open(os.path.join(outdir, 'scan_summary.txt'), 'w', encoding='utf-8') as out:
        lines = ['파일 ' + str(len(members)), ' '.join('%s %d' % (k, v) for k, v in sorted(st_all.items())), '발행자번호 %d' % len(regs), '(발행자번호, 발행처 이름) 쌍 %d' % len(total),
                 '관계 낱말이 있는 주기 %d건, 도서 %d' % (len(notes_all), len({b for b, n in notes_all}))]
        out.write(chr(10).join(lines) + chr(10))
        print(chr(10).join(lines))

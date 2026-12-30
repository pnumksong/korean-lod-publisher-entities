# <표 6>(개체화 전과 후의 시맨틱 검색 결과)의 탐색(2단계)에서 저자와 출판사, 출판사와 주제의 고유 쌍을 집계함
# 선정한 도서의 트리플과 출판사 그래프를 사용함
# 사용: python -I -B -X utf8 search_pairs.py <01_select_books.py의 출력 폴더> <publisher_graph.ttl.gz>
import glob, gzip, re, sys
from collections import defaultdict

TOK = re.compile(r'"((?:[^"\\]|\\.)*)"(?:@[A-Za-z0-9-]+|\^\^\S+)?|<([^>]*)>|([A-Za-z][\w-]*:[^\s,;]*)')
PRED = re.compile(r'^\s+(dc:creator|nlon:kdc|dc:publisher)\s+(.*)$')
SUBJ = re.compile(r'^(\S+)\s')


def objects(rest, prefixes):
    out = []
    for m in TOK.finditer(rest):
        if m.group(1) is not None:
            out.append(m.group(1))
        elif m.group(2) is not None:
            out.append(m.group(2))
        else:
            pfx, _, loc = m.group(3).partition(':')
            out.append(prefixes.get(pfx, pfx + ':') + loc)
    return out


def read_base(folder):
    creators, kdcs, pubs = defaultdict(set), defaultdict(set), defaultdict(set)
    files = sorted(glob.glob(folder + '/part_*.ttl.gz'))
    multi = 0
    for f in files:
        prefixes, subj, open_pred = {}, None, None
        with gzip.open(f, 'rt', encoding='utf-8', newline='') as h:
            for line in h:
                line = line.rstrip('\r\n')
                if line.startswith('@prefix'):
                    m = re.match(r'@prefix\s+(\S*):\s+<([^>]*)>', line)
                    prefixes[m.group(1)] = m.group(2)
                    continue
                if not line.strip():
                    continue
                if not line[0].isspace():
                    m = SUBJ.match(line)
                    s = m.group(1)
                    pfx, _, loc = s.partition(':')
                    subj = prefixes.get(pfx, pfx + ':') + loc
                    open_pred = None
                    continue
                m = PRED.match(line)
                if m:
                    key, rest = m.group(1), m.group(2)
                    tgt = {'dc:creator': creators, 'nlon:kdc': kdcs, 'dc:publisher': pubs}[key]
                    tgt[subj].update(objects(rest, prefixes))
                    end = rest.rstrip()[-1:]
                    open_pred = tgt if end == ',' else None
                    if end == ',':
                        multi += 1
                elif open_pred is not None:
                    rest = line.strip()
                    open_pred[subj].update(objects(rest, prefixes))
                    if rest[-1:] != ',':
                        open_pred = None
                else:
                    open_pred = None
    return creators, kdcs, pubs, len(files), multi


def read_graph(path):
    stmt, cur = {}, None
    book_stmt = []
    NLK = 'http://lod.nl.go.kr/resource/'
    lit = re.compile(r'"((?:[^"\\]|\\.)*)"')
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as h:
        for line in h:
            line = line.rstrip('\r\n')
            if line.startswith('npub:stmt\\/'):
                cur = line.split(' ', 1)[0]
                stmt[cur] = {}
            elif line.startswith('    ') and cur is not None:
                t = line.strip()
                if t.startswith('npub:sourceLiteral '):
                    stmt[cur]['v'] = lit.search(t).group(1)
                elif t.startswith('npub:linkGrade '):
                    stmt[cur]['g'] = lit.search(t).group(1)
                elif t.startswith('npub:resolvedTo '):
                    stmt[cur].setdefault('p', set()).add(t.split()[1])
            else:
                if not line.startswith('    '):
                    cur = None if not line.startswith('npub:stmt\\/') else cur
                if line.startswith('nlk:') and ' npub:publisherStatement ' in line:
                    b, _, s = line.split(' ', 2)
                    book_stmt.append((NLK + b[4:], s.rstrip(' .')))
    return stmt, book_stmt


def main():
    base, graphs = sys.argv[1], sys.argv[2:]
    creators, kdcs, pubs, nfiles, multi = read_base(base)
    books = set(creators) | set(kdcs) | set(pubs)
    print('개체화 전 파일', nfiles, '| 주체', len(books), '| dc:creator 있는 주체', len(creators),
          '| nlon:kdc 있는 주체', len(kdcs), '| dc:publisher 있는 주체', len(pubs),
          '| dc:publisher 값', sum(len(v) for v in pubs.values()), '| 객체가 다음 줄로 이어진 줄', multi)
    ap = {(a, v) for b, vs in pubs.items() for v in vs for a in creators.get(b, ())}
    pk = {(v, k) for b, vs in pubs.items() for v in vs for k in kdcs.get(b, ())}
    print('D1 개체화 전 | 저자와 발행처 문자열의 고유 쌍', len(ap), '| 발행처 문자열과 주제의 고유 쌍', len(pk))
    for gp in graphs:
        stmt, book_stmt = read_graph(gp)
        d2a, d2k, d4a, d4k = set(), set(), set(), set()
        linked = 0
        for b, s in book_stmt:
            st = stmt[s]
            if st.get('g') != '연결' or not st.get('p'):
                continue
            linked += 1
            for p in st['p']:
                for a in creators.get(b, ()):
                    d2a.add((a, p))
                for k in kdcs.get(b, ()):
                    d2k.add((p, k))
            v = st['v']
            for a in creators.get(b, ()):
                d4a.add((a, v))
            for k in kdcs.get(b, ()):
                d4k.add((v, k))
        print(gp)
        print('  해석 노드', len(stmt), '| 도서와 해석 노드의 연결', len(book_stmt), '| 연결 등급이고 개체가 있는 연결', linked)
        print('  D2 개체화 후 | 저자와 출판사 개체의 고유 쌍', len(d2a), '| 출판사 개체와 주제의 고유 쌍', len(d2k))
        print('  D4 같은 범위의 문자열 | 저자와 발행처 문자열의 고유 쌍', len(d4a), '| 발행처 문자열과 주제의 고유 쌍', len(d4k))


main()

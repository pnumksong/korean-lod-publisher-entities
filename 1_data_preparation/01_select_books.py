# 도서 zip에서 조건에 맞는 오프라인 자료(nlon:OfflineMaterial)를 선정함
# 사용: python -I -B -X utf8 01_select_books.py <도서 zip> <조건 파일 json> <출력 폴더>
# 출력
#   part_<번호>.ttl.gz: 선정한 도서의 트리플
#   parts.tsv: 파일마다 전체, 오프라인 자료, 선정한 도서의 수
#   conditions.json: 사용한 조건
# 조건의 작성 방법은 1_data_preparation/README.md의 대상 도서 조건에 있음
# 조건이 {}이면 오프라인 자료 전체를 선정함
import sys, os, io, re, gzip, json, zipfile

NAMES = {'kdc': 'nlon:kdc', 'ddc': 'nlon:ddc', 'subject': 'dcterms:subject', 'keyword': 'nlon:keyword', 'year': 'nlon:issuedYear',
         'publisher': 'dc:publisher', 'author': 'dc:creator'}
TOKEN = r'(?:"(?:[^"\\]|\\.)*"(?:@[\w-]+|\^\^\S+)?|<[^>]*>|[\w.-]*:[^\s,;]+)'
TOKEN_RE = re.compile(TOKEN)
COMPARE = ('equals', 'prefix', 'contains', 'from', 'to', 'exists')


def stop(msg):
    raise SystemExit('조건 오류: ' + msg)


def clean(t):
    if t.startswith('"'):
        return re.sub(r'\\(.)', r'\1', t[1:t.rindex('"')])
    return t[1:-1] if t.startswith('<') else t


def number(v):
    try:
        return float(v)
    except ValueError:
        return None


def values_of(prop):
    rx = re.compile(r'\n[ \t]+' + re.escape(prop) + r'\s+(' + TOKEN + r'(?:\s*,\s*' + TOKEN + ')*)')
    return lambda b: [clean(t) for m in rx.finditer(b) for t in TOKEN_RE.findall(m.group(1))]


def texts(c, k):
    v = c[k] if isinstance(c[k], list) else [c[k]]
    if not v or any(isinstance(x, (dict, list, bool)) or x is None or x == '' for x in v):
        stop('%s의 값은 빈 값이 아닌 문자열이거나 문자열의 목록이어야 함: %s' % (k, c))
    return tuple(str(x) for x in v)


def build(c):
    if not isinstance(c, dict):
        stop('조건은 { }로 작성함: %s' % (c,))
    if not c:
        return lambda b: True
    for k, how in (('all', all), ('any', any)):
        if k in c:
            if len(c) != 1 or not isinstance(c[k], list) or not c[k]:
                stop('%s에는 조건의 목록만 작성함: %s' % (k, c))
            parts = [build(x) for x in c[k]]
            return lambda b: how(f(b) for f in parts)
    ops = [k for k in c if k != 'property']
    if 'property' not in c or not ops or any(k not in COMPARE for k in ops):
        stop('property와 비교 방법(%s)을 작성함: %s' % (', '.join(COMPARE), c))
    if len(ops) > 1 and not set(ops) <= {'from', 'to'}:
        stop('조건 1개에 비교 방법은 1개만 작성함(from과 to는 함께 작성할 수 있음): %s' % c)
    prop = NAMES.get(c['property'], c['property'])
    if not re.fullmatch(r'[\w.-]+:[\w.-]+', prop):
        stop('속성은 접두어가 있는 이름(예: nlon:kdc)이나 %s로 작성함: %s' % (', '.join(NAMES), c['property']))
    get = values_of(prop)
    if 'exists' in c:
        if not isinstance(c['exists'], bool):
            stop('exists의 값은 true나 false임: %s' % c)
        return lambda b: bool(get(b)) == c['exists']
    if 'from' in c or 'to' in c:
        lo, hi = (number(c[k]) if k in c else d for k, d in (('from', float('-inf')), ('to', float('inf'))))
        if lo is None or hi is None:
            stop('from과 to의 값은 숫자임: %s' % c)
        return lambda b: any(n is not None and lo <= n <= hi for n in map(number, get(b)))
    op, want = ops[0], texts(c, ops[0])
    if op == 'equals':
        return lambda b: any(v in want for v in get(b))
    if op == 'prefix':
        return lambda b: any(v.startswith(want) for v in get(b))
    return lambda b: any(w in v for v in get(b) for w in want)


def main():
    zp, condp, outdir = sys.argv[1:4]
    cond = json.load(open(condp, encoding='utf-8'))
    match = build(cond)
    os.makedirs(outdir, exist_ok=True)
    logp, usedp = os.path.join(outdir, 'parts.tsv'), os.path.join(outdir, 'conditions.json')
    done = set()
    if os.path.exists(logp):
        if not os.path.exists(usedp) or json.load(open(usedp, encoding='utf-8')) != cond:
            raise SystemExit('출력 폴더에 다른 조건으로 선정한 결과가 있음. 다른 출력 폴더를 지정함: ' + outdir)
        for line in open(logp, encoding='utf-8'):
            done.add(line.split('\t')[0])
    with open(usedp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(cond, f, ensure_ascii=False, indent=2)
    z = zipfile.ZipFile(zp)
    hits = 0
    for name in sorted((n for n in z.namelist() if n.endswith('.ttl')), key=lambda n: int(re.search(r'_(\d+)\.ttl$', n).group(1))):
        if name in done:
            continue
        part = re.search(r'_(\d+)\.ttl$', name).group(1)
        tmp = os.path.join(outdir, f'part_{part}.ttl.gz.tmp')
        cnt = {'total': 0, 'offline': 0, 'hit': 0}
        prefixes, block = [], []
        with z.open(name) as raw, gzip.open(tmp, 'wt', encoding='utf-8') as out:
            f = io.TextIOWrapper(raw, encoding='utf-8')

            def flush(block):
                if not block:
                    return
                b = ''.join(block)
                if not b.startswith('nlk:'):
                    return
                cnt['total'] += 1
                if 'nlon:OfflineMaterial' not in b.split(';', 1)[0]:
                    return
                cnt['offline'] += 1
                if match(b):
                    cnt['hit'] += 1
                    out.write(b + '\n')
            header_written = False
            for line in f:
                if line.startswith('@prefix'):
                    prefixes.append(line)
                    continue
                if not header_written and prefixes:
                    out.write(''.join(prefixes) + '\n')
                    header_written = True
                if line.strip() == '':
                    flush(block)
                    block = []
                else:
                    block.append(line)
            flush(block)
        os.replace(tmp, os.path.join(outdir, f'part_{part}.ttl.gz'))
        with open(logp, 'a', encoding='utf-8') as lg:
            lg.write(f"{name}\t{cnt['total']}\t{cnt['offline']}\t{cnt['hit']}\n")
        print(name, cnt['total'], cnt['offline'], cnt['hit'], flush=True)
    hits = sum(int(line.rstrip('\n').split('\t')[3]) for line in open(logp, encoding='utf-8'))
    print('선정한 도서', hits)
    if not hits:
        raise SystemExit('조건에 맞는 도서가 없음')


if __name__ == '__main__':
    main()

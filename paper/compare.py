# 집계 결과를 value_map.tsv에 기재된 논문의 값과 비교함
# 원자료나 대상 도서(KDC 810)가 논문과 다르면 집계한 값도 논문과 다를 수 있음
# 사용: python -I -B -X utf8 compare.py <리포지터리 폴더> <출력 compare.tsv>
# GraphDB의 질의 결과(output/query_results)가 없으면 Python으로 집계한 값만 비교함
import csv, json, os, re, sys
R, outp = sys.argv[1:3]
j = os.path.join
vm, pj, od, md = j(R, 'paper/value_map.tsv'), j(R, '2_entification/params.json'), j(R, 'output/analysis_results') + ';' + j(R, 'output/paper'), j(R, 'output/query_results')
st, sd = j(md, 'stage_queries.tsv'), j(R, '2_entification/steps')
CODE = '\n'.join(open(j(sd, f), encoding='utf-8').read() for f in sorted(os.listdir(sd)))


def find(dirs, f):
    h = [os.path.join(d, f) for d in dirs.split(';') if os.path.exists(os.path.join(d, f))]
    assert len(h) == 1, (f, h)
    return open(h[0], encoding='utf-8').read().split('\n')


Q = {r['번호']: r['질의 값'] for r in csv.DictReader(open(st, encoding='utf-8-sig'), delimiter='\t')} if os.path.exists(st) else {}
PR = json.load(open(pj, encoding='utf-8'))


def num(s):
    return int(re.sub(r'[^0-9]', '', s))


def py(t):
    f, *lab = t.split(' > ')
    if f == 'params.json':
        return PR[lab[0]]
    if f == '2_entification/steps':
        assert lab[0] in CODE, t
        return int(re.findall(r'\d+', lab[0])[-1])
    L = find(od, f)
    if len(lab) == 2:
        i = [k for k, x in enumerate(L) if x.startswith('## ' + lab[0])]
        assert len(i) == 1, (t, i)
        j = next((k for k in range(i[0] + 1, len(L)) if L[k].startswith('## ')), len(L))
        L = L[i[0]:j]
    want = lab[-1]
    li = [int(m.group(1)) for x in L if want in x for m in [re.match(r'\s+(\d+) \(', x)] if m]
    if li:
        return sum(li)
    for x in L:
        k = x.find(want)
        if k >= 0:
            m = re.match(r'[^0-9]*(\d+)', x[k + len(want):])
            if m:
                return int(m.group(1))
    raise ValueError(t)


def mdq(t):
    f, sec, col = t.split(' > ')
    L = find(md, f)
    i = [k for k, x in enumerate(L) if x.startswith('## ' + sec + ' |')]
    assert len(i) == 1, (t, i)
    T = []
    for x in L[i[0] + 1:]:
        if x.startswith('## '):
            break
        if x.startswith('|') and not x.startswith('|---'):
            T.append([y.strip() for y in x.strip().strip('|').split('|')])
    if col in T[0]:
        assert len(T) == 2, t
        return int(T[1][T[0].index(col)])
    r = [x for x in T[1:] if x[0] == col]
    assert r or len(T) == 1, t
    return int(r[0][1]) if r else 0


def sp(t):
    if '.md ' in t:
        return mdq(t)
    m = re.match(r'([TF][\w-]+)(?: > (.*))?$', t)
    v = Q[m.group(1)]
    return int(dict(x.rsplit('=', 1) for x in v.split(';'))[m.group(2)]) if m.group(2) else int(v)


def ev(s, f):
    p = re.split(r' ([+-]) (?=\w+\.txt |[TF]-?\d|\w+\.md )', s)
    v = f(p[0])
    for o, t in zip(p[1::2], p[2::2]):
        v += f(t) if o == '+' else -f(t)
    return v


def have(s):
    for t in re.split(r' [+-] (?=[TF]-?\d|\w+\.md )', s):
        if not (os.path.exists(os.path.join(md, t.split(' ')[0])) if '.md ' in t else Q):
            return False
    return True


out = open(outp, 'w', encoding='utf-8', newline='\n')
out.write('id\t논문의 값\tPython\tSPARQL\t결과\n')
c = {'같음': 0, '다름': 0, '비교 제외': 0}
skip = 0
for r in csv.DictReader(open(vm, encoding='utf-8'), delimiter='\t'):
    if r['kind'] == '비교 제외':
        res, a, b = '비교 제외', '', ''
    else:
        w = num(r['value']) if r['kind'] == '값' else 0
        a = ev(r['python'], py) if r['python'] else ''
        b = ev(r['sparql'], sp) if r['sparql'] and have(r['sparql']) else ''
        if r['sparql'] and b == '':
            skip += 1
            b = '결과 없음'
        v = [x for x in (a, b) if isinstance(x, int)]
        res = '결과 없음' if not v else '같음' if all(x == w for x in v) else '다름'
    c[res] = c.get(res, 0) + 1
    out.write('%s\t%s\t%s\t%s\t%s\n' % (r['id'], r['value'], a, b, res))
out.close()
print(c, '| SPARQL 결과가 없어 Python 값만 비교한 줄', skip)

# N-Quads 파일(.nq, .nq.gz)을 GraphDB 저장소에 나누어 적재함
# 사용: python -I -B -X utf8 load_nquads.py <GraphDB 주소> <저장소> <기록 tsv> <한 번에 보낼 줄 수> <파일>
import gzip
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

base, repo, logp, N, fp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
base = base.rstrip('/')
name = os.path.basename(fp)
done = set()
if os.path.exists(logp):
    for line in open(logp, encoding='utf-8'):
        c = line.rstrip('\n').split('\t')
        if len(c) >= 4 and c[3] == '204':
            done.add((c[0], c[1]))


def post(data):
    req = urllib.request.Request(base + '/repositories/' + repo + '/statements', data=data, method='POST',
                                 headers={'Content-Type': 'application/n-quads; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=7200) as r:
            return r.status, ''
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:300]


def ask(q):
    req = urllib.request.Request(base + '/repositories/' + repo, data=urllib.parse.urlencode({'query': q}).encode(), method='POST',
                                 headers={'Accept': 'text/csv', 'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=7200) as r:
        return r.read().decode('utf-8').splitlines()[1:]


op = gzip.open if fp.endswith('.gz') else open
fail = 0
log = open(logp, 'a', encoding='utf-8')
buf, k = [], 0


def flush():
    global buf, k, fail
    if not buf:
        return
    key = (name, str(k))
    if key not in done:
        t = time.time()
        st, msg = post(''.join(buf).encode('utf-8'))
        log.write('%s\t%d\t%d\t%s\t%.0f\t%s\n' % (name, k, len(buf), st, time.time() - t, msg.replace('\t', ' ').replace('\n', ' ')))
        log.flush()
        if st != 204:
            fail += 1
    buf, k = [], k + 1


with op(fp, 'rt', encoding='utf-8') as f:
    for line in f:
        if line.strip():
            buf.append(line)
        if len(buf) >= N:
            flush()
flush()
print('%s 끝 %s 묶음 %d' % (name, time.strftime('%H:%M:%S'), k), flush=True)
print('실패 묶음', fail)
for r in ask('SELECT ?g (COUNT(*) AS ?n) WHERE { GRAPH ?g { ?s ?p ?o } } GROUP BY ?g ORDER BY ?g'):
    print('그래프', r)
print('명시 트리플', ask('SELECT (COUNT(*) AS ?n) FROM <http://www.ontotext.com/explicit> WHERE { ?s ?p ?o }')[0])
print('전체 트리플(추론 포함)', ask('SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }')[0])

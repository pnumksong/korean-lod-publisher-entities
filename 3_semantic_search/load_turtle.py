# Turtle 파일(.ttl, .ttl.gz)을 GraphDB 저장소의 기본 그래프에 나누어 적재함
# 사용: python -I -B -X utf8 load_turtle.py <GraphDB 주소> <저장소> <기록 tsv> <한 번에 보낼 블록 수> <파일> [<파일> ...]
import gzip
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

base, repo, logp, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
files = sys.argv[5:]
base = base.rstrip('/')
done = set()
if os.path.exists(logp):
    for line in open(logp, encoding='utf-8'):
        c = line.rstrip('\n').split('\t')
        if len(c) >= 4 and c[3] == '204':
            done.add((c[0], c[1]))


def post(data):
    req = urllib.request.Request(base + '/repositories/' + repo + '/statements', data=data, method='POST',
                                 headers={'Content-Type': 'text/turtle; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=7200) as r:
            return r.status, ''
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:300]


def count(q):
    req = urllib.request.Request(base + '/repositories/' + repo, data=urllib.parse.urlencode({'query': q}).encode(), method='POST',
                                 headers={'Accept': 'text/csv', 'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=7200) as r:
        return r.read().decode('utf-8').splitlines()[1]


fail = 0
log = open(logp, 'a', encoding='utf-8')
for fp in files:
    name = os.path.basename(fp)
    op = gzip.open if fp.endswith('.gz') else open
    with op(fp, 'rt', encoding='utf-8') as f:
        text = f.read()
    blocks = [b for b in text.split('\n\n') if b.strip()]
    head = '\n'.join(l for l in blocks[0].split('\n') if l.startswith('@prefix')) if blocks and blocks[0].lstrip().startswith('@prefix') else ''
    body = [b for b in blocks if not b.lstrip().startswith('@prefix')] if head else blocks
    if head and blocks[0].lstrip().startswith('@prefix'):
        rest = '\n'.join(l for l in blocks[0].split('\n') if not l.startswith('@prefix')).strip()
        if rest:
            body = [rest] + body
    for k in range(0, len(body), N):
        key = (name, str(k // N))
        if key in done:
            continue
        t = time.time()
        st, msg = post((head + '\n\n' + '\n\n'.join(body[k:k + N]) + '\n').encode('utf-8'))
        sec = time.time() - t
        log.write('%s\t%s\t%d\t%s\t%.0f\t%s\n' % (name, k // N, len(body[k:k + N]), st, sec, msg.replace('\t', ' ').replace('\n', ' ')))
        log.flush()
        if st != 204:
            fail += 1
    print('%s 끝 %s 블록 %d' % (name, time.strftime('%H:%M:%S'), len(body)), flush=True)
print('실패 묶음', fail)
print('명시 트리플', count('SELECT (COUNT(*) AS ?n) FROM <http://www.ontotext.com/explicit> WHERE { ?s ?p ?o }'))
print('전체 트리플(추론 포함)', count('SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }'))

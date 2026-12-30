# 단계 그래프의 질의를 순서대로 실행하고 값을 출력함
# 0이어야 하는 질의에서는 0인지도 확인함
# 사용: python -I -B -X utf8 run_stage_queries.py <GraphDB 주소> <저장소> <stage_queries.rq> <출력 stage_queries.tsv>
# 결과가 여러 줄인 질의에서는 이름=수를 ;로 연결하여 출력함
import csv
import io
import re
import sys
import time
import urllib.parse
import urllib.request

base, repo, rq, outp = sys.argv[1:5]
base = base.rstrip('/')
text = open(rq, encoding='utf-8').read()
pre = text.split('#@PREFIX', 1)[1].split('#@ ', 1)[0]
out = open(outp, 'w', encoding='utf-8', newline='\n')
out.write('번호\t집계 대상\t질의 값\t확인\t초\n')
for b in text.split('#@ ')[1:]:
    head, body = b.split('\n', 1)
    if not re.match(r'[TF]-?\d', head):
        continue
    qid, place, want = [x.strip() for x in head.split('|')]
    t = time.time()
    try:
        req = urllib.request.Request(base + '/repositories/' + repo, data=urllib.parse.urlencode({'query': pre + body}).encode(), method='POST',
                                     headers={'Accept': 'text/csv', 'Content-Type': 'application/x-www-form-urlencoded'})
        with urllib.request.urlopen(req, timeout=3600) as r:
            rows = list(csv.reader(io.StringIO(r.read().decode('utf-8'))))[1:]
        got = rows[0][0] if len(rows) == 1 and len(rows[0]) == 1 else ';'.join(sorted('%s=%s' % (r[0], r[1]) for r in rows))
        ok = '' if not want else ('같음' if got == want else '다름')
    except Exception as ex:
        got, ok = str(ex)[:200].replace('\t', ' ').replace('\n', ' '), '오류'
    line = '%s\t%s\t%s\t%s\t%.1f' % (qid, place, got, ok, time.time() - t)
    out.write(line + '\n')
    out.flush()
    print(line, flush=True)

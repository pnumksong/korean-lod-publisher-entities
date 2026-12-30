# 질의 파일의 질의(### 번호 | 제목)를 순서대로 실행하고 결과를 표로 출력함
# 사용: python -I -B -X utf8 run_queries.py <GraphDB 주소> <저장소> <질의 파일 rq> <출력 md>
import csv
import io
import re
import sys
import urllib.parse
import urllib.request

base, repo, qp, outp = sys.argv[1:5]
txt = open(qp, encoding='utf-8').read()
parts = re.split(r'(?m)^### ', txt)[1:]
L = ['# %s 실행 결과(저장소 %s)\n' % (qp.replace('\\', '/').split('/')[-1], repo)]
for p in parts:
    head, q = p.split('\n', 1)
    data = urllib.parse.urlencode({'query': q}).encode()
    req = urllib.request.Request('%s/repositories/%s' % (base, repo), data=data, headers={'Accept': 'text/csv'})
    rows = list(csv.reader(io.StringIO(urllib.request.urlopen(req, timeout=1200).read().decode('utf-8'))))
    L += ['## ' + head, '', '| ' + ' | '.join(rows[0]) + ' |', '|' + '---|' * len(rows[0])]
    L += ['| ' + ' | '.join(c.replace('https://pnumksong.github.io/korean-lod-publisher-entities/ns#', 'npub:') for c in r) + ' |' for r in rows[1:]]
    L.append('')
open(outp, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('\n'.join(L))

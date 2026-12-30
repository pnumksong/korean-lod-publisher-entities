# 단체명 전거에서 단체마다 유형, 대표 이름, 별칭과 이전 단체, 이후 단체, 관련 단체의 수를 추출함
# 사용: python -I -B -X utf8 06_org_table.py <단체명 전거 zip> <books_selected.tsv> <출력 폴더>
# 출력
#   org_table.tsv: 알고리즘의 입력
#   org_summary.txt, pub_match.tsv: 표기와 전거의 대조 현황
# n_later 열은 사용하지 않는 열이며 값이 모두 0임
# 이후 단체의 연결은 07_authority_links.py의 결과에 있음
import sys, re, io, zipfile, csv, collections, os

zp, booktsv, outdir = sys.argv[1:4]
os.makedirs(outdir, exist_ok=True)
lit = r'"(?:[^"\\]|\\.)*"'
def vals(b, p):
    m = re.search(re.escape(p) + r'\s+((?:' + lit + r'\s*,\s*)*' + lit + ')', b)
    return re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)) if m else []
def refs(b, p):
    m = re.search(re.escape(p) + r'\s+((?:nlk:\S+?\s*,\s*)*nlk:\S+?)\s*[;.]\s*$', b, re.M)
    return re.findall(r'nlk:\w+', m.group(1)) if m else []

z = zipfile.ZipFile(zp)
name = [n for n in z.namelist() if n.endswith('.ttl')][0]
text = io.TextIOWrapper(z.open(name), encoding='utf-8').read()
orgs = []
for b in re.split(r'\n(?=nlk:\S+\s)', text):
    m = re.match(r'(nlk:\S+)\s+a\s+([^;]+);', b)
    if not m:
        continue
    orgs.append(dict(id=m.group(1), rdftype=' '.join(m.group(2).split()), dctype=' | '.join(vals(b, 'dc:type')),
                     pref=vals(b, 'skos:prefLabel'), alt=vals(b, 'skos:altLabel'), name=vals(b, 'foaf:name'), label=vals(b, 'rdfs:label'),
                     prev=len(refs(b, 'nlon:previousCorporate')), later=len(refs(b, 'nlon:laterCorportate')),
                     rel=len(refs(b, 'nlon:relatedOrganization')), loc=' | '.join(vals(b, 'schema:location'))))
with open(os.path.join(outdir, 'org_table.tsv'), 'w', encoding='utf-8') as f:
    f.write('id\trdftype\tdctype\tprefLabel\taltLabel\tfoaf_name\trdfs_label\tn_prev\tn_later\tn_related\tlocation\n')
    for o in orgs:
        f.write('\t'.join([o['id'], o['rdftype'], o['dctype'], ' | '.join(o['pref']), ' | '.join(o['alt']), ' | '.join(o['name']),
                           ' | '.join(o['label']), str(o['prev']), str(o['later']), str(o['rel']), o['loc']]).replace('\n', ' ') + '\n')

def norm(s):
    s = re.sub(r'\s+', '', s)
    s = re.sub(r'^\[|\]$', '', s)
    s = re.sub(r'\(주\)|㈜|주식회사|\(株\)', '', s)
    s = re.sub(r'(출판사|출판|도서출판)$', '', s)
    s = re.sub(r'^도서출판', '', s)
    return s.lower()

raw_idx, norm_idx = collections.defaultdict(set), collections.defaultdict(set)
for o in orgs:
    for s in o['pref'] + o['alt'] + o['name'] + o['label']:
        raw_idx[s].add(o['id'])
        if norm(s):
            norm_idx[norm(s)].add(o['id'])
bytype = {o['id']: o['dctype'] for o in orgs}

books = list(csv.DictReader(open(booktsv, encoding='utf-8'), delimiter='\t'))
pubcnt = collections.Counter(v for x in books for v in x['publisher'].split(' | ') if v)
rows, s_raw, s_norm, b_raw, b_norm = [], 0, 0, 0, 0
for p, n in pubcnt.most_common():
    r_ids = sorted(raw_idx.get(p, ()))
    n_ids = sorted(norm_idx.get(norm(p), ())) if norm(p) else []
    if r_ids:
        s_raw += 1; b_raw += n
    if n_ids:
        s_norm += 1; b_norm += n
    rows.append((p, n, ' '.join(r_ids), ' '.join(n_ids), ' | '.join(sorted({bytype[i] for i in n_ids}))))
with open(os.path.join(outdir, 'pub_match.tsv'), 'w', encoding='utf-8') as f:
    f.write('publisher\tn_values\traw_match_ids\tnorm_match_ids\tmatched_dctype\n')
    for r in rows:
        f.write('\t'.join(map(str, r)) + '\n')

S = []
S.append(f'Organization 전거 파일 {name}, 단체 블록 {len(orgs)}')
S.append('rdf 유형 분포: ' + str(collections.Counter(o['rdftype'] for o in orgs).most_common(8)))
dt = collections.Counter(t for o in orgs for t in (o['dctype'].split(' | ') if o['dctype'] else ['(없음)']))
S.append(f'dc:type 값 종류 {len(dt)}')
for t, n in dt.most_common(60):
    S.append(f'  {n}\t{t}')
S.append(f'이전 단체 있는 단체 {sum(1 for o in orgs if o["prev"])}, 이후 단체 {sum(1 for o in orgs if o["later"])}, 관련 단체 {sum(1 for o in orgs if o["rel"])}')
tot_s, tot_b = len(pubcnt), sum(pubcnt.values())
S.append(f'발행처 표기 {tot_s}종, 값 {tot_b}')
S.append(f'원형 일치: 표기 {s_raw}종({s_raw/tot_s:.1%}), 값 {b_raw}({b_raw/tot_b:.1%})')
S.append(f'정규화 일치: 표기 {s_norm}종({s_norm/tot_s:.1%}), 값 {b_norm}({b_norm/tot_b:.1%})')
mt = collections.Counter()
for p, n, r_ids, n_ids, t in rows:
    if n_ids:
        mt[t] += n
S.append('정규화 일치 표기의 단체 유형(값 기준): ' + str(mt.most_common(15)))
S.append('상위 30 표기의 일치 여부(표기, 값, 원형 ID, 정규화 ID, 유형):')
for r in rows[:30]:
    S.append('  ' + '\t'.join(map(str, r)))
open(os.path.join(outdir, 'org_summary.txt'), 'w', encoding='utf-8').write('\n'.join(S))
print('done', len(orgs))

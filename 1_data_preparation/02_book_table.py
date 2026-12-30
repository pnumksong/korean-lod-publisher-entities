# 선정한 도서의 발행처, 발행지, ISBN, 총서명, 발행 연도, 서명을 도서마다 1줄로 출력함
# 사용: python -I -B -X utf8 02_book_table.py <출력 books_selected.tsv> <part_0.ttl.gz> [<part_1.ttl.gz> ...]
import sys, re, gzip

PROPS = ['dc:publisher', 'nlon:publicationPlace', 'bibo:isbn', 'nlon:titleOfSeries', 'nlon:issuedYear', 'rdfs:label']
lit = r'"(?:[^"\\]|\\.)*"'
prop_re = {p: re.compile(re.escape(p) + r'\s+((?:' + lit + r'\s*,\s*)*' + lit + ')') for p in PROPS}
rows = 0
with open(sys.argv[1], 'w', encoding='utf-8') as out:
    out.write('id\tn_publisher\tpublisher\tpublicationPlace\tisbn\ttitleOfSeries\tissuedYear\tlabel\n')
    for fn in sys.argv[2:]:
        text = gzip.open(fn, 'rt', encoding='utf-8').read()
        for b in re.split(r'\n(?=nlk:\S+\s)', text):
            m = re.match(r'(nlk:\S+)\s', b)
            if not m:
                continue
            vals = {}
            for p, rx in prop_re.items():
                mm = rx.search(b)
                vs = re.findall(r'"((?:[^"\\]|\\.)*)"', mm.group(1)) if mm else []
                vals[p] = [v.replace('\t', ' ') for v in vs]
            out.write('\t'.join([m.group(1), str(len(vals['dc:publisher']))] + [' | '.join(vals[p]) for p in PROPS]) + '\n')
            rows += 1
print('rows', rows)

# 출판사 등록정보 전국 파일(csv, cp949)을 알고리즘의 입력 표로 변환함
# 전화번호와 상세 주소를 제외함
# 사용: python -I -B -X utf8 10_registry_table.py <전국 파일 csv 또는 csv.gz> <출력 registry.tsv.gz>
import csv, gzip, io, sys

src, out = sys.argv[1], sys.argv[2]
MAP = [('MNG_NO', '관리번호'), ('OPN_ATMY_GRP_CD', '개방자치단체코드'), ('BPLC_NM', '사업장명'),
       ('CULTR_SPTS_TPBIZ_NM', '문화체육업종명'), ('CULTR_BZMN_SE_NM', '문화사업자구분명'), ('SALS_STTS_CD', '영업상태코드'),
       ('SALS_STTS_NM', '영업상태명'), ('DTL_SALS_STTS_NM', '상세영업상태명'), ('LCPMT_YMD', '인허가일자'),
       ('LCPMT_RTRCN_YMD', '인허가취소일자'), ('CLSBIZ_YMD', '폐업일자'), ('TCBIZ_BGNG_YMD', '휴업시작일자'),
       ('TCBIZ_END_YMD', '휴업종료일자'), ('ROAD_NM_ZIP', '도로명우편번호'), ('DAT_UPDT_PNT', '데이터갱신시점'),
       ('DAT_UPDT_SE', '데이터갱신구분'), ('LAST_MDFCN_PNT', '최종수정시점')]
raw = gzip.open(src, 'rb').read() if src.endswith('.gz') else open(src, 'rb').read()
rows = list(csv.reader(io.StringIO(raw.decode('cp949'))))
h, body = rows[0], rows[1:]
I = {k: i for i, k in enumerate(h)}
missing = [k for _, k in MAP if k not in I]
if missing:
    sys.exit('열 없음: ' + ', '.join(missing))


def region(r):
    for k in ('도로명주소', '지번주소'):
        parts = (r[I[k]] or '').split()
        if len(parts) >= 2:
            return parts[0], parts[1]
    return '', ''


def clean(v):
    return v.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')


recs = {}
for r in body:
    sido, sgg = region(r)
    c = [clean(r[I[k]]) for _, k in MAP] + [sido, sgg]
    recs[(c[1], c[0])] = c
with gzip.open(out, 'wt', encoding='utf-8') as f:
    f.write('\t'.join([a for a, _ in MAP] + ['SIDO', 'SGG']) + '\n')
    for c in recs.values():
        f.write('\t'.join(c) + '\n')
print('원본 데이터 행', len(body), '| 출력 행(자치단체코드, 관리번호 고유)', len(recs))

# 출판사 개체화: steps 폴더의 파일을 번호 순서로 실행함
# 각 파일은 앞 파일의 변수를 사용하므로 개별로 실행할 수 없음
# 사용: python -I -B -X utf8 run.py <books.tsv> <org_table.tsv> <registry.tsv.gz> <RangeMessage.xml>
#     <2_entification 폴더> <출력 폴더> <등록정보 원본 csv.gz> <book_notes.tsv>
#     <registrant_publishers_all.tsv> <authority_links.tsv> <publisher_first_year.tsv>
# 출력: forms.tsv, relations.tsv, book_links.tsv, pair_trace.tsv, split_check.tsv, unsplit_generic.tsv, run_record.json
# 코드를 2번 실행함
# 1차 실행의 결과를 출력 폴더의 first_pass에 저장하고 2차 실행에서 사용함
import hashlib, os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'steps')
FILES = ['0_setup.py', '1_inputs.py', '2_normalization.py', '3_authority_registry.py', '4_pair_judgement.py', '5_entity_merge.py', '6_publishing_groups.py', '7_authority_data.py', '8_outputs.py']
SRC = [open(os.path.join(HERE, f), encoding='utf-8').read() for f in FILES]
ENV = {'__name__': '__main__', '__file__': os.path.abspath(__file__), 'CODE_SHA': hashlib.sha256(''.join(SRC).encode('utf-8')).hexdigest()}
for f, s in zip(FILES, SRC):
    exec(compile(s, os.path.join(HERE, f), 'exec'), ENV)

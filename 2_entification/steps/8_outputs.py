# 출력
def w(path, header, rows):
    with open(os.path.join(OUT, path), 'w', encoding='utf-8', newline='') as f:
        wr = csv.writer(f, delimiter='\t', lineterminator='\n')
        wr.writerow(header)
        wr.writerows(rows)
rows = []
for l in FORMS:
    kind, ps = s1[l]
    e = ENT_OF.get(l, '')
    nm, nrule = name_of.get(e, ('', '')) if e else ('', '')
    rows.append([l, VALUE_COUNT.get(l, 0), n1(l), '|'.join(sorted(LAD[l]['N4']))[:200], kind, '|'.join(ps) if ps else '', e, nm, nrule,
                 ' ; '.join(official(e)) if e else '', s4.get(e, ''), ' '.join(s5[e]['ids']) if e else '', s5[e]['status'] if e else '',
                 grade[l], ' ; '.join(codes[l]), ' '.join(rules_hit[l]), ' ; '.join(name_regs(e)) if e else '', PUBLISHER_OF.get(e, '') if e else '', PUB_AUTH_REP.get(e, '') if e else '', ' '.join(PUB_AUTH_OTHER.get(e, [])) if e else ''])
w('forms.tsv', ['form', 'book_values', 'normalized_name', 'normalized_names_final', 'value_kind', 'value_parts', 'entity', 'entity_name', 'name_rule', 'official_reg_names', 'publisher_type', 'identifier', 'identifier_status', 'grade', 'reasons', 'rules', 'name_reg_names', 'publisher', 'publisher_auth', 'publisher_auth_other'], rows)
bl = []
for bid in sorted(VALUE_PUBS):
    for i, v in enumerate(VALUE_PUBS[bid], 1):
        kind, ps = s1[v]
        if kind in ('여러 발행처를 나열한 값', '띄어쓰기로 구분한 값'):
            for j, p in enumerate(ps):
                e = ENT_OF.get(p.strip()) or ent_by_key(n1(p)) or ''
                role = '발행 주체'
                bl.append([bid, v, i, p, e, role, grade[v], ' ; '.join(codes[v])])
        else:
            e = ENT_OF.get(v, '')
            role = '발행 주체' if e else ''
            bl.append([bid, v, i, v, e, role, grade[v], ' ; '.join(codes[v])])
w('book_links.tsv', ['book', 'publisher_value', 'value_no', 'part', 'entity', 'role', 'grade', 'reasons'], bl)
TR_ROWS = []
_REL_OF = {tuple(sorted((x[0], x[2]))): x for x in rels}
_HD = {tuple(sorted(x)) for x in HANJA_DIFF}
for k_ in sorted(set(pairs) | _HD):
    x = _REL_OF.get(k_)
    TR_ROWS.append([k_[0], k_[1], ','.join(sorted(pairs.get(k_, ()))), TRACE.get(k_, '판정 있음' if x else ('검토 대상이 아님' if k_ not in pairs else '판정 없음')),
                    x[5] if x else '', x[1] if x else '', '한자 독음이 다름' if k_ in _HD else ''])
w('pair_trace.tsv', ['side_a', 'side_b', 'pair_basis', 'exit', 'rule', 'relation', 'hanja'], TR_ROWS)
w('relations.tsv', ['subject', 'relation', 'object', 'grade', 'reason', 'rule', 'pair_basis', 'signals', 'cooccur_books', 'detail'], [list(x) for x in rels])
code_cnt = Counter(c for l in FORMS for c in codes[l])
grade_cnt = Counter(grade[l] for l in FORMS)
grade_val = Counter()
for l in FORMS:
    grade_val[grade[l]] += VALUE_COUNT.get(l, 0)
rec = dict(
    version=VERSION, merge_stat=MERGE_STAT, phone_records_used=TEL_ROWS, note_stat=NOTE_STAT, all_books_number_pairs_added=NUMALL_PAIRS, authority_succession_pairs=len(SUCC),
    inputs={os.path.basename(p): sha(p) for p in (booktsv, orgtsv, snap, rm) + ((tel_p,) if tel_p else ()) + ((note_p,) if note_p else ()) + ((allnum_p,) if allnum_p else ()) + ((authlink_p,) if authlink_p else ()) + ((allbk_p,) if allbk_p else ())},
    dictionaries={n: sha(os.path.join(ALG, 'dictionaries', n + '.tsv')) for n in sorted(LOADED)},
    dictionaries_not_loaded=sorted(set(f[:-4] for f in os.listdir(os.path.join(ALG, 'dictionaries')) if f.endswith('.tsv')) - LOADED),
    params=P, params_sha=sha(os.path.join(ALG, 'params.json')),
    code_sha=CODE_SHA,
    forms=len(FORMS), book_values=sum(VALUE_COUNT.values()), bracket_assign=dict(Counter(v[0] for v in BR_ASSIGN.values())), bracket_pairs=BR_PAIRS, address_records=len(REC_ADDR), address_pairs_added=ADDR_PAIRS, series=dict(sorted(SERIES_STAT.items())), same_name_merges_kept_apart=DIFF_KEPT, split_part_forms_added=len(SPLIT_NEW), split_values=len(SPLIT_OF), entities=len(ENT), relations=len(rels), same_name_keys_skipped=SKIP_BIG,
    grade_forms=dict(sorted(grade_cnt.items())), grade_values=dict(sorted(grade_val.items())), identifier_status=dict(sorted(Counter(v['status'] for v in s5.values()).items())), identifier_none_reason=dict(sorted(Counter(v['reason'] for v in s5.values() if v['status'] == '없음').items())),
    publisher_type_entities=dict(sorted(Counter(s4.values()).items())), reasons=dict(sorted(code_cnt.items())),
    relations_by_kind=dict(sorted(Counter(x[1] for x in rels).items())), one_per_pair_dropped=dict(sorted(ONE_DROPPED.items())))
with open(os.path.join(OUT, 'split_check.tsv'), 'w', encoding='utf-8', newline='\n') as f_:
    f_.write('form\tbook_values\thead\trest\treason\n')
    for l_, h_, r_, w_ in SPLIT_CHECK:
        f_.write('%s\t%d\t%s\t%s\t%s\n' % (l_, forms.get(l_, 0), h_, r_, w_))
rec['bracket_diff'] = len(BR_DIFF)
rec['bracket_initial_same'] = len(BR_INIT)
rec['bracket_initial_variant'] = sum(1 for x in BR_CHECK if x[2].startswith('이니셜은'))
rec['split_blocked'] = len(SPLIT_CHECK)
open(os.path.join(OUT, 'unsplit_generic.tsv'), 'w', encoding='utf-8', newline='\n').write(''.join('\t'.join(t_) + '\n' for t_ in sorted(set(UNSPLIT_GENERIC))))
json.dump(rec, open(os.path.join(OUT, 'run_record.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
print(json.dumps({k: rec[k] for k in ('forms', 'book_values', 'entities', 'relations', 'grade_forms', 'grade_values', 'publisher_type_entities', 'relations_by_kind')}, ensure_ascii=False))

print('번호 단위 등록', dict(Counter(NUMREG_ST.values())), '개체의 등록 방식', dict(NR_HOW))

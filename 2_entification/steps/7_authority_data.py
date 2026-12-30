# 사. 출판사 전거 데이터 작성
def legal_strip(s):
    s = s.strip()
    if s.startswith('[') and s.endswith(']'):
        s = s[1:-1]
    for m in LEGAL:
        s = s.replace(m, '')
    return s.strip()
PUBLISHER_FORMS = defaultdict(list)
for e_ in ENT:
    PUBLISHER_FORMS[PUBLISHER_OF[e_]].append(e_)
AUTH_SET_STAT = Counter()
_given = {e_: (s5[e_]['ids'][0] if s5[e_]['status'] == '부여' and s5[e_]['ids'] else None) for e_ in ENT}
for g_, es_ in sorted(PUBLISHER_FORMS.items()):
    ids_ = sorted({_given[e_] for e_ in es_ if _given[e_]})
    if len(ids_) == 1:
        for e_ in es_:
            if _given[e_] != ids_[0]:
                s5[e_] = dict(ids=list(ids_), status='부여', pref=False)
                for m_ in ENT[e_]:
                    add_code(m_, '병합한 뒤 전거를 연결', 'R9.1')
                AUTH_SET_STAT['병합한 뒤 전거를 연결한 후보'] += 1
    elif len(ids_) >= 2:
        AUTH_SET_STAT['전거가 2개 이상인 발행처 개체'] += 1
        for e_ in es_:
            if _given[e_]:
                for m_ in ENT[e_]:
                    add_code(m_, '전거가 2개 이상인 발행처 개체', 'R9.2')
MERGE_STAT = dict(variants_excluded_by_name=dict(Counter(r_ for _, _, r_ in set(NAME_DEM))), other_script_forms_excluded_by_name=len(NAME_DEM_R33), translation_pairs=len(XLANG_PAIRS), translation_sources=dict(XLANG_SOURCES),
                first_pass_publishers=PASS1_SETS, publishers=len(PUBLISHER_FORMS), log=dict(Counter(t_[0] for t_ in MERGE_LOG)), authority_after_merge=dict(AUTH_SET_STAT))
name_of = {}
for e in ENT:
    ms = ENT[e]
    ids = s5[e]['ids']
    if len(ids) == 1 and s5[e]['status'] == '부여' and orgs[ids[0]]['pub'] and s5[e]['pref']:
        nm = orgs[ids[0]]['pref']
        rule = 'R8.1'
        if s3[e] == 'foreign' and HANGUL.search(nm):
            for m in ms:
                add_code(m, '국외 발행처의 전거 이름이 한글임', 'R8.1')
    else:
        pool = ms
        rule = 'R8.2'
        if s3[e] != 'foreign' and E_HANGUL[e] and any(not HANGUL.search(m) for m in ms):
            pool = [m for m in ms if HANGUL.search(m)]
            rule = 'R8.3'
        elif s3[e] == 'foreign':
            orig = [m for m in ms if not HANGUL.search(m)]
            pool = orig or ms
            rule = 'R8.4'
        best = sorted(pool, key=lambda m: (-forms[m], m))[0]
        nm = legal_strip(best)
        m2 = BRACKET.match(nm)
        if rule in ('R8.2', 'R8.3') and m2:
            a, b = m2.group(1).strip(), m2.group(2).strip()
            nm = a if HANGUL.search(a) or not HANGUL.search(b) else b
    name_of[e] = (nm, rule)
def official(e):
    out = {}
    for idx in reg_own(e)[0]:
        r = REC[idx]
        out[biz_of(idx)] = f"{r['BPLC_NM']}|{r['LCPMT_YMD']}|{r['SALS_STTS_NM']}"
    return [out[k] for k in sorted(out)]
PUB_AUTH_REP, PUB_AUTH_OTHER = {}, {}
for g_, es_ in sorted(PUBLISHER_FORMS.items()):
    ids_ = sorted({s5[e_]['ids'][0] for e_ in es_ if s5[e_]['status'] == '부여' and s5[e_]['ids']})
    if not ids_:
        continue
    r81 = sorted([e_ for e_ in es_ if name_of[e_][1] == 'R8.1' and s5[e_]['ids']], key=lambda e_: (-ent_books(e_), e_))
    wid = sorted([e_ for e_ in es_ if s5[e_]['status'] == '부여' and s5[e_]['ids']], key=lambda e_: (-ent_books(e_), e_))
    rep_ = s5[(r81 or wid)[0]]['ids'][0]
    rp_ = PUBLISHER_OF[es_[0]]
    rep_ = s5[rp_]['ids'][0] if (name_of[rp_][1] == 'R8.1' and s5[rp_]['ids']) else s5[wid[0]]['ids'][0]
    for e_ in es_:
        PUB_AUTH_REP[e_] = rep_
        PUB_AUTH_OTHER[e_] = [i_ for i_ in ids_ if i_ != rep_]
MERGE_STAT['publisher_authority'] = dict(publishers=len({PUBLISHER_OF[e_] for e_ in PUB_AUTH_REP}), multi=len({PUBLISHER_OF[e_] for e_ in PUB_AUTH_OTHER if PUB_AUTH_OTHER[e_]}))
def name_regs(e):
    out = {}
    for m in ENT[e]:
        for lv in ('N1', 'N2'):
            for idx in F[m]['reg'][lv]:
                r = REC[idx]
                out[biz_of(idx)] = f"{r['BPLC_NM']}|{r['LCPMT_YMD']}|{r['SALS_STTS_NM']}"
    return [out[k] for k in sorted(out)]
grade = {}
V_LINK = '연결'
for l in FORMS:
    kind = s1[l][0]
    grade[l] = V_NONE if kind in ('오류 문자열', '발행처 불명 표시', '지명만 있는 값') else V_LINK
    add_code(l, '', 'R7.1' if grade[l] == V_NONE else 'R7.5')

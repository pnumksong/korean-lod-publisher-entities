# 가. 표기 정규화
s1 = {}
SUBUNIT_EXTRA = ['출판본부', '출판기획국', '출판사업부', '출판사업본부', '단행본사업본부', '사업본부', 'Publishing House']
ROLE_HEAD = {}
def has_alpha(s):
    return any(ch.isalpha() for ch in s)
def strip_one(rest, words):
    return n1(rest) in {n1(w) for w in words}
SHORT_LAT = re.compile(r'[A-Za-z]{1,2}')
SPLIT_CHECK = []
VAL_BOOKS0 = defaultdict(set)
for bid_, ps_ in book_pubs.items():
    for v_ in ps_:
        VAL_BOOKS0[v_].add(bid_)
def book_side_ok(vb, gb):
    nv = {r_ for b_ in vb for r_ in book_regs.get(b_, [])}
    pv = {BOOK_PL.get(b_) for b_ in vb} - {'', None}
    ng = {r_ for b_ in gb for r_ in book_regs.get(b_, [])}
    pg = {BOOK_PL.get(b_) for b_ in gb} - {'', None}
    return bool(nv & ng) or bool(pv & pg)
def split_ok(l, head, rest):
    if SHORT_LAT.fullmatch(head.strip()) or SHORT_LAT.fullmatch(rest.strip()):
        SPLIT_CHECK.append((l, head, rest, '로마자 1 ~ 2자의 이니셜인 이름이 있음'))
        return False
    vb = VAL_BOOKS0.get(l, set())
    for k_, nm_ in ((n1(head), head), (n1(rest), rest)):
        fs_ = N1_FORMS.get(k_, set()) - {l}
        gb = set().union(*[VAL_BOOKS0.get(f_, set()) for f_ in fs_]) - vb if fs_ else set()
        if gb and not book_side_ok(vb, gb):
            SPLIT_CHECK.append((l, head, rest, '발행처가 「%s」인 다른 도서와 일치하는 발행자번호나 발행지가 없음' % nm_))
            return False
    return True
def classify(l, allow_split=True):
    low = l.lower()
    if any(e in low for e in ERROR) or not has_alpha(l):
        s1[l] = ('오류 문자열', None)
        add_code(l, '오류 문자열', 'R1.1')
        return
    if re.sub(r'[\s\[\]]', '', low) in UNKNOWN:
        s1[l] = ('발행처 불명 표시', None)
        add_code(l, '발행처 불명 표시', 'R1.2')
        return
    core = re.sub(r'\(.*?\)', '', l)
    whole_match = F[l]['strong'] or F[l]['auth_low'] or F[l]['reg_low']
    if is_place(l) and not whole_match:
        s1[l] = ('지명만 있는 값', None)
        add_code(l, '지명만 있는 값', 'R1.2a')
        return
    if eff(l) != l:
        add_code(l, '괄호 안의 지명 제외', 'R1.6a')
    cjm_ = False
    if allow_split and (not whole_match) and _CJ_SYM.search(l):
        _ca, _cr = cj_match(core)
        if not (_ca or _cr):
            _ca, _cr = cj_match(l)
        if _ca or _cr:
            cjm_ = True
            whole_match = True
    if allow_split and not whole_match and any(sp in core for sp in SPLIT):
        ps = [p.strip() for p in re.split('|'.join(re.escape(sp) for sp in SPLIT), core) if p.strip()]
        _merged = set()
        if len(ps) >= 3:
            i_ = 0
            out_ = []
            while i_ < len(ps):
                hit_ = None
                for j_ in range(len(ps), i_ + 1, -1):
                    if j_ - i_ >= len(ps):
                        continue
                    a_, b_ = cj_match('&'.join(ps[i_:j_]))
                    if a_ or b_:
                        st_ = core.find(ps[i_])
                        en_ = core.find(ps[j_ - 1], st_) + len(ps[j_ - 1])
                        hit_ = (j_, core[st_:en_].strip() if st_ >= 0 and en_ > st_ else '&'.join(ps[i_:j_]))
                        break
                if hit_:
                    out_.append(hit_[1])
                    _merged.add(hit_[1])
                    i_ = hit_[0]
                else:
                    out_.append(ps[i_])
                    i_ += 1
            ps = out_
        ks = [n1(p) for p in ps]
        if len(ps) >= 2 and all(p in _merged or (keyok(k) and (len(k) >= 2 or not HANGUL.search(k)) and k in STRONG_KEYS) for p, k in zip(ps, ks)) and not has_generic_part(l, ps):
            s1[l] = ('여러 발행처를 나열한 값', ps)
            add_code(l, '여러 발행처를 나열한 값', 'R1.3')
            return
    if not F[l]['strong'] and not cjm_ and ' ' in l.strip() and not BRACKET.match(eff(l)):
        head, rest = eff(l).strip().split(' ', 1)
        hk, rk = n1(head), n1(rest)
        variant = len(N1_FORMS[n1(eff(l))] - {l}) > 0
        if variant and rk in N1_FORMS:
            variant = False
        tailword = strip_one(rest, TAIL_STRIP + TAIL_BOTH + GENERIC + BRANDTAIL) or any(rk.endswith(n1(w)) for w in SUBUNIT_WORD + SUBUNIT_EXTRA)
        same_co = bool(STRONG_KEYS.get(hk, set()) & STRONG_KEYS.get(rk, set()))
        place_head = is_place(head) or head in PLACE_FULL
        roleword = rest.strip() in ROLEWORD
        if roleword and len(hk) >= 2 and hk in STRONG_KEYS and not place_head:
            ROLE_HEAD[l] = hk
            add_code(l, '이름 뒤의 역할 낱말', 'R1.4a')
        if not roleword and len(hk) >= 2 and (hk in STRONG_KEYS) and (not place_head) and ('대학' not in head) and any((rk.endswith(n1(w)) for w in SUBUNIT_WORD + SUBUNIT_EXTRA)):
            ROLE_HEAD[l] = hk
            add_code(l, '이름 뒤의 하위 부서 낱말', 'R1.4a')
        if allow_split and len(hk) >= 2 and hk in STRONG_KEYS and rk and rk != hk and not variant and not tailword and not same_co and not place_head and not roleword and split_ok(l, head, rest) and not has_generic_part(l, [head, rest]):
            s1[l] = ('띄어쓰기로 구분한 값', [head, rest])
            add_code(l, '띄어쓰기로 구분한 값', 'R1.4')
            return
    s1[l] = ('분해하지 않은 값', None)
    if l.strip().startswith('[') and l.strip().endswith(']'):
        add_code(l, '대괄호 안에 기재된 이름', 'R1.5')
for l in FORMS:
    classify(l)
SPLIT_OF = {l: [x.strip() for x in s1[l][1] if x.strip()] for l in FORMS if s1[l][0] in ('여러 발행처를 나열한 값', '띄어쓰기로 구분한 값')}
SPLIT_NEW = []
if SPLIT_OF:
    for bid in sorted(book_pubs):
        if any(v in SPLIT_OF for v in book_pubs[bid]):
            out_ = []
            for v in book_pubs[bid]:
                for x in (SPLIT_OF[v] if v in SPLIT_OF else [v]):
                    if x not in out_:
                        out_.append(x)
            book_pubs[bid] = out_
    accumulate()
    SPLIT_NEW = sorted(set(forms) - set(FORMS))
    for l in SPLIT_NEW:
        m_ = BRACKET.match(eff(l))
        if m_ and not bracket_same(n1(m_.group(1)), n1(m_.group(2))):
            BRACKET_REL_FORM.add(l)
        LAD[l] = match_ladder(l)
        F[l] = feat(l)
        if F[l]['strong']:
            for k in LAD[l]['N1']:
                STRONG_KEYS[k].add(l)
        N1_FORMS[n1(eff(l))].add(l)
    for l in SPLIT_NEW:
        classify(l, allow_split=False)
        add_code(l, '분해하여 얻은 이름', 'R1.4b')
    FORMS = sorted(set(FORMS) | set(SPLIT_NEW))
LINKABLE = [l for l in FORMS if s1[l][0] == '분해하지 않은 값']

parent = {l: l for l in LINKABLE}
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        if (forms[ra], ra) < (forms[rb], rb):
            ra, rb = rb, ra
        parent[rb] = ra
bracket_rel = []
ident = {}
_LINK_SET = set(LINKABLE)
BR_ASSIGN = {}
for l in LINKABLE:
    le = eff(l)
    ks = {n1(le)}
    if re.search(r'\d', le):
        ks.add(n1(num_read(le)))
    if '社' in le or '出版' in le:
        ks.add(n1(sym_read_all(le)))
    if l in ROLE_HEAD:
        ks.add(ROLE_HEAD[l])
    m = BRACKET.match(le)
    if m:
        a, b = n1(m.group(1)), n1(m.group(2))
        if bracket_same(a, b):
            ks |= {a, b}
            add_code(l, '', 'R2.2')
        elif a and b:
            bracket_rel.append((l, m.group(1).strip(), m.group(2).strip()))
            add_code(l, '괄호 안팎이 다른 이름', 'R2.3')
            if keyok(b) and (N1_FORMS.get(b, set()) & _LINK_SET) - {l}:
                ks = {b}; BR_ASSIGN[l] = ('inner', a, a)
                add_code(l, '괄호 안의 이름으로 연결', 'R2.3')
            elif keyok(a) and (N1_FORMS.get(a, set()) & _LINK_SET) - {l}:
                ks = {a}; BR_ASSIGN[l] = ('outer', b, a)
                add_code(l, '괄호 밖의 이름으로 연결', 'R2.3')
            else:
                BR_ASSIGN[l] = ('own', b, a)
    ident[l] = {k for k in ks if keyok(k)} | {n1(le)}
COMPANY_WORD = {n1(w) for w in FORMTAIL} | {n1(r_[0]) for r_ in D['company_type_words']} | {n1(w) for w in ('책방', '서원', '시선', '프레스', '퍼블리싱', '퍼블리셔', '도서출판', '주식회사', '출판그룹', 'publishing', 'press', 'pub')}
BR_DIFF, BR_PARENT, BR_SAME_NAME, BR_CHECK, BR_INIT = {}, [], {}, [], {}
LETTER_NAME = dict(a='에이', b='비', c='씨', d='디', e='이', f='에프', g='지', h='에이치', i='아이', j='제이', k='케이', l='엘', m='엠', n='엔', o='오', p='피', q='큐', r='알', s='에스', t='티', u='유', v='브이', w='더블유', x='엑스', y='와이', z='제트')
def initial_same(t, p):
    nt, np_ = n1(t), n1(p)
    if np_ == ''.join(LETTER_NAME.get(c, c) for c in nt.lower()):
        return True
    return any((np_.startswith(w) and np_[len(w):] == nt) or (np_.endswith(w) and np_[:-len(w)] == nt) for w in COMPANY_WORD if w)
_BRF = {l_ for l_ in LINKABLE if BRACKET.match(eff(l_))}
_tp = {l_: l_ for l_ in LINKABLE if l_ not in _BRF}
def _tf(x):
    while _tp[x] != x:
        _tp[x] = _tp[_tp[x]]
        x = _tp[x]
    return x
_tk = defaultdict(list)
for l_ in LINKABLE:
    if l_ in _tp:
        for k_ in sorted(ident[l_]):
            _tk[k_].append(l_)
for k_ in sorted(_tk):
    for x_ in _tk[k_][1:]:
        ra_, rb_ = _tf(_tk[k_][0]), _tf(x_)
        if ra_ != rb_:
            _tp[rb_] = ra_
_gm = defaultdict(list)
for l_ in _tp:
    _gm[_tf(l_)].append(l_)
def _grp(k):
    if not k or k in COMPANY_WORD or k not in _tk or not keyok(k):
        return None
    return _tf(_tk[k][0])
_G_PLACES = defaultdict(set)
for bid_, b_ in BOOK.items():
    pl_ = re.sub(r'[\[\]\s]', '', b_['publicationPlace'].split(' | ')[0]) if b_['publicationPlace'] else ''
    if pl_:
        for v_ in book_pubs[bid_]:
            _G_PLACES[v_].add(pl_)
_GREG = {}
def _greg(g):
    if g in _GREG:
        return _GREG[g]
    ms_ = _gm[g]
    ys_ = [y for m in ms_ for y in year_cnt.get(m, {}) if y]
    pls_ = {p for m in ms_ for p in _G_PLACES.get(m, ())}
    ok_ = set()
    for i in sorted({i for m in ms_ for lv in ('N1', 'N2') for i in F[m]['reg'][lv]}):
        r_ = REC[i]
        y_, c_ = (r_.get('LCPMT_YMD') or '')[:4], (r_.get('CLSBIZ_YMD') or '')[:4]
        t_ok = bool(ys_) and y_.isdigit() and int(y_) <= max(ys_) and (not c_.isdigit() or int(c_) >= min(ys_))
        sg_, sd_ = re.sub(r'(특별자치시|특별자치도|특별시|광역시|시|군|구|도)$', '', r_.get('SGG') or ''), (r_.get('SIDO') or '')[:2]
        p_ok = (not pls_) or any((sg_ and sg_ in p) or (sd_ and sd_ in p) for p in pls_)
        if t_ok and p_ok:
            ok_.add(biz_of(i))
    _GREG[g] = ok_
    return ok_
def _strong(t):
    lad = ladder(t)
    return any(RIDX[lv].get(k) for lv in ('N1', 'N2') for k in lad[lv]) or any(orgs[i]['pub'] for lv in ('N1', 'N2') for k in lad[lv] for i in AIDX[lv].get(k, ()))
def _split_side(t):
    t = t.strip()
    if ' ' not in t or _strong(t):
        return None
    head, rest = t.split(' ', 1)
    hk, rk = n1(head), n1(rest)
    variant = len(N1_FORMS.get(n1(t), set())) > 0
    if variant and rk in N1_FORMS:
        variant = False
    tailword = strip_one(rest, TAIL_STRIP + TAIL_BOTH + GENERIC + BRANDTAIL) or any(rk.endswith(n1(w)) for w in SUBUNIT_WORD)
    same_co = bool(STRONG_KEYS.get(hk, set()) & STRONG_KEYS.get(rk, set()))
    place_head = is_place(head) or head in PLACE_FULL
    roleword = rest.strip() in ROLEWORD
    if SHORT_LAT.fullmatch(head.strip()) or SHORT_LAT.fullmatch(rest.strip()):
        return None
    if len(hk) >= 2 and hk in STRONG_KEYS and rk and rk != hk and not variant and not tailword and not same_co and not place_head and not roleword:
        return head, rest
    return None
_FBOOKS = defaultdict(set)
for bid_, ps_ in book_pubs.items():
    for v_ in ps_:
        _FBOOKS[v_].add(bid_)
_VBOOKS = defaultdict(set)
for bid_, b_ in BOOK.items():
    for v_ in b_['publisher'].split(' | '):
        if v_:
            _VBOOKS[v_].add(bid_)
def _gname(g):
    return sorted(_gm[g], key=lambda x: (-forms[x], x))[0] if g is not None else ''
for l_ in sorted(_BRF):
    m_ = BRACKET.match(eff(l_))
    o_, i_ = m_.group(1).strip(), m_.group(2).strip()
    if not (n1(o_) and n1(i_)):
        continue
    now_ = 'R2.2' if 'R2.2' in rules_hit[l_] else 'R2.3'
    if SHORT_LAT.fullmatch(o_) or SHORT_LAT.fullmatch(i_):
        t_, p_ = (o_, i_) if SHORT_LAT.fullmatch(o_) else (i_, o_)
        if initial_same(t_, p_):
            BR_INIT[l_] = (n1(t_), n1(p_))
            BR_CHECK.append((l_, now_, '이니셜과 같은 이름', '', ''))
        else:
            BR_CHECK.append((l_, now_, '이니셜은 함께 기재된 이름의 이형 표기', '', ''))
            BR_SAME_NAME[l_] = n1(p_)
        continue
    do_, di_ = _split_side(o_), _split_side(i_)
    ka_, kb_ = n1(o_), n1(i_)
    par_ = []
    if do_:
        ka_ = n1(do_[1]); par_.append(n1(do_[0]))
    if di_:
        kb_ = n1(di_[1]); par_.append(n1(di_[0]))
    go_, gi_ = _grp(ka_), _grp(kb_)
    ro_ = _greg(go_) if go_ is not None else set()
    ri_ = _greg(gi_) if gi_ is not None else set()
    regc_ = now_ == 'R2.2' and go_ is not None and gi_ is not None and go_ != gi_ and bool(ro_) and bool(ri_) and not (ro_ & ri_)
    dec_ = '분해' if (do_ or di_) else ('등록 업체가 다름' if regc_ else '')
    if not dec_:
        continue
    vb_ = _VBOOKS.get(l_, set())
    bad_ = []
    for nm_, g_ in [('모출판사 ' + p_, _grp(p_)) for p_ in par_] + [('바깥', go_), ('안', gi_)]:
        if g_ is None:
            continue
        gb_ = set().union(*[_FBOOKS.get(x_, set()) for x_ in _gm[g_]]) - vb_
        if gb_ and not book_side_ok(vb_, gb_):
            bad_.append(nm_)
    if bad_ and (not (regc_ and (not (do_ or di_)))):
        BR_CHECK.append((l_, now_, '%s, 도서 대조 결과가 맞지 않음(%s): %s 유지' % (dec_, ', '.join(bad_), now_), _gname(go_), _gname(gi_)))
        continue
    BR_CHECK.append((l_, now_, '%s: 다른 이름(R2.3)' % dec_, _gname(go_), _gname(gi_)))
    BR_DIFF[l_] = (ka_, kb_, now_)
    for pk_ in par_:
        BR_PARENT.append((l_, pk_))
def mark_same_name(l, code):
    if 'R2.3' in rules_hit[l]:
        rules_hit[l].remove('R2.3')
        if 'R2.2' not in rules_hit[l]:
            rules_hit[l].append('R2.2')
    for c_ in ('괄호 안팎이 다른 이름', '괄호 안의 이름으로 연결', '괄호 밖의 이름으로 연결'):
        if c_ in codes[l]:
            codes[l].remove(c_)
    add_code(l, code, 'R2.2')
    bracket_rel[:] = [x for x in bracket_rel if x[0] != l]
    BR_ASSIGN.pop(l, None)
    BRACKET_REL_FORM.discard(l)
for l in sorted(BR_SAME_NAME):
    k_ = BR_SAME_NAME[l]
    mark_same_name(l, '이니셜은 함께 기재된 이름의 이형 표기')
    ident[l] = ({k_} if keyok(k_) else set()) | {n1(eff(l))}
    LAD[l] = match_ladder(l)
    F[l] = feat(l)
for l in sorted(BR_INIT):
    ti_, pk_ = BR_INIT[l]
    mark_same_name(l, '이니셜과 같은 이름')
    ident[l] = {ti_} | ({pk_} if keyok(pk_) else set()) | {n1(eff(l))}
    LAD[l] = match_ladder(l)
    F[l] = feat(l)
for l in sorted(BR_DIFF):
    a, b = BR_DIFF[l][:2]
    was_other_name_ = BR_DIFF[l][2] == 'R2.3'
    le = eff(l)
    m = BRACKET.match(le)
    if not was_other_name_:
        rules_hit[l].remove('R2.2')
    ks = {n1(le)}
    if re.search(r'\d', le):
        ks.add(n1(num_read(le)))
    if '社' in le or '出版' in le:
        ks.add(n1(sym_read_all(le)))
    if l in ROLE_HEAD:
        ks.add(ROLE_HEAD[l])
    if not was_other_name_:
        bracket_rel.append((l, m.group(1).strip(), m.group(2).strip()))
    for c_ in ('괄호 안의 이름으로 연결', '괄호 밖의 이름으로 연결'):
        if c_ in codes[l]:
            codes[l].remove(c_)
    add_code(l, '괄호 안팎이 다른 이름', 'R2.3')
    add_code(l, '괄호 안팎을 대조하여 다른 이름으로 결정', 'R2.3')
    if keyok(b) and (N1_FORMS.get(b, set()) & _LINK_SET) - {l}:
        ks = {b}; BR_ASSIGN[l] = ('inner', a, a)
        add_code(l, '괄호 안의 이름으로 연결', 'R2.3')
    elif keyok(a) and (N1_FORMS.get(a, set()) & _LINK_SET) - {l}:
        ks = {a}; BR_ASSIGN[l] = ('outer', b, a)
        add_code(l, '괄호 밖의 이름으로 연결', 'R2.3')
    else:
        BR_ASSIGN[l] = ('own', b, a)
    ident[l] = {k for k in ks if keyok(k)} | {n1(le)}
    BRACKET_REL_FORM.add(l)
    LAD[l] = match_ladder(l)
    F[l] = feat(l)
KIDX = defaultdict(list)
for l in LINKABLE:
    for k in sorted(ident[l]):
        KIDX[k].append(l)
for k in sorted(KIDX):
    ls = KIDX[k]
    for x in ls[1:]:
        union(ls[0], x)
        add_code(x, '', 'R2.1')
def comp_members():
    cm = defaultdict(list)
    for l in LINKABLE:
        cm[find(l)].append(l)
    return cm
cm = comp_members()
def comp_feat(c):
    ms = cm[c]
    a1 = set().union(*[{i for i in F[m]['auth']['N1'] if not SUBUNIT.match(orgs[i]['pref'])} for m in ms])
    r1 = set().union(*[{biz_of(i) for i in F[m]['reg']['N1']} for m in ms])
    sreg = Counter()
    areg = Counter()
    for m in ms:
        sreg.update(regs_solo[m])
        areg.update(regs_all[m])
    return a1, r1, sreg, areg
LKIDX = {'N3': defaultdict(set), 'N4': defaultdict(set)}
for c, ms in cm.items():
    for m in ms:
        k3 = set()
        for k in ident[m]:
            k3 |= {x for x in tail3(k) if keyok(x)} | {k}
        k3 |= {x for x in FIRST_PASS_KEYS.get(m, set()) if keyok(x)}
        k4 = k3 | {depunct(x) for x in k3 if keyok(depunct(x))}
        for k in k3:
            LKIDX['N3'][k].add(c)
        for k in k4:
            LKIDX['N4'][k].add(c)
ladder_pairs = {}
SKIP_BIG = 0
for lv in ('N3', 'N4'):
    for k in sorted(LKIDX[lv]):
        cs = sorted(LKIDX[lv][k])
        if len(cs) < 2:
            continue
        if len(cs) > P['same_name_max_candidates']:
            SKIP_BIG += 1
            continue
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                key = (cs[i], cs[j])
                if key not in ladder_pairs:
                    ladder_pairs[key] = lv
same_cand, merges = [], []
FEAT = {c: comp_feat(c) for c in cm}
def comp_tel(c):
    return {REC_TEL[i] for m in cm[c] for lv in ('N1', 'N2') for i in F[m]['reg'][lv] if i in REC_TEL}
CTEL = {c: comp_tel(c) for c in cm} if REC_TEL else {}
AUTH_DF = Counter()
for v in FORMS:
    AUTH_DF.update(authors[v])
def comp_books(c):
    au = set()
    pc = Counter()
    for m in cm[c]:
        au |= {x for x in authors[m] if AUTH_DF[x] <= P['shared_author_max_forms']}
        for p, n in places[m].items():
            t = place_token(place_canon(p))
            if t:
                pc[t] += n
    top = sorted(pc.items(), key=lambda x: (-x[1], x[0]))[0][0] if pc else ''
    return au, top
BFEAT = {c: comp_books(c) for c in cm}
def comp_auth_any(c):
    s = set()
    for m in cm[c]:
        for lv in LEVELS:
            s |= {i for i in F[m]['auth'].get(lv, ()) if not SUBUNIT.match(orgs[i]['pref'])}
    return s
AANY = {c: comp_auth_any(c) for c in cm}
_COMPANY_WORDS = sorted(['출판회사', '출판사', '出版社', '출판부', '출판국', '출판', '사', '社', '출판문화사', '출판문화', '출판그룹', '미디어그룹'], key=len, reverse=True)
def _strip_company_words(k):
    for _ in range(2):
        for t in _COMPANY_WORDS:
            if k.endswith(t) and len(k) > len(t):
                k = k[:-len(t)]
                break
    return k
def _cregs(c):
    out = defaultdict(lambda: [[], set()])
    for i in sorted({i for m in cm[c] for lv in ('N1', 'N2') for i in F[m]['reg'][lv]}):
        b_ = biz_of(i)[0]
        out[b_][0].append(REC[i])
        if i in REC_TEL:
            out[b_][1].add(REC_TEL[i])
    return out
def _csame(a, b):
    A, B = _cregs(a), _cregs(b)
    if not A or not B:
        return ''
    if set(A) & set(B):
        return 'biz'
    if {r.get('LCPMT_YMD') for v_ in A.values() for r in v_[0] if r.get('LCPMT_YMD')} & {r.get('LCPMT_YMD') for v_ in B.values() for r in v_[0] if r.get('LCPMT_YMD')}:
        return 'date'
    for x in sorted(A):
        for y in sorted(B):
            if _strip_company_words(x) == _strip_company_words(y):
                if A[x][1] & B[y][1]:
                    return 'tel'
                if {(r.get('SIDO'), r.get('SGG')) for r in A[x][0] if r.get('SGG')} & {(r.get('SIDO'), r.get('SGG')) for r in B[y][0] if r.get('SGG')}:
                    return 'place'
    return ''
for (a, b), lv in sorted(ladder_pairs.items()):
    a1, r1, sa, aa = FEAT[a]
    b1, rb1, sb, ab = FEAT[b]
    au_a, pl_a = BFEAT[a]
    au_b, pl_b = BFEAT[b]
    reg_sig = any(n >= P['number_user_min_books'] and r in ab for r, n in sa.items()) or any(n >= P['number_user_min_books'] and r in aa for r, n in sb.items())
    shared_any = bool(set(aa) & set(ab))
    auth_common = bool(au_a & au_b)
    place_same = compat(pl_a, pl_b)
    place_diff = bool(pl_a) and bool(pl_b) and not place_same
    same_auth_any = bool(AANY[a] & AANY[b]) and (place_same or auth_common)
    tel_sig = bool(CTEL and CTEL[a] & CTEL[b])
    sig = reg_sig or bool(a1 & b1) or bool(r1 & rb1) or shared_any or same_auth_any or tel_sig
    opposite = bool(a1) and bool(b1) and not (a1 & b1) and not shared_any
    if opposite:
        w3_ = _csame(a, b)
        if w3_:
            opposite = False
    dup = bool(a1) and bool(b1) and not (a1 & b1) and shared_any
    book_opp = place_diff and not shared_any and not auth_common and not (r1 & rb1)
    if dup:
        same_cand.append((a, b, lv, '전거가 중복된 것으로 볼 수 있음', V_CAND))
    elif opposite:
        same_cand.append((a, b, lv, '정규화 결과가 같으나 전거가 서로 다름', 'diff'))
    elif sig:
        merges.append((a, b, lv))
    elif auth_common:
        same_cand.append((a, b, lv, '정규화 결과가 같고 같은 저자의 도서가 있음', V_CAND))
    elif book_opp:
        same_cand.append((a, b, lv, '정규화 결과가 같으나 발행지가 서로 다름', 'diff'))
    elif place_same:
        same_cand.append((a, b, lv, '정규화 결과와 발행지가 같음', V_CAND))
    else:
        same_cand.append((a, b, lv, '정규화 결과만 일치', V_CAND if lv == 'N4' else V_HOLD))
FORBID = defaultdict(set)
for x_, y_, lv_, code_, g_ in same_cand:
    if g_ == 'diff':
        FORBID[x_].add(y_)
        FORBID[y_].add(x_)
_FB = {r_: set(v_) for r_, v_ in FORBID.items()}
DIFF_KEPT = 0
for a, b, lv in merges:
    ra_, rb_ = find(a), find(b)
    if ra_ == rb_:
        continue
    if any(find(x_) == rb_ for x_ in _FB.get(ra_, ())) or any(find(x_) == ra_ for x_ in _FB.get(rb_, ())):
        DIFF_KEPT += 1
        for m in cm[b] + cm[a]:
            add_code(m, '다른 개체로 판정한 후보와 연결되므로 통합하지 않음', 'R2.4')
        continue
    union(a, b)
    nr_ = find(a)
    _FB[nr_] = _FB.get(ra_, set()) | _FB.get(rb_, set())
    for m in cm[b] + cm[a]:
        add_code(m, '정규화 결과가 같고 다른 근거도 있음', 'R2.4')
for a, b, lv, code, g in same_cand:
    for m in cm[a] + cm[b]:
        add_code(m, code, 'R2.4')
cm = comp_members()
comp_list = sorted(cm, key=lambda c: (-sum(forms[m] for m in cm[c]), c))
EID = {c: f'E{i + 1:05d}' for i, c in enumerate(comp_list)}
ENT = {EID[c]: sorted(cm[c], key=lambda m: (-forms[m], m)) for c in comp_list}
ENT_OF = {m: EID[find(m)] for m in LINKABLE}
def ent_books(e):
    return sum(forms[m] for m in ENT[e])
def ent_places(e):
    c = Counter()
    for m in ENT[e]:
        c.update(places[m])
    return c
def ent_top_place(e):
    c = ent_places(e)
    return c.most_common(1)[0][0] if c else ''
def ent_solo(e):
    return sum(solo[m] for m in ENT[e])
def ent_regs_solo(e):
    c = Counter()
    for m in ENT[e]:
        c.update(regs_solo[m])
    return c
def ent_regs_all(e):
    c = Counter()
    for m in ENT[e]:
        c.update(regs_all[m])
    return c
E_HANGUL = {e: any(HANGUL.search(m) for m in ENT[e]) for e in ENT}
ENT_OF_FORMS = ENT
S4RULE, S4CODE = {}, {}
HREAD = {r[0]: set(r[1].split()) for r in load_dict('hanja_readings') if len(r) >= 2}
def _dueum(s):
    c = ord(s) - 0xAC00
    if not 0 <= c < 11172:
        return s
    l, v, t = c // 588, (c % 588) // 28, c % 28
    if l == 5:
        l = 11 if v in (2, 6, 7, 12, 17, 20) else 2
    elif l == 2 and v in (6, 12, 17, 20):
        l = 11
    return chr(0xAC00 + l * 588 + v * 28 + t)
for _k in list(HREAD):
    HREAD[_k] |= {_dueum(x) for x in HREAD[_k]}
_CHAR_VARIANTS = defaultdict(set)
for _f in ('kTraditionalVariant', 'kSimplifiedVariant', 'kZVariant', 'kSemanticVariant'):
    for _c, _vs in VAR[_f].items():
        for _v in _vs:
            if _v != _c:
                _CHAR_VARIANTS[_c].add(_v)
                _CHAR_VARIANTS[_v].add(_c)
_HR0 = {k: set(v) for k, v in HREAD.items()}
for _c in sorted(_CHAR_VARIANTS):
    if _HR0.get(_c):
        continue
    for _v in _CHAR_VARIANTS[_c]:
        if _v in _HR0:
            HREAD.setdefault(_c, set()).update(_HR0[_v])
def read_same(ka, kb):
    if len(ka) != len(kb) or ka == kb:
        return False
    hit = False
    for x, y in zip(ka, kb):
        if x == y:
            continue
        if y in HREAD.get(x, ()) or x in HREAD.get(y, ()):
            hit = True
            continue
        return False
    return hit
E_NKEYS = {e: {k for m in ENT[e] for k in (n1(m), core_generic(n1(m))) if k} for e in ENT}
E_HAN = {e: any(HAN.search(k) for k in E_NKEYS[e]) for e in ENT}
def name_corr(a, b):
    if not ((E_HAN[a] and E_HANGUL[b]) or (E_HAN[b] and E_HANGUL[a])):
        return 'nohan'
    if any(read_same(x, y) for x in E_NKEYS[a] for y in E_NKEYS[b]):
        return 'read'
    return 'diff'

s3 = {}
equiv_pairs = []
HANJA_DIFF = []
for e in ENT:
    tp = ent_top_place(e)
    if not E_HANGUL[e] and tp and place_domestic(tp):
        s3[e] = 'domestic-nonhangul'
        for m in ENT[e]:
            add_code(m, '국내 발행처의 한자 표기' if HAN.search(m) else '', 'R3.1')
    elif not E_HANGUL[e] and tp and not place_domestic(tp):
        s3[e] = 'foreign'
        for m in ENT[e]:
            add_code(m, '국외 발행처', 'R3.2')
    else:
        s3[e] = 'domestic'
ENCO = {r_[0].strip().lower() for r_ in D['english_company_words'] if r_ and r_[0].strip()}
X_CHO = ['K', 'K', 'N', 'T', 'T', 'R', 'M', 'P', 'P', 'S', 'S', '', 'S', 'S', 'S', 'K', 'T', 'P', 'H']
X_JONG = ['', 'K', 'K', 'K', 'N', 'N', 'N', 'T', 'R', 'K', 'M', 'P', 'S', 'T', 'P', 'R', 'M', 'P', 'P', 'S', 'S', 'N', 'S', 'S', 'K', 'T', 'P', 'H']
X_DI = [('tch', 'S'), ('sch', 'S'), ('sh', 'S'), ('ph', 'P'), ('th', 'T'), ('ts', 'S'), ('tz', 'S'), ('ck', 'K'), ('qu', 'K'), ('ng', 'N'), ('gh', '')]
X_SG = {'b': 'P', 'p': 'P', 'f': 'P', 'v': 'P', 'k': 'K', 'q': 'K', 'd': 'T', 't': 'T', 'l': 'R', 'r': 'R', 'm': 'M', 'n': 'N', 's': 'S', 'z': 'S', 'j': 'S', 'h': 'H', 'x': 'KS'}
def x_skh(t):
    out = []
    for ch in t:
        o = ord(ch)
        if 0xAC00 <= o <= 0xD7A3:
            out += [X_CHO[(o - 0xAC00) // 588], X_JONG[(o - 0xAC00) % 28]]
        elif ch.isdigit():
            out.append(ch)
    return out
def x_skr(t):
    alts, t, i = [[]], t.lower(), 0
    while i < len(t):
        for d_, v_ in X_DI:
            if t.startswith(d_, i):
                opts = [v_]; i += len(d_); break
        else:
            c, nx = t[i], t[i + 1] if i + 1 < len(t) else ''
            if t.startswith('ch', i):
                opts = ['S', 'K']; i += 2
            else:
                opts = (['S'] if nx and nx in 'eiy' else ['K']) if c == 'c' else ((['K', 'S'] if nx and nx in 'eiy' else ['K']) if c == 'g' else ([X_SG[c]] if c in X_SG else ([c] if c.isdigit() else [''])))
                i += 1
        if len(alts) * len(opts) > 64:
            opts = opts[:1]
        alts = [x + [o] for x in alts for o in opts]
    return alts
def x_sk(lst):
    r = []
    for x in ''.join(lst):
        if x in 'HR':
            continue
        if not r or r[-1] != x:
            r.append(x)
    return ''.join(r)
def x_corr(x, y):
    if x == y:
        return len(x) >= 2
    return min(len(x), len(y)) >= 3 and (x.startswith(y) or y.startswith(x))
def x_lat_core(f):
    ws = re.findall('[a-z0-9]+', f.lower())
    return ''.join([w for w in ws if w not in ENCO] or ws)
def x_sound(lat, han):
    core = x_lat_core(lat)
    kh = x_sk(x_skh(han))
    if any(x_corr(kh, x_sk(a_)) for a_ in x_skr(core)):
        return True
    return x_corr(kh, x_sk(x_skh(''.join(LETTER_NAME.get(c, c) for c in core))))
def x_abbrev(lat, han):
    words = [w for w in re.findall('[A-Za-z]+', lat) if w.lower() not in ENCO]
    if len(words) >= 2:
        ini = ''.join(w[0] for w in words).lower()
    elif words and words[0].isupper() and len(words[0]) <= 5:
        ini = words[0].lower()
    else:
        return False
    return x_corr(x_sk(x_skh(han)), x_sk(x_skh(''.join(LETTER_NAME.get(c, c) for c in ini))))
def x_has_nh(t):
    return not HANGUL.search(t) and bool(re.search('[A-Za-z]', t) or HAN.search(t))
XLANG_NAMES = defaultdict(set)
XLANG_SOURCES = Counter()
def _add_xlang(nh, hg, src_):
    a_, b_ = n1(nh), n1(hg)
    if not a_ or not b_:
        return
    if b_ not in XLANG_NAMES[a_]:
        XLANG_SOURCES[src_] += 1
    XLANG_NAMES[a_].add(b_)
    if re.search('[A-Za-z]', nh):
        c_ = n1(' '.join(w for w in re.findall('[a-z0-9]+', nh.lower()) if w not in ENCO))
        if c_ and c_ != a_:
            XLANG_NAMES[c_].add(b_)
for f_ in sorted(FORMS):
    m_ = BRACKET.match(f_)
    if m_:
        o_, i_ = m_.group(1).strip(), m_.group(2).strip()
        if HANGUL.search(o_) and x_has_nh(i_):
            _add_xlang(i_, o_, 'bracket')
        elif HANGUL.search(i_) and x_has_nh(o_):
            _add_xlang(o_, i_, 'bracket')
for oid_ in sorted(orgs):
    ns_ = orgs[oid_]['alts']
    for x_ in [x for x in ns_ if x_has_nh(x)]:
        for h_ in [x for x in ns_ if HANGUL.search(x)]:
            _add_xlang(x_, h_, 'authority')
XLANG_INDEX = defaultdict(set)
for e in ENT:
    if E_HANGUL[e]:
        for m in ENT[e]:
            k = n1(m)
            if HANGUL.search(k):
                XLANG_INDEX[k].add(e)
def xlang_targets(f):
    ks = {n1(f)}
    if re.search('[A-Za-z]', f):
        c_ = n1(' '.join(w for w in re.findall('[a-z0-9]+', f.lower()) if w not in ENCO))
        if c_:
            ks.add(c_)
    out = set()
    for k in ks:
        for h in XLANG_NAMES.get(k, ()):
            out |= XLANG_INDEX.get(h, set())
    return out
def name_ok(a, b):
    if name_corr(a, b) == 'read':
        return '한자 독음 일치'
    for x, y in ((a, b), (b, a)):
        nh = [m for m in ENT[x] if not HANGUL.search(m)]
        hg = [m for m in ENT[y] if HANGUL.search(m)]
        if not nh or not hg:
            continue
        if any(y in xlang_targets(m) for m in nh):
            return '번역어 일치'
        lat = [m for m in nh if re.search('[A-Za-z]', m)]
        if any(x_sound(l_, h_) for l_ in lat for h_ in hg):
            return '발음 일치'
        if any(x_abbrev(l_, h_) for l_ in lat for h_ in hg):
            return '줄임말 일치'
    return ''
NAME_DEM_R33 = []
reg_owner = defaultdict(Counter)
for e in ENT:
    for r, n in ent_regs_solo(e).items():
        reg_owner[r][e] += n
TP = {e: ent_top_place(e) for e in ENT}
def tp_of(e):
    return TP[e]
for e in sorted(ENT):
    if E_HANGUL[e] or s3[e] == 'foreign':
        continue
    rs = ent_regs_solo(e)
    for r in sorted(rs):
        for o, n in sorted(reg_owner[r].items()):
            if o != e and E_HANGUL[o] and (rs[r] >= P['number_user_min_books'] or n >= P['number_user_min_books']):
                cof = any(co[m][x] for m in ENT[e] for x in ENT[o])
                code = '국내 발행처의 한자 표기' if any(HAN.search(m) for m in ENT[e]) else '다른 문자로 된 표기의 대응'
                pe, po = place_token(place_canon(tp_of(e))), place_token(place_canon(tp_of(o)))
                place_ok = not pe or not po or compat(pe, po)
                if not cof and place_ok and name_corr(e, o) == 'diff':
                    HANJA_DIFF.append((e, o))
                    continue
                if not cof and place_ok and code == '다른 문자로 된 표기의 대응' and not name_ok(e, o):
                    NAME_DEM_R33.append((e, o))
                    continue
                if not cof and place_ok:
                    equiv_pairs.append((e, o, code))
                    for m in ENT[e]:
                        add_code(m, code, 'R3.1' if code == '국내 발행처의 한자 표기' else 'R3.3')
equiv_pairs = sorted(set(equiv_pairs))
_HIDX = defaultdict(set)
for e in ENT:
    if E_HANGUL[e]:
        for k in E_NKEYS[e]:
            _HIDX[(len(k), k[0])].add((k, e))
_eq = {frozenset((x, y)) for x, y, _ in equiv_pairs}
read_pairs = set()
for e in sorted(ENT):
    if not E_HAN[e]:
        continue
    _fo = s3.get(e) == 'foreign'
    for k in sorted(E_NKEYS[e]):
        if len(k) < 2 or not HAN.search(k):
            continue
        for f in sorted(HREAD.get(k[0], set()) | {k[0]}):
            for kh, o in sorted(_HIDX.get((len(k), f), ())):
                if o != e and read_same(k, kh) and frozenset((e, o)) not in _eq:
                    if not _fo:
                        read_pairs.add(tuple(sorted((e, o))))
read_pairs = sorted(read_pairs)
_rp = set(read_pairs)
XLANG_PAIRS = set()
for e in sorted(ENT):
    if E_HANGUL[e]:
        continue
    for m in ENT[e]:
        for o in xlang_targets(m):
            p_ = tuple(sorted((e, o)))
            if o != e and frozenset((e, o)) not in _eq and p_ not in _rp:
                XLANG_PAIRS.add(p_)
XLANG_PAIRS = sorted(XLANG_PAIRS)
READ_SET = {frozenset(p_) for p_ in read_pairs}

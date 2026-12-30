# 나. 단체명 전거 및 출판사 등록정보 대조
E_YEARS = {}
for e in ENT:
    c_ = Counter()
    for m in ENT[e]:
        c_.update(year_cnt.get(m, {}))
    E_YEARS[e] = c_
F_PLACE = defaultdict(Counter)
for bid_, b_ in BOOK.items():
    pl_ = re.sub(r'[\[\]\s]', '', b_['publicationPlace'].split(' | ')[0]) if b_['publicationPlace'] else ''
    if pl_:
        for v_ in book_pubs[bid_]:
            F_PLACE[v_][pl_] += 1
E_PLACES = {}
for e in ENT:
    c_ = Counter()
    for m in ENT[e]:
        c_.update(F_PLACE.get(m, {}))
    E_PLACES[e] = c_
def _place_stem(s):
    return re.sub(r'(특별자치시|특별자치도|특별시|광역시|시|군|구|도)$', '', s)
def reg_fit(e, r):
    ys = [y for y in E_YEARS[e] if y]
    y, c = (r.get('LCPMT_YMD') or '')[:4], (r.get('CLSBIZ_YMD') or '')[:4]
    t_ok = bool(ys) and y.isdigit() and int(y) <= max(ys) and (not c.isdigit() or int(c) >= min(ys))
    sg, sd = _place_stem(r.get('SGG') or ''), (r.get('SIDO') or '')[:2]
    p_ok = any((sg and sg in p) or (sd and sd in p) for p in E_PLACES[e])
    return t_ok, p_ok

NR_TOL = 1
_NR_END = ('폐업', '취소', '말소', '직권', '제외')
def _nr_rec(i_):
    r_ = REC[i_]
    s_ = (r_.get('LCPMT_YMD') or '')[:4]
    c_ = (r_.get('CLSBIZ_YMD') or '')[:4]
    closed_ = (r_.get('SALS_STTS_NM') or '').startswith(_NR_END)
    return (int(s_) if s_.isdigit() else None), (int(c_) if (closed_ and c_.isdigit()) else None)
_NR_BYK = defaultdict(list)
for i_ in range(len(REC)):
    _NR_BYK[biz_of(i_)[0]].append(i_)
NR_CHAIN = {}
NR_CH = []
for k_, ids_ in _NR_BYK.items():
    ids_ = sorted(ids_, key=lambda i_: ((REC[i_].get('LCPMT_YMD') or '9999'), i_))
    open_ = []
    for i_ in ids_:
        s_, c_ = _nr_rec(i_)
        hit_ = None
        if s_ is not None:
            for j_, (ch_, end_) in enumerate(open_):
                if end_ is not None and end_ - 1 <= s_ <= end_ + 1:
                    hit_ = j_
                    break
        if hit_ is None:
            NR_CH.append([i_])
            open_.append((len(NR_CH) - 1, c_))
            NR_CHAIN[i_] = len(NR_CH) - 1
        else:
            ch_ = open_[hit_][0]
            NR_CH[ch_].append(i_)
            NR_CHAIN[i_] = ch_
            open_[hit_] = (ch_, c_)
def _nr_info(ch_):
    ss_, cs_, live_, pl_ = [], [], False, set()
    for i_ in NR_CH[ch_]:
        s_, c_ = _nr_rec(i_)
        if s_ is not None:
            ss_.append(s_)
        if c_ is None:
            live_ = True
        else:
            cs_.append(c_)
        pl_.add((_place_stem(REC[i_].get('SGG') or ''), (REC[i_].get('SIDO') or '')[:2]))
    return (min(ss_) if ss_ else None), (None if live_ or not cs_ else max(cs_)), pl_
_NR_YR = defaultdict(lambda: [9999, 0])
if allnum_p:
    for r_ in csv.DictReader(open(allnum_p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if (r_.get('first_year') or '').isdigit():
            y_ = _NR_YR[r_['registrant']]
            y_[0] = min(y_[0], int(r_['first_year']))
            y_[1] = max(y_[1], int(r_.get('last_year') or r_['first_year']))
_NR_GB = defaultdict(list)
for bid_, rs_ in book_regs.items():
    for g_ in rs_:
        _NR_GB[g_].append(bid_)
NUMREG = {}
NUMREG_ST = {}
for g_, bids_ in sorted(_NR_GB.items()):
    yrs_ = [BOOK_YR[b_] for b_ in bids_ if BOOK_YR[b_]]
    fy_, ly_ = _NR_YR[g_] if g_ in _NR_YR else ((min(yrs_), max(yrs_)) if yrs_ else (None, None))
    pls_ = {BOOK_PL[b_] for b_ in bids_ if BOOK_PL[b_]}
    fm_ = Counter(v_ for b_ in bids_ for v_ in book_pubs[b_])
    tot_ = sum(fm_.values())
    st_, anyc_ = '후보 없음', False
    for m_, n_ in fm_.most_common():
        if n_ < 0.1 * tot_ and st_ != '후보 없음':
            break
        if m_ not in F:
            continue
        chs_ = sorted({NR_CHAIN[i_] for lv_ in ('N1', 'N2') for i_ in F[m_]['reg'][lv_]})
        if not chs_:
            continue
        anyc_ = True
        ok_, sg_ok_, ovl_ = [], [], {}
        for ch_ in chs_:
            s_, c_, pl_ = _nr_info(ch_)
            if fy_ is None or s_ is None or s_ > ly_ + NR_TOL or (c_ is not None and c_ < fy_ - NR_TOL):
                continue
            sgm_ = any(a_ and any(a_ in p_ for p_ in pls_) for a_, _ in pl_)
            sdm_ = any(b_ and any(b_ in p_ for p_ in pls_) for _, b_ in pl_)
            if pls_ and not (sgm_ or sdm_):
                continue
            ok_.append(ch_)
            ovl_[ch_] = min(ly_, c_ if c_ is not None else ly_) - max(fy_, s_)
            if sgm_:
                sg_ok_.append(ch_)
        pick_ = ok_[0] if len(ok_) == 1 else (sg_ok_[0] if len(sg_ok_) == 1 else None)
        if pick_ is None and len(ok_) > 1:
            pool_ = sg_ok_ or ok_
            best_ = max(ovl_[c_] for c_ in pool_)
            top_ = [c_ for c_ in pool_ if ovl_[c_] == best_]
            if len(top_) == 1:
                pick_ = top_[0]
        if pick_ is not None:
            NUMREG[g_], st_ = pick_, '결정'
            break
        st_ = '맞는 등록 2건 이상' if ok_ else '맞는 등록 없음'
        if ok_:
            break
    NUMREG_ST[g_] = st_ if (st_ == '결정' or anyc_) else '후보 없음'
_NR_TOP = {g_: Counter(v_ for b_ in bids_ for v_ in book_pubs[b_]).most_common(1)[0][0] for g_, bids_ in _NR_GB.items() if any(book_pubs[b_] for b_ in bids_)}
_NR_FB = defaultdict(list)
for bid_, ps_ in book_pubs.items():
    for v_ in ps_:
        _NR_FB[v_].append(bid_)
NR_HOW = Counter()
_NR_EG, _NR_EN = {}, {}
def _nr_gs(e):
    if e not in _NR_EG:
        _NR_EG[e] = Counter(g_ for m_ in set(ENT[e]) for b_ in _NR_FB.get(m_, ()) for g_ in book_regs[b_])
    return _NR_EG[e]
def _nr_names(e):
    if e not in _NR_EN:
        ms_ = set(ENT[e])
        ids_ = {i_ for m_ in ms_ if m_ in F for lv_ in ('N1', 'N2') for i_ in F[m_]['reg'][lv_]}
        ek_ = {k_ for m_ in ms_ for k_ in (n1(m_), n1(eff(m_)), n1(re.sub(r'\(.*?\)', '', m_))) if k_}
        _NR_EN[e] = {i_ for i_ in ids_ if '(' not in REC[i_]['BPLC_NM'] or biz_of(i_)[0] in ek_}
    return _NR_EN[e]
def _reg_own_num(e):
    ms_ = set(ENT[e])
    gs_ = set(_nr_gs(e))
    if not gs_:
        return None
    nm_ids_ = _nr_names(e)
    own_, det_, und_top_ = set(), False, False
    for g_ in gs_:
        if NUMREG_ST.get(g_) == '결정':
            det_ = True
            own_ |= {i_ for i_ in NR_CH[NUMREG[g_]] if i_ in nm_ids_}
        elif _NR_TOP.get(g_) in ms_:
            und_top_ = True
    if own_:
        return sorted(own_), '발행자번호'
    if und_top_ or not det_:
        return None
    return [], '발행자번호(사업장명이 표기와 다름)'
_REG_OWN = {}
_REG_NAME = {}
PERIOD_TOL = 1
CLOSED_STATUS = ('폐업', '취소', '말소', '직권', '제외')
def reg_period(i_):
    r_ = REC[i_]
    s_ = (r_.get('LCPMT_YMD') or '')[:4]
    c_ = (r_.get('CLSBIZ_YMD') or '')[:4] or (r_.get('LCPMT_RTRCN_YMD') or '')[:4]
    s_ = int(s_) if s_.isdigit() else None
    if c_.isdigit():
        return s_, int(c_)
    if (r_.get('SALS_STTS_NM') or '').startswith(CLOSED_STATUS):
        return s_, None
    return s_, 9999
def reg_own(e):
    if e in _REG_OWN:
        return _REG_OWN[e]
    idxs = sorted({i for m in ENT[e] for lv in ('N1', 'N2') for i in F[m]['reg'][lv]})
    _nr = _reg_own_num(e)
    if not E_PLACES[e]:
        own, how = [i for i in idxs if reg_fit(e, REC[i])[0]], '표기, 기간'
    else:
        own, how = [i for i in idxs if all(reg_fit(e, REC[i]))], '표기, 기간, 발행지'
    tels = {REC_TEL[i] for i in own if i in REC_TEL}
    br = [i for i in idxs if i not in own and reg_fit(e, REC[i])[0] and REC_TEL.get(i) in tels] if tels else []
    _byb = defaultdict(list)
    for i_ in own + br:
        _byb[biz_of(i_)[0]].append(i_)
    if len(_byb) >= 2:
        def _sc(k_):
            tot = 0
            for m_ in ENT_OF_FORMS.get(e, ()):
                mb_ = BRACKET.match(m_)
                ks_ = {n1(re.sub(r'\(.*?\)', '', m_)), n1(eff(m_))} | ({n1(mb_.group(1)), n1(mb_.group(2))} if mb_ else set())
                if k_ in ks_:
                    tot += forms.get(m_, 0)
            return tot
        keep_ = sorted(_byb, key=lambda k_: (-_sc(k_), min(REC[i_].get('LCPMT_YMD') or '99999999' for i_ in _byb[k_]), k_))[0]
        own = [i_ for i_ in own if biz_of(i_)[0] == keep_]
        br = [i_ for i_ in br if biz_of(i_)[0] == keep_]
    _REG_OWN[e] = (own + br, len(br), len(idxs), how)
    if _nr is not None:
        NR_HOW[_nr[1]] += 1
        _REG_NAME[e] = own + br
        _REG_OWN[e] = (list(_nr[0]), 0, len(idxs), _nr[1])
    else:
        NR_HOW['표기, 기간, 발행지'] += 1
    return _REG_OWN[e]
def reg_first(e):
    o_ = reg_own(e)
    ids_ = list(o_[0]) + (list(_REG_NAME.get(e, [])) if o_[3] == '발행자번호' else [])
    ds = sorted(REC[i]['LCPMT_YMD'] for i in ids_ if REC[i].get('LCPMT_YMD'))
    return ds[0] if ds else ''
SAME_RECORD_PAIRS = set()
_kown = {e_: list(reg_own(e_)[0]) for e_ in ENT}
_kby = defaultdict(set)
for e_, l_ in _kown.items():
    for i_ in l_:
        _kby[i_].add(e_)
_kek = {e_: {k_ for k_ in ({n1(m_) for m_ in ENT[e_]} | {n1(eff(m_)) for m_ in ENT[e_]}) if len(k_) >= 2} for e_ in ENT}
_kbk = {e_: sum(forms.get(m_, 0) for m_ in ENT[e_]) for e_ in ENT}
_SAME_RECORD = set()
for i_, es_ in sorted(_kby.items()):
    if len(es_) < 2:
        continue
    mm_ = re.match(r'^(.*?)\((.*)\)\s*$', REC[i_]['BPLC_NM'].strip())
    if not mm_:
        continue
    _N1_RAW[0] = True
    ok_, ik_ = n1(mm_.group(1)), n1(mm_.group(2))
    _N1_RAW[0] = False
    if not ok_ or not ik_:
        continue
    es_ = sorted(es_)
    for x_ in es_:
        for y_ in es_:
            if x_ < y_ and ((any(k_ in ok_ for k_ in _kek[x_]) and any(k_ in ik_ for k_ in _kek[y_])) or (any(k_ in ok_ for k_ in _kek[y_]) and any(k_ in ik_ for k_ in _kek[x_]))):
                SAME_RECORD_PAIRS.add((x_, y_))
                _SAME_RECORD.add(i_)
for i_, es_ in sorted(_kby.items()):
    if len(es_) < 2 or i_ in _SAME_RECORD:
        continue
    bk_ = _strip_company_words(biz_of(i_)[0])
    m_ = [e_ for e_ in es_ if bk_ and bk_ in {_strip_company_words(k_) for k_ in _kek[e_]}]
    keep_ = sorted(m_ or es_, key=lambda e_: (-_kbk[e_], e_))[0]
    for e_ in es_:
        if e_ != keep_:
            o_ = _REG_OWN[e_]
            _REG_OWN[e_] = ([j_ for j_ in o_[0] if j_ != i_],) + tuple(o_[1:])
OWNBIZ = {e: {biz_of(i) for i in reg_own(e)[0]} for e in ENT}
E_TEL_OWN = {e: {REC_TEL[i] for i in reg_own(e)[0] if i in REC_TEL} for e in ENT} if REC_TEL else {}
E_ADDR_OWN = {e: {REC_ADDR[i] for i in reg_own(e)[0] if i in REC_ADDR} for e in ENT}
EALL, EALL_TOT, NUMALL_PAIRS = {}, {}, 0
if allnum_p:
    ALLREG = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rd(allnum_p):
        v_ = ALLREG[r['normalized_name']][r['registrant']]
        v_[0] += int(r['books'] or 0)
        v_[1] += int(r['solo_books'] or 0)
    _tk = {}
    for k_, d_ in ALLREG.items():
        for g_, v_ in d_.items():
            if v_[1] > 0 and (g_ not in _tk or v_[1] > _tk[g_][0] or (v_[1] == _tk[g_][0] and k_ < _tk[g_][1])):
                _tk[g_] = (v_[1], k_)
    for e in ENT:
        c_ = defaultdict(lambda: [0, 0])
        for k in sorted({n1(m) for m in ENT[e]} | {n1(eff(m)) for m in ENT[e]}):
            for g_, (b_, s_) in ALLREG.get(k, {}).items():
                c_[g_][0] += b_
                c_[g_][1] += s_
        EALL[e] = dict(c_)
        EALL_TOT[e] = sum(v_[0] for v_ in c_.values())
    del ALLREG
_O_ON = os.environ.get('PUB_FIRST_PASS') != '1'
_O_ACT = [False]
NUM_SPAN = {}
if allnum_p:
    key_span = defaultdict(dict)
    for r in rd(allnum_p):
        if (r.get('first_year') or '').isdigit() and int(r['first_year']) > 0:
            key_span[r['normalized_name']][r['registrant']] = (int(r['first_year']), int(r.get('last_year') or r['first_year']))
    for e in ENT:
        d_ = {}
        for k in {n1(m) for m in ENT[e]} | {n1(eff(m)) for m in ENT[e]}:
            for g_, (f_, l_) in key_span.get(k, {}).items():
                o_ = d_.get(g_)
                d_[g_] = (min(f_, o_[0]), max(l_, o_[1])) if o_ else (f_, l_)
        NUM_SPAN[e] = d_
    del key_span
def merged_members(x):
    return SMEM[SETMAP[x]] if x in SETMAP and SMEM.get(SETMAP[x]) else [x]
OP_PERIOD = {}
def op_period(x):
    k_ = ('s', SETMAP[x]) if x in SETMAP and SMEM.get(SETMAP[x]) else ('e', x)
    if k_ in OP_PERIOD:
        return OP_PERIOD[k_]
    st_, en_, live_ = [], [], False
    for m_ in merged_members(x):
        for i_ in reg_own(m_)[0]:
            s_, c_ = reg_period(i_)
            if s_ is not None:
                st_.append(s_)
            if c_ == 9999:
                live_ = True
            elif c_ is not None:
                en_.append(c_)
        for a_, b_ in NUM_SPAN.get(m_, {}).values():
            st_.append(a_)
            en_.append(b_)
        for v_ in (ent_first_year(m_), ent_first_all(m_)):
            if v_:
                st_.append(v_)
        if ent_last_year(m_):
            en_.append(ent_last_year(m_))
    r_ = (min(st_ or en_), 9999 if live_ else max(en_ or st_)) if (st_ or en_) else None
    OP_PERIOD[k_] = r_
    return r_
def in_op_period(w_, y_):
    return not y_ or w_[0] - PERIOD_TOL <= y_ <= w_[1] + PERIOD_TOL
PAIR_OWNER = {}
def pair_num_owner(x, y, g):
    k_ = (x, y, g)
    if k_ not in PAIR_OWNER:
        o_ = None
        if NUMREG_ST.get(g) == '결정':
            ch_ = set(NR_CH[NUMREG[g]])
            hx_ = any(set(reg_own(m_)[0]) & ch_ for m_ in merged_members(x))
            hy_ = any(set(reg_own(m_)[0]) & ch_ for m_ in merged_members(y))
            o_ = x if hx_ and not hy_ else (y if hy_ and not hx_ else None)
        if o_ is None:
            ax_, ay_ = ERA[x].get(g, 0), ERA[y].get(g, 0)
            if ax_ == ay_:
                ax_, ay_ = (EALL.get(x) or {}).get(g, [0, 0])[0], (EALL.get(y) or {}).get(g, [0, 0])[0]
            o_ = x if ax_ >= ay_ else y
        PAIR_OWNER[k_] = o_
    return PAIR_OWNER[k_]
OP_BOOKS = {}
def books_in_op(e, g, solo_, w_):
    k_ = (e, g, solo_, w_)
    if k_ not in OP_BOOKS:
        OP_BOOKS[k_] = sum(1 for m_ in ENT[e] for b_ in _NR_FB.get(m_, ()) if g in book_regs[b_] and (not solo_ or len(book_pubs[b_]) == 1) and in_op_period(w_, BOOK_YR[b_]))
    return OP_BOOKS[k_]
def num_counts_in_op(x, y, g, n, sx, sy):
    o_ = pair_num_owner(x, y, g)
    w_ = op_period(o_)
    if not w_:
        return n, sx, sy
    v_ = (books_in_op(x, g, 0, w_), books_in_op(x, g, 1, w_), sy) if o_ == y else (n, sx, books_in_op(y, g, 1, w_))
    return v_
def num_books_in_op(x, y, g, bs_):
    o_ = pair_num_owner(x, y, g)
    w_ = op_period(o_)
    if not w_ or o_ == x:
        return bs_
    return {b_ for b_ in bs_ if in_op_period(w_, BOOK_YR[b_])}
def num_span_in_op(x, y, g):
    o_ = pair_num_owner(x, y, g)
    w_ = op_period(o_)
    z_ = y if o_ == x else x
    sp_ = NUM_SPAN.get(z_, {}).get(g)
    if w_ and sp_ and (sp_[1] < w_[0] - PERIOD_TOL or sp_[0] > w_[1] + PERIOD_TOL):
        return False
    return True
_O_DOM = ('978-89-', '979-11-')
NUM_OWNER = {}
def _own_ok(r, x, y):
    if not _O_ACT[0] or not str(r).startswith(_O_DOM) or r not in NUM_OWNER:
        return True
    return NUM_OWNER[r] in (SETMAP.get(x, x), SETMAP.get(y, y))
def e_co(e):
    c = Counter()
    for m in ENT[e]:
        for x, n in co[m].items():
            if x in ENT_OF:
                c[ENT_OF[x]] += n
    c.pop(e, None)
    return c
ECO = {e: e_co(e) for e in ENT}
BR_PAIRS = 0
for l in sorted(BR_ASSIGN):
    other_k = BR_ASSIGN[l][1]
    e = ENT_OF.get(l)
    if e is None:
        continue
    cands = sorted({ENT_OF[x] for x in N1_FORMS.get(other_k, set()) if x in ENT_OF}, key=lambda z: (-ent_books(z), z))
    o = cands[0] if cands else None
    if o and o != e:
        ECO[e][o] += forms[l]
        ECO[o][e] += forms[l]
        BR_PAIRS += 1
def e_reg_low(e):
    lows = [F[m]['reg_low'] for m in ENT[e] if F[m]['reg_low']]
    return min(lows, key=LEVELS.index) if lows else None
E_REG = {e: e_reg_low(e) for e in ENT}
def e_auth(e):
    best, hk = {}, defaultdict(bool)
    for m in ENT[e]:
        for lv in LEVELS:
            for i in F[m]['auth'][lv]:
                pref = i in F[m]['pref_auth'][lv]
                hk[i] = hk[i] or F[m]['hk'].get(i, False) or pref
                if i not in best or LEVELS.index(lv) < LEVELS.index(best[i][0]) or (lv == best[i][0] and pref and not best[i][1]):
                    best[i] = (lv, pref)
    return {i: (v[0], v[1], hk[i]) for i, v in best.items()}
EA = {e: e_auth(e) for e in ENT}
E_KEY = {e: n1(ENT[e][0]) for e in ENT}
big_keys = set()
for e in ENT:
    if (OWNBIZ[e] or any(v[0] in ('N1', 'N2') for v in EA[e].values())) and ent_books(e) >= P['base_name_min_books']:
        big_keys |= {n1(m) for m in ENT[e]}
def b_co(e):
    tot = sum(ECO[e].values())
    if tot < P['joint_partner_min_books']:
        return None
    top, n = ECO[e].most_common(1)[0]
    return top if n / tot >= P['joint_partner_min_share'] and ent_solo(e) < P['joint_partner_max_solo_share'] * tot else None
def b_name(e):
    for m in ENT[e]:
        k = n1(m)
        for t in BRANDTAIL:
            if k.endswith(t) and k[:-len(t)] in big_keys and len(k) > len(t) + 1:
                return k[:-len(t)]
    return None
BCO = {e: b_co(e) for e in ENT}
BNAME = {e: b_name(e) for e in ENT}

s4 = {}
equiv_of = defaultdict(set)
for a, b, c in equiv_pairs + [(x_, y_, '다른 문자로 된 표기의 대응') for x_, y_ in NAME_DEM_R33]:
    equiv_of[a].add(b)
    equiv_of[b].add(a)
def any_contains(name, words):
    return any(w in name for w in words)
def gov_name(t):
    if t in PLACE_FULL:
        return True
    m = re.match(r'^(.+?)(시|도)(청)?$', t)
    if m and m.group(1) in SIDO_SET:
        return True
    m = re.match(r'^(.+?)(시|군|구)(청)?$', t)
    return bool(m) and m.group(1) in SGG_SIDO
def is_gov(s):
    s = re.sub(r'\(.*?\)|[\[\]]', '', s).strip()
    return bool(s) and (gov_name(re.sub(r'\s+', '', s)) or gov_name(s.split(' ')[0]))
for e in ENT:
    ms = ENT[e]
    rep = ms[0]
    pub_auth_low = min((v[0] for v in EA[e].values()), key=LEVELS.index) if EA[e] else None
    nonpub = any(F[m]['nonpub'][lv] for m in ms for lv in ('N1', 'N2'))
    nospace = re.sub(r'\s+', '', rep)
    press = any((mode == 'contains' and w in nospace) or (mode == 'suffix' and nospace.endswith(w)) for w, mode in PRESS)
    if OWNBIZ[e]:
        s4[e] = S_PUB; rule = 'R4.1'; code = ''
    elif not E_HANGUL[e] and any(OWNBIZ.get(o) for o in equiv_of[e]):
        s4[e] = S_PUB; rule = 'R4.2'; code = '대응하는 한글 표기에 등록이 있음'
    elif pub_auth_low in ('N1', 'N2') and not OWNBIZ[e]:
        s4[e] = S_PUB; rule = 'R4.4'; code = '전거가 있고 등록이 없음'
    elif E_REG[e] in ('N3', 'N4'):
        sup = any(biz_of(i)[0] in {n1(n) for a in EA[e] for n in orgs[a]['alts']} for m in ms for i in F[m]['reg'][E_REG[e]])
        if sup:
            s4[e] = S_PUB; rule = 'R4.5'; code = '정규화 결과가 같고 다른 근거도 있음'
        else:
            s4[e] = S_PUB if E_REG[e] == 'N4' else S_UNRES; rule = 'R4.5'; code = '정규화 결과만 일치'
    elif press:
        s4[e] = S_PUB; rule = 'R4.6'; code = ''
    elif is_gov(rep):
        s4[e] = S_ORG; rule = 'R4.6a'; code = '행정 단위의 이름'
    elif any_contains(nospace, INST) or any(nospace.endswith(w) and len(nospace) > len(w) for w in INST_SUFFIX):
        s4[e] = S_ORG; rule = 'R4.6'; code = '기관 낱말이 있는 이름'
    elif nonpub and not EA[e]:
        s4[e] = S_ORG; rule = 'R4.7'; code = '출판기관이 아닌 단체의 전거와 일치'
    elif sum(in_resp[m] for m in ms) >= P['author_publisher_min_share'] * ent_books(e) and not EA[e]:
        s4[e] = S_SELF; rule = 'R4.8'; code = '저자 겸 발행'
    elif pub_auth_low:
        s4[e] = S_PUB; rule = 'R4.4'; code = '전거가 있고 등록이 없음'
    else:
        s4[e] = S_UNRES; rule = 'R4.10'; code = '유형 미정'
    S4RULE[e] = rule
    S4CODE[e] = code
    for m in ms:
        add_code(m, code, rule)
        if m.strip() in PLATFORM:
            add_code(m, '유통 플랫폼의 이름', 'R4.9')

auth_n1_forms = defaultdict(set)
for l in FORMS:
    for i in F[l]['auth']['N1']:
        auth_n1_forms[i].add(l)
s5 = {}
for e in sorted(ENT):
    ms = ENT[e]
    keys_e = set().union(*[LAD[m]['N4'] for m in ms])
    cand = dict(EA[e])
    ecodes, rule_list = [], []
    for i in sorted(cand):
        mm = SUBUNIT.match(orgs[i]['pref'])
        if mm and n1(mm.group(1)) in keys_e:
            del cand[i]
            ecodes.append('하위 부서의 전거 제외'); rule_list.append('R5.1')
    if s3[e] != 'foreign':
        for i in sorted(cand):
            lv, pref, hk = cand[i]
            o = orgs[i]
            if not pref and (any(KANA.search(n) for n in o['alts']) or loc_foreign(o['loc']) or (HAN.search(o['pref']) and not HANGUL.search(o['pref']))):
                del cand[i]
                ecodes.append('국외 단체로 볼 수 있는 전거 제외'); rule_list.append('R5.2')
    if E_HANGUL[e]:
        for i in sorted(cand):
            lv, pref, hk = cand[i]
            pk = n1(orgs[i]['pref'])
            pref_in = len(re.findall('[가-힣]', pk)) >= 2 and any(HANGUL.search(k) and pk in k for k in keys_e)
            if not pref and not hk and not pref_in:
                del cand[i]
                ecodes.append('한글 이름으로 일치하지 않은 전거 제외'); rule_list.append('R5.2')
    cand = {i: (v[0], v[1]) for i, v in cand.items()}
    result = dict(ids=[], status=None, pref=False)
    if cand:
        low = min((v[0] for v in cand.values()), key=LEVELS.index)
        if any(v[0] != low for v in cand.values()):
            ecodes.append('앞 단계의 정규화에서 일치한 전거만 사용'); rule_list.append('R5.3')
        cand = {i: v for i, v in cand.items() if v[0] == low}
        supported = low in ('N1', 'N2')
        if not supported:
            rnames = {biz_of(idx)[0] for idx in reg_own(e)[0]}
            sr = ent_regs_solo(e)
            for i in cand:
                if {n1(n) for n in orgs[i]['alts']} & rnames:
                    supported = True
                for f2 in auth_n1_forms[i]:
                    if any(n >= P['number_user_min_books'] and r in regs_all[f2] for r, n in sr.items()):
                        supported = True
            ecodes.append('정규화 결과가 같고 다른 근거도 있음' if supported else '정규화 결과만 일치'); rule_list.append('R5.3')
        ids = sorted(cand)
        prefs = [i for i in ids if cand[i][1]]
        single = ids[0] if len(ids) == 1 else (prefs[0] if len(prefs) == 1 else None)
        if single and len(ids) > 1:
            ecodes.append('대표 이름이 일치한 전거를 선택'); rule_list.append('R5.5')
        if single:
            i = single
            if not cand[i][1]:
                result = dict(ids=[i], status=V_CAND, pref=False); ecodes.append('전거의 별칭과 일치'); rule_list.append('R5.5')
            elif not supported:
                result = dict(ids=[i], status=V_CAND if low == 'N4' else V_HOLD, pref=True); rule_list.append('R5.4')
            else:
                active = defaultdict(set)
                for m in ms:
                    for idx in F[m]['reg']['N1']:
                        r = REC[idx]
                        if r['SALS_STTS_NM'].startswith('영업'):
                            active[biz_of(idx)].add(SIDO.get(r['SIDO'], r['SIDO']))
                sidos = set().union(*active.values()) if active else set()
                tp = place_token(ent_top_place(e))
                at = loc_token(orgs[i]['loc'])
                if len(active) >= 2 and len(sidos) >= 2 and at and tp and not compat(at, tp):
                    result = dict(ids=[i], status=V_CAND, pref=True); ecodes.append('이름이 같은 등록이 여러 시도에 있고 전거의 소재지가 발행지와 다름'); rule_list.append('R5.4a')
                else:
                    result = dict(ids=[i], status=V_AUTO, pref=True); rule_list.append('R5.4')
        else:
            pool = prefs or ids
            toks = {i: loc_token(orgs[i]['loc']) for i in pool}
            nz = [t for t in toks.values() if t]
            distinct = any(not compat(a, b) and a != b for x, a in enumerate(nz) for b in nz[x + 1:])
            groups = defaultdict(set)
            for m in ms:
                for lv in LEVELS:
                    for idx in F[m]['reg'][lv]:
                        r = REC[idx]
                        groups[biz_of(idx)] |= {SIDO.get(r['SIDO'], r['SIDO']), re.sub(r'(시|군|구)$', '', (r['SGG'] or ' ').split(' ')[0])}
            def covers(g):
                return all(t in g for t in nz)
            if not distinct:
                ecodes.append('전거가 중복된 것으로 볼 수 있음'); rule_list.append('R5.6')
            elif any(covers(g) for g in groups.values()):
                ecodes.append('전거가 소재지 이전으로 중복된 것으로 볼 수 있음'); rule_list.append('R5.7')
            else:
                ecodes.append('이름이 같고 소재지가 다른 전거 2개 이상'); rule_list.append('R5.8')
            tp = place_token(ent_top_place(e))
            near = [i for i in pool if toks[i] and tp and compat(toks[i], tp)]
            if len(near) == 1:
                result = dict(ids=near, status=V_CAND, pref=bool(prefs))
            else:
                result = dict(ids=pool, status=V_HOLD, pref=bool(prefs))
            rule_list.append('R5.8')
    else:
        anyreg = any(F[m]['reg'][lv] for m in ms for lv in LEVELS)
        ownreg = bool(OWNBIZ[e])
        if s4[e] == S_ORG:
            np_ids = sorted(set().union(*[set(F[m]['nonpub']['N1']) for m in ms]))
            result = dict(ids=np_ids[:1] if len(np_ids) == 1 else [], status=V_CAND if len(np_ids) == 1 else (V_CAND if anyreg else V_HOLD), pref=False)
        elif ownreg:
            result = dict(ids=[], status=V_CAND, pref=False); ecodes.append('전거가 없고 등록이 있음'); rule_list.append('R5.9')
        else:
            result = dict(ids=[], status=V_HOLD, pref=False); ecodes.append('전거와 등록이 모두 없음'); rule_list.append('R5.10')
    if len(result['ids']) == 1:
        result = dict(ids=result['ids'], status='부여', pref=result['pref'], reason='')
    else:
        result = dict(ids=[], status='없음', pref=False,
                      reason=('전거 후보 2개 이상' if len(result['ids']) > 1 else ('전거 없음, 개체의 등록 있음' if OWNBIZ[e] else ('전거 없음, 등록 없음' if not any(F[m]['reg'][lv] for m in ms for lv in LEVELS) else '전거 없음, 이름만 같은 등록 있음'))))
    s5[e] = result
    for m in ms:
        for c, r in zip(ecodes, rule_list):
            add_code(m, c, r)
        for r in rule_list:
            add_code(m, '', r)

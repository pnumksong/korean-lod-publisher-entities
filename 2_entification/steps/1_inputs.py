# 입력
books = rd(booktsv)
ROLE = re.compile(r'(지은이|글쓴이|그린이|옮긴이|엮은이|글·그림|글\.그림|글그림|저자|작가|원작|일러스트|각본|각색|소설|그림|글|지음|저|엮음|편저|공저|편|역|외)\s*[:：]?')
def resp_names(resp):
    s = re.sub(r'\[.*?\]|\(.*?\)', ' ', resp)
    s = ROLE.sub(' ', s)
    return {t for t in re.split(r'[,;/\s]+', s) if (HANGUL.search(t) and P['author_min_length_hangul'] <= len(t) <= P['author_max_length_hangul']) or (LATIN.search(t) and len(t) >= P['author_min_length_latin'])}
BOOK = {}
book_pubs = {}
book_regs = {}
BOOK_PL, BOOK_RESP, BOOK_RN, BOOK_YR = {}, {}, {}, {}
for b in sorted(books, key=lambda b: b['id']):
    ps = [v for v in b['publisher'].split(' | ') if v]
    book_pubs[b['id']] = ps
    BOOK[b['id']] = b
    rs = sorted({registrant(x.strip()) for x in b['isbn'].split(' | ') if x.strip()} - {None})
    book_regs[b['id']] = rs
    BOOK_PL[b['id']] = re.sub(r'[\[\]\s]', '', b['publicationPlace'].split(' | ')[0]) if b['publicationPlace'] else ''
    BOOK_RESP[b['id']] = b['label'].split(' / ', 1)[1] if ' / ' in b['label'] else ''
    BOOK_RN[b['id']] = resp_names(BOOK_RESP[b['id']])
    yr = b.get('issuedYear', '')[:4]
    BOOK_YR[b['id']] = int(yr) if yr.isdigit() else 0
def accumulate():
    global forms, places, co, solo, regs_all, regs_solo, in_resp, authors, isbn_n, first_year, last_year, year_cnt
    forms = Counter()
    places = defaultdict(Counter)
    co = defaultdict(Counter)
    solo = Counter()
    regs_all = defaultdict(Counter)
    regs_solo = defaultdict(Counter)
    in_resp = Counter()
    authors = defaultdict(set)
    isbn_n = Counter()
    first_year = {}
    last_year = {}
    year_cnt = defaultdict(Counter)
    for bid in sorted(book_pubs):
        ps, rs, pl, resp, rn, yr = book_pubs[bid], book_regs[bid], BOOK_PL[bid], BOOK_RESP[bid], BOOK_RN[bid], BOOK_YR[bid]
        for v in ps:
            authors[v] |= rn
            forms[v] += 1
            if rs:
                isbn_n[v] += 1
            if yr and (v not in first_year or yr < first_year[v]):
                first_year[v] = yr
            if yr and yr > last_year.get(v, 0):
                last_year[v] = yr
            if yr:
                year_cnt[v][yr] += 1
            if pl:
                places[v][pl] += 1
            for r in rs:
                regs_all[v][r] += 1
                if len(ps) == 1:
                    regs_solo[v][r] += 1
            core = re.sub(r'\(.*?\)|\[|\]', '', v).strip()
            if len(core) >= 2 and core in resp:
                in_resp[v] += 1
            for c in ps:
                if c != v:
                    co[v][c] += 1
        if len(ps) == 1:
            solo[ps[0]] += 1
accumulate()
VALUE_COUNT = Counter(forms)
VALUE_PUBS = {k: list(v) for k, v in book_pubs.items()}
FORMS = sorted(forms)
def core_generic(k):
    for g in GENERIC:
        if k.endswith(g) and len(k) - len(g) >= 2:
            return k[:-len(g)]
    return k
def translit_part(a, b):
    p = 0
    while p < min(len(a), len(b)) and a[p] == b[p]:
        p += 1
    head = a[:p]
    ra, rb = a[p:], b[p:]
    latin_only = lambda s: bool(s) and re.fullmatch(r'[A-Za-z0-9]+', s) is not None
    if len(head) >= 2 and re.fullmatch('[가-힣]+', head) is not None and (latin_only(ra) or latin_only(rb)):
        return True
    q = 0
    while q < min(len(a), len(b)) and a[-1 - q] == b[-1 - q]:
        q += 1
    tail = a[len(a) - q:]
    la, lb = a[:len(a) - q], b[:len(b) - q]
    if latin_only(lb):
        la, lb = lb, la
    return (len(tail) >= 2 and re.fullmatch('[가-힣]+', tail) is not None and latin_only(la)
            and len(la) <= 4 and re.fullmatch('[가-힣]+', lb or '') is not None and len(lb) <= 2 * len(la))
def bracket_same(a, b):
    return bool(a) and bool(b) and (a == b or core_generic(a) == core_generic(b) or bool(tail3(a) & tail3(b))
                                    or bool({core_generic(x) for x in tail3(a)} & {core_generic(x) for x in tail3(b)})
                                    or bool(HANGUL.search(a)) != bool(HANGUL.search(b)) or translit_part(a, b))
BRACKET_REL_FORM = set()
for l in FORMS:
    m = BRACKET.match(eff(l))
    if m and not bracket_same(n1(m.group(1)), n1(m.group(2))):
        BRACKET_REL_FORM.add(l)
def match_ladder(l):
    if l in BRACKET_REL_FORM:
        lad = ladder(BRACKET.match(l).group(1))
        return {lv: ks | {n1(l)} for lv, ks in lad.items()}
    return ladder(l)
LAD = {l: match_ladder(l) for l in FORMS}

orgs = {}
for r in rd(orgtsv):
    names = [n for c in ('prefLabel', 'altLabel', 'foaf_name', 'rdfs_label') for n in (r[c].split(' | ') if r[c] else [])]
    types = {re.sub(r'[\s.]', '', t) for t in r['dctype'].split(' | ') if t}
    orgs[r['id']] = dict(pref=(r['prefLabel'].split(' | ')[0] if r['prefLabel'] else ''), alts=names, loc=r['location'].split(' | ')[0] if r['location'] else '', pub=bool(types & PUBTYPE))
AIDX = {lv: defaultdict(set) for lv in LEVELS}
APREF = {}
for i in sorted(orgs):
    o = orgs[i]
    APREF[i] = ladder(o['pref']) if o['pref'] else {lv: set() for lv in LEVELS}
    for n in o['alts']:
        lad = ladder(n)
        for lv in LEVELS:
            for k in lad[lv]:
                AIDX[lv][k].add(i)
REC = []
RIDX = {lv: defaultdict(set) for lv in LEVELS}
with gzip.open(snap, 'rt', encoding='utf-8', newline='') as fh:
    for r in csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE):
        r = {k: (v or '') for k, v in r.items()}
        idx = len(REC)
        REC.append(r)
        _N1_RAW[0] = True
        lad = ladder(r['BPLC_NM'])
        _N1_RAW[0] = False
        for lv in LEVELS:
            for k in lad[lv]:
                RIDX[lv][k].add(idx)
def biz_of(idx):
    r = REC[idx]
    _N1_RAW[0] = True
    k_ = n1(re.sub(r'\(.*?\)', '', r['BPLC_NM'])) or n1(r['BPLC_NM'])
    _N1_RAW[0] = False
    return (k_, r['LCPMT_YMD'])
FIRST_PASS = os.environ.get('PUB_FIRST_PASS') == '1'
if not FIRST_PASS:
    import subprocess as _sp
    _first_pass_dir = os.path.join(OUT, 'first_pass')
    _args = list(sys.argv)
    _args[6] = _first_pass_dir
    _sp.run([sys.executable, '-I', '-B', '-X', 'utf8'] + _args, env=dict(os.environ, PUB_FIRST_PASS='1'), check=True, stdout=_sp.DEVNULL)
    _FIRST_PASS_FORMS = os.path.join(_first_pass_dir, 'forms.tsv')
FIRST_PASS_KEYS = {}
if not FIRST_PASS:
    import itertools as _it
    _RD = {'A': ['에이'], 'B': ['비'], 'C': ['씨'], 'D': ['디'], 'E': ['이'], 'F': ['에프'], 'G': ['지', '쥐'], 'H': ['에이치'], 'I': ['아이'], 'J': ['제이'], 'K': ['케이'], 'L': ['엘'], 'M': ['엠'], 'N': ['엔'], 'O': ['오'],
           'P': ['피'], 'Q': ['큐'], 'R': ['알', '아르'], 'S': ['에스'], 'T': ['티'], 'U': ['유'], 'V': ['브이'], 'W': ['더블유'], 'X': ['엑스'], 'Y': ['와이'], 'Z': ['지', '제트', '제드'], '&': ['앤', '엔', '앤드'], '＆': ['앤', '엔', '앤드']}
    _PAT = re.compile(r'(?<![A-Za-z])(?:[A-Z](?:\s*[&＆]\s*[A-Z])+|[A-Z]{2,4})(?![A-Za-z])')
    _base_e, _base_f, _base_id, _base_reg = {}, set(), {}, {}
    for r_ in csv.DictReader(open(_FIRST_PASS_FORMS, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r_['entity']:
            _base_e[r_['form']] = r_['entity']
            if '국외 발행처' in r_['reasons'].split(' ; '):
                _base_f.add(r_['entity'])
            for i_ in r_['identifier'].split():
                _base_id.setdefault(i_, set()).add(r_['entity'])
            for g_ in r_['official_reg_names'].split(' ; '):
                if g_:
                    _base_reg.setdefault(n1(re.sub(r'\(.*?\)', '', g_.split('|')[0])) or n1(g_.split('|')[0]), set()).add(r_['entity'])
    _fk = defaultdict(set)
    for l_ in FORMS:
        _fk[n1(l_)].add(l_)
    for l_ in sorted(FORMS):
        e0_ = _base_e.get(l_)
        if e0_ in _base_f:
            continue
        ms_ = list(_PAT.finditer(l_))
        if not ms_:
            continue
        opts_ = []
        for m_ in ms_:
            seg_ = [ch_ for ch_ in m_.group(0) if not ch_.isspace()]
            opts_.append([(''.join(a_ for a_, _ in t_), ''.join(b_ for _, b_ in t_)) for t_ in _it.product(*[[(r_, '&' if ch_ in '&＆' else r_) for r_ in _RD.get(ch_, [ch_])] for ch_ in seg_])])
        tried_ = 0
        hits_ = {}
        for combo_ in _it.product(*opts_):
            tried_ += 1
            if tried_ > 64:
                break
            t_, c_, pos_ = '', '', 0
            for m_, (rd_, cd_) in zip(ms_, combo_):
                t_ += l_[pos_:m_.start()] + rd_
                c_ += l_[pos_:m_.start()] + cd_
                pos_ = m_.end()
            t_ += l_[pos_:]
            c_ += l_[pos_:]
            k_ = n1(t_)
            if not keyok(k_) or k_ == n1(l_):
                continue
            tg_ = set()
            for f_ in _fk.get(k_, ()):
                if f_ != l_:
                    tg_.add(_base_e.get(f_, 'form:' + f_))
            for i_ in AIDX['N1'].get(k_, ()):
                if orgs[i_]['pub']:
                    tg_ |= _base_id.get(i_, {'name:' + k_})
            for i_ in RIDX['N1'].get(k_, ()):
                b_ = biz_of(i_)[0]
                tg_ |= _base_reg.get(b_, {'name:' + k_})
            if tg_:
                hits_[k_] = (t_, tg_, n1(c_))
        alltg_ = set()
        for t_, tg_, _c in hits_.values():
            alltg_ |= tg_
        alltg_.discard(e0_)
        if not hits_:
            continue
        _one = len(alltg_) == 1
        if not _one and alltg_:
            _canon = {cc_ for _t, _g, cc_ in hits_.values()}
            _perk = all(len({x_ for x_ in g_ if not str(x_).startswith(('name:', 'form:'))} - {e0_}) <= 1 for _t, g_, _c in hits_.values())
            _one = len(_canon) == 1 and _perk
        if _one:
            for k_ in hits_:
                for lv_ in ('N2', 'N3', 'N4'):
                    LAD[l_][lv_] = LAD[l_][lv_] | {k_}
                FIRST_PASS_KEYS.setdefault(l_, set()).add(k_)
REC_TEL = {}
TEL_ROWS = 0
REC_ADDR = {}
ADDR_BIZ = Counter()
def addr_key(a):
    a = re.sub(r'\s*\([^()]*\)\s*$', '', (a or '').strip())
    if ',' not in a:
        return ''
    head, detail = a.split(',', 1)
    detail = re.sub(r'\s+', '', detail)
    if not detail:
        return ''
    return re.sub(r'\s+', ' ', head.strip()) + ',' + detail
if tel_p:
    by_mng = {}
    by_mng_addr = {}
    with gzip.open(tel_p, 'rt', encoding='cp949', errors='replace', newline='') as fh:
        rdr = csv.reader(fh)
        hd = next(rdr)
        i_grp, i_mng, i_tel = hd.index('개방자치단체코드'), hd.index('관리번호'), hd.index('전화번호')
        i_addr = hd.index('도로명주소')
        for row in rdr:
            if len(row) > i_addr:
                ak = addr_key(row[i_addr])
                if ak:
                    by_mng_addr[(row[i_grp].strip(), row[i_mng].strip())] = ak
            if len(row) > max(i_grp, i_mng, i_tel):
                t = re.sub(r'[^0-9]', '', row[i_tel])
                if len(t) >= P['phone_min_digits'] and Counter(t).most_common(1)[0][1] / len(t) < P['phone_max_same_digit_share']:
                    by_mng[(row[i_grp].strip(), row[i_mng].strip())] = t
    tel_names = defaultdict(set)
    for idx, r in enumerate(REC):
        t = by_mng.get((r.get('OPN_ATMY_GRP_CD', ''), r.get('MNG_NO', '')))
        if t:
            tel_names[t].add(biz_of(idx)[0])
    for idx, r in enumerate(REC):
        t = by_mng.get((r.get('OPN_ATMY_GRP_CD', ''), r.get('MNG_NO', '')))
        if t and len(tel_names[t]) <= P['phone_max_businesses']:
            REC_TEL[idx] = t
    TEL_ROWS = len(REC_TEL)
    _an = defaultdict(set)
    for idx, r in enumerate(REC):
        ak = by_mng_addr.get((r.get('OPN_ATMY_GRP_CD', ''), r.get('MNG_NO', '')))
        if ak:
            REC_ADDR[idx] = ak
            _an[ak].add(biz_of(idx)[0])
    ADDR_BIZ = Counter({k: len(v) for k, v in _an.items()})
    del by_mng_addr, _an
SGG_SIDO = {}
for r in REC:
    if r['SGG']:
        SGG_SIDO.setdefault(re.sub(r'(시|군|구)$', '', r['SGG'].split(' ')[0]), SIDO.get(r['SIDO'], r['SIDO']))
def place_token(w):
    w = re.sub(r'\(.*?\)|[\[\]]', '', w)
    w = SIDO.get(w, w)
    return re.sub(r'(특별시|광역시|특별자치시|특별자치도|시|군|구)$', '', w)
def loc_token(loc):
    ws = [t for t in (place_token(w) for w in loc.split() if w) if t]
    return ws[-1] if ws else ''
def loc_foreign(loc):
    t = loc_token(loc)
    return bool(t) and t not in SIDO_SET and t not in SGG_SIDO
def compat(a, b):
    return bool(a) and bool(b) and (a == b or SGG_SIDO.get(b) == a or SGG_SIDO.get(a) == b)
_CJ_SYM = re.compile('[&＆·ㆍ・.\\-‐–]')
_CJ_WORD = re.compile('(앤드|앤|and)')
def cj_keys(s_):
    out_ = set()
    for k_ in tail3(n1(s_)) | {n1(s_)}:
        t_ = _CJ_SYM.sub('&', k_)
        t_ = _CJ_WORD.sub('&', t_)
        ps_ = [p_ for p_ in t_.split('&') if p_]
        if len(ps_) < 2:
            continue
        if not _CJ_WORD.search(k_):
            ps_ = sorted(ps_)
        out_.add('&'.join(ps_))
    return out_
CJ_A = defaultdict(set)
CJ_R = defaultdict(set)
for i_ in sorted(orgs):
    if not orgs[i_]['pub']:
        continue
    for n_ in orgs[i_]['alts']:
        for k_ in cj_keys(n_):
            CJ_A[k_].add(i_)
_N1_RAW[0] = True
for idx_, r_ in enumerate(REC):
    for k_ in cj_keys(r_['BPLC_NM']):
        CJ_R[k_].add(idx_)
_N1_RAW[0] = False
def cj_match(s_):
    ks_ = cj_keys(s_)
    return set().union(*[CJ_A.get(k_, set()) for k_ in ks_]) if ks_ else set(), set().union(*[CJ_R.get(k_, set()) for k_ in ks_]) if ks_ else set()
F = {}
def feat(l):
    lad = LAD[l]
    f = dict(reg={}, auth={}, pref_auth={}, nonpub={})
    seen_r, seen_a = set(), set()
    for lv in LEVELS:
        rs = set().union(*[RIDX[lv].get(k, set()) for k in lad[lv]]) if lad[lv] else set()
        f['reg'][lv] = sorted(rs - seen_r)
        seen_r |= rs
        ids = set().union(*[AIDX[lv].get(k, set()) for k in lad[lv]]) if lad[lv] else set()
        new = sorted(ids - seen_a)
        seen_a |= ids
        f['auth'][lv] = [i for i in new if orgs[i]['pub']]
        f['nonpub'][lv] = [i for i in new if not orgs[i]['pub']]
        cjk = bool(HAN.search(l) or KANA.search(l)) and not HANGUL.search(l)
        f['pref_auth'][lv] = [i for i in f['auth'][lv] if any(APREF[i][L] & lad[L] for L in LEVELS)
                              or (cjk and HANGUL.search(orgs[i]['pref']) and any(i in AIDX['N1'].get(k, ()) for k in lad['N1']))]
        f.setdefault('hk', {})
        for i in f['auth'][lv]:
            f['hk'][i] = any(HANGUL.search(k) and i in AIDX[lv].get(k, ()) for k in lad[lv])
    _add = sorted(set().union(*[cj_match(p_)[1] for p_ in parts(eff(l))]) - set(f['reg']['N1']) - set(f['reg']['N2']))
    if _add:
        f['reg']['N2'] = sorted(set(f['reg']['N2']) | set(_add))
        for lv_ in ('N3', 'N4'):
            f['reg'][lv_] = [i_ for i_ in f['reg'][lv_] if i_ not in _add]
    f['reg_low'] = next((lv for lv in LEVELS if f['reg'][lv]), None)
    f['auth_low'] = next((lv for lv in LEVELS if f['auth'][lv]), None)
    f['strong'] = f['reg_low'] in ('N1', 'N2') or f['auth_low'] in ('N1', 'N2')
    f['hangul'] = bool(HANGUL.search(l))
    return f
for l in FORMS:
    F[l] = feat(l)
STRONG_KEYS = defaultdict(set)
for l in FORMS:
    if F[l]['strong']:
        for k in LAD[l]['N1']:
            STRONG_KEYS[k].add(l)
N1_FORMS = defaultdict(set)
for l in FORMS:
    N1_FORMS[n1(eff(l))].add(l)

codes = defaultdict(list)
rules_hit = defaultdict(list)
def add_code(l, code, rule):
    if code and code not in codes[l]:
        codes[l].append(code)
    if rule not in rules_hit[l]:
        rules_hit[l].append(rule)

# 다. 이형 표기 판정, 마. 관계 판정
pairs = defaultdict(set)
def addp(a, b, why):
    if a and b and a != b:
        pairs[tuple(sorted((a, b)))].add(why)
for e in sorted(ENT):
    for o, n in ECO[e].items():
        addp(e, o, '복수 발행처 기재')
def ent_by_key(k):
    cands = sorted({ENT_OF[l] for l in N1_FORMS.get(k, set()) if l in ENT_OF}, key=lambda e: (-ent_books(e), e))
    return cands[0] if cands else None
for l, outer, inner in bracket_rel:
    if l in BR_ASSIGN:
        addp(ENT_OF[l], ent_by_key(BR_ASSIGN[l][1]), '괄호로 병기')
    else:
        addp(ENT_OF[l], ent_by_key(n1(inner)), '괄호로 병기')
for l_, pk_ in BR_PARENT:
    e_, o_ = ENT_OF.get(l_), ent_by_key(pk_)
    if e_ and o_ and e_ != o_:
        addp(e_, o_, '괄호로 병기')
        ECO[e_][o_] += forms[l_]
        ECO[o_][e_] += forms[l_]
for e in sorted(ENT):
    if BNAME[e]:
        addp(e, ent_by_key(BNAME[e]), '다른 쪽 이름에 브랜드 낱말을 추가한 이름')
for e in sorted(ENT):
    for i, v in sorted(EA[e].items()):
        lv, pref = v[0], v[1]
        if not pref:
            owners = sorted({ENT_OF[f2] for f2 in auth_n1_forms[i] if f2 in ENT_OF and any(i in F[f2]['pref_auth'][lv2] for lv2 in LEVELS)} - {e})
            for o in owners[:P['alias_max_candidates']]:
                addp(e, o, '다른 쪽 전거의 별칭과 일치')
for l in FORMS:
    kind, ps = s1[l]
    if kind in ('여러 발행처를 나열한 값', '띄어쓰기로 구분한 값'):
        es = [ent_by_key(n1(p)) for p in ps]
        if all(es):
            for i in range(len(es)):
                for j in range(i + 1, len(es)):
                    addp(es[i], es[j], '문장부호로 병기' if kind == '여러 발행처를 나열한 값' else '띄어쓰기로 병기')
def contains_pref(a, b):
    ka = {k for k in tail3(E_KEY[a]) if len(re.findall('[가-힣]', k)) >= 2}
    return any(k in E_KEY[b] and k != E_KEY[b] for k in ka)
REG_MAIN = {}
for r in sorted(reg_owner):
    os_ = sorted(reg_owner[r].items(), key=lambda x: (-x[1], x[0]))
    n_1 = os_[0][1]
    n_2 = os_[1][1] if len(os_) > 1 else 0
    if n_1 >= P['number_user_min_books'] and n_1 >= P['number_main_user_min_ratio'] * max(n_2, 1):
        REG_MAIN[r] = os_[0][0]
PAIR_BOOKS = defaultdict(list)
for bid in sorted(book_pubs):
    es = sorted({ENT_OF[v] for v in book_pubs[bid] if v in ENT_OF})
    for i in range(len(es)):
        for j in range(i + 1, len(es)):
            PAIR_BOOKS[(es[i], es[j])].append(bid)
def owner_side(a, b):
    v = Counter()
    for bid in PAIR_BOOKS.get(tuple(sorted((a, b))), []):
        es = {ENT_OF[x] for x in book_pubs[bid] if x in ENT_OF}
        for r in book_regs[bid]:
            o = REG_MAIN.get(r)
            if o in (a, b):
                v[o] += 1
            elif o in es:
                v['third'] += 1
    if v['third'] and not v[a] and not v[b]:
        return 'third'
    if v[a] and not v[b]:
        return a
    if v[b] and not v[a]:
        return b
    return None
ERS = {e: ent_regs_solo(e) for e in ENT}
SP_N1 = {n1(x) for x in SELFPUB_PLATFORM}
def is_selfpub(e):
    return any(n1(m) in SP_N1 for m in ENT[e])
def is_org(e):
    return s4.get(e) in (S_ORG, S_SELF)
def is_excl(e):
    if S4RULE.get(e) == 'R4.6' and S4CODE.get(e) == '기관 낱말이 있는 이름':
        return any_contains(re.sub(r'\s+', '', ENT[e][0]), INST_NONPUB)
    return S4RULE.get(e) in ('R4.7', 'R4.6a')
INST_NONPUB = [r_[0] for r_ in D['non_publishing_institutions'] if r_ and r_[0]]
def translit_ent(a, b):
    return E_HANGUL[a] != E_HANGUL[b] or translit_part(E_KEY[a], E_KEY[b])
ERA = {e: ent_regs_all(e) for e in ENT}
def ent_isbn(e):
    return sum(isbn_n[m] for m in ENT[e])
def num_share(x, y, table=None):
    tot = ent_isbn(x)
    if not tot:
        return 0.0
    if table is None:
        return min(1.0, sum((v_[0] for r, v_ in ((r, num_counts_in_op(x, y, r, n, ERS[x].get(r, 0), ERS[y].get(r, 0))) for r, n in ERA[x].items()) if v_[2] >= P['number_user_min_books'] and v_[2] > v_[1] and num_span_in_op(x, y, r))) / tot)
    return min(1.0, sum(n for r, n in ERA[x].items() if table.get(r) == y) / tot)
def ent_first_year(e):
    ys = [first_year[m] for m in ENT[e] if m in first_year]
    return min(ys) if ys else 0
def ent_last_year(e):
    ys = [last_year[m] for m in ENT[e] if m in last_year]
    return max(ys) if ys else 0
def script_of(e):
    k = E_KEY[e]
    return 'H' if HANGUL.search(k) else ('C' if (HAN.search(k) or KANA.search(k)) else 'L')
NAMETAIL = [t for t in BRANDTAIL if t not in FORMTAIL]
_STEMTAIL = FORMTAIL
_STEMTAIL = [t_ for t_ in _STEMTAIL if t_ not in ('북스', 'books', 'book')]
def fstem(k):
    for _ in range(2):
        for t in _STEMTAIL:
            if k.endswith(t) and len(k) - len(t) >= 2:
                k = k[:-len(t)]
                break
    return k
E_STEM = {e: fstem(n1(eff(ENT[e][0]))) for e in ENT}
def same_stem(a, b):
    return bool(E_STEM[a]) and E_STEM[a] == E_STEM[b]
def name_parent(a, b):
    for x, y in ((a, b), (b, a)):
        sx = E_STEM[x]
        if len(sx) < 2 or not (OWNBIZ[x] or EA[x]) or ent_books(x) < P['base_name_min_books']:
            continue
        ky = n1(eff(ENT[y][0]))
        for c in (ky, E_STEM[y]):
            if c.startswith(sx) and c[len(sx):] in NAMETAIL:
                return x
    return None
E_TEL = E_TEL_OWN
if E_TEL:
    by_tel = defaultdict(set)
    for e in sorted(E_TEL):
        for t in E_TEL[e]:
            by_tel[t].add(e)
    for t in sorted(by_tel):
        es = sorted(by_tel[t])
        if 2 <= len(es) <= P['phone_max_candidates']:
            for i in range(len(es)):
                for j in range(i + 1, len(es)):
                    addp(es[i], es[j], '등록 전화번호 일치')
def series_name(t):
    t = re.sub(r'\s*[;=].*$', '', (t or '').strip())
    return re.sub(r'\s*\d+$', '', t).strip()
SERIES_USE = defaultdict(Counter)
for bid in sorted(VALUE_PUBS):
    vs_ = VALUE_PUBS[bid]
    if len(vs_) != 1 or vs_[0] not in ENT_OF:
        continue
    for t in (BOOK[bid].get('titleOfSeries') or '').split(' | '):
        sn = series_name(t)
        if sn:
            SERIES_USE[sn][ENT_OF[vs_[0]]] += 1
SERIES_STAT = Counter()
for sn in sorted(SERIES_USE):
    us = SERIES_USE[sn]
    SERIES_STAT['users_' + ('1' if len(us) == 1 else ('2' if len(us) == 2 else ('3-5' if len(us) <= 5 else '6+')))] += 1
    if len(us) != 1:
        continue
    u = next(iter(us))
    k = n1(sn)
    if not keyok(k):
        continue
    named = ent_by_key(k)
    if not named or named == u:
        continue
    if s3.get(u) == 'foreign' or s3.get(named) == 'foreign':
        SERIES_STAT['foreign_skipped'] += 1
        continue
    if OWNBIZ[named]:
        SERIES_STAT['named_has_reg_skipped'] += 1
        continue
    key = tuple(sorted((u, named)))
    if key not in pairs:
        SERIES_STAT['new_pairs'] += 1
    SERIES_STAT['pairs'] += 1
ADDR_PAIRS = 0
by_addr = defaultdict(set)
for e in sorted(E_ADDR_OWN):
    for ak in E_ADDR_OWN[e]:
        if ADDR_BIZ[ak] <= P['address_max_businesses']:
            by_addr[ak].add(e)
for ak in sorted(by_addr):
    es = sorted(by_addr[ak])
    if 2 <= len(es) <= P['phone_max_candidates']:
        for i in range(len(es)):
            for j in range(i + 1, len(es)):
                if tuple(sorted((es[i], es[j]))) not in pairs:
                    ADDR_PAIRS += 1
del by_addr
def name_near(a, b):
    ka, kb = E_STEM[a], E_STEM[b]
    p = 0
    while p < min(len(ka), len(kb)) and ka[p] == kb[p]:
        p += 1
    return p >= 2 or contains_pref(a, b) or contains_pref(b, a)
GROUPWORD = sorted((r[0] for r in load_dict('group_words')), key=len, reverse=True)
def group_suffix(a, b):
    for x_, y_ in ((a, b), (b, a)):
        for kx in E_NKEYS[x_]:
            if len(kx) >= 2 and any(ky == kx + g for ky in E_NKEYS[y_] for g in GROUPWORD):
                return True
    return False
def names_separate(a, b, sig=()):
    if '이전 단체와 이후 단체의 전거' in sig or (OWNBIZ[a] & OWNBIZ[b]):
        return False
    au_a = {i for i, v in EA[a].items() if v[0] in ('N1', 'N2')}
    au_b = {i for i, v in EA[b].items() if v[0] in ('N1', 'N2')}
    if au_a and au_b and not (au_a & au_b):
        return True
    return bool(OWNBIZ[a]) and bool(OWNBIZ[b])
def is_abbrev(a, b):
    ka, kb = fstem(E_KEY[a]), fstem(E_KEY[b])
    s, l = (ka, kb) if len(ka) <= len(kb) else (kb, ka)
    if len(s) < 2 or len(l) < len(s) + 2 or s[0] != l[0] or s in l:
        return False
    if not (HANGUL.search(s) and HANGUL.search(l)):
        return False
    it = iter(l)
    return all(ch in it for ch in s)
def year_overlap(a, b):
    return len(set(E_YEARS[a]) & set(E_YEARS[b]))
def year_overlap_ratio(a, b):
    return year_overlap(a, b) / max(1, min(len(E_YEARS[a]), len(E_YEARS[b])))
def sequential(a, b):
    fa, la, fb, lb = ent_first_year(a), ent_last_year(a), ent_first_year(b), ent_last_year(b)
    return bool(fa and fb) and ((fa < fb and la < lb) or (fb < fa and lb < la))
def kind_of(ch):
    own_, nbr_, nall_, how_ = reg_own(ch)
    if not nall_:
        return '브랜드 → 모출판사', '등록 상태=없음'
    fit = [REC[i] for i in own_]
    if not fit:
        return '브랜드 → 모출판사', '등록 상태=맞는 등록 없음;이름이 같은 등록 수=%d;등록 결정 기준=%s' % (nall_, how_)
    ys_ = sorted(int(r['LCPMT_YMD'][:4]) for r in fit if (r.get('LCPMT_YMD') or '')[:4].isdigit())
    y = ys_[0] if ys_ else 0
    before = sum(n for k, n in E_YEARS[ch].items() if k and k < y)
    after = sum(n for k, n in E_YEARS[ch].items() if k >= y)
    nbiz = len({(n1(re.sub(r'\(.*?\)', '', r['BPLC_NM'])) or n1(r['BPLC_NM']), r['LCPMT_YMD']) for r in fit})
    nplace = len({(r.get('SIDO') or '', r.get('SGG') or '') for r in fit})
    tail_ = '인허가 연도=%s;인허가 전 도서 수=%d;인허가 후 도서 수=%d;등록 수=%d;사업장 수=%d;소재지 수=%d;지점 등록 수=%d;이름이 같은 등록 수=%d;등록 결정 기준=%s' % (y or '', before, after, len(fit), nbiz, nplace, nbr_, nall_, how_)
    sw_ = ';전환 연도=%s;전환 전 도서 수=%d' % (y or '', before)
    if any(r['SALS_STTS_NM'].startswith('영업') for r in fit):
        return '계열 → 모출판사', '등록 상태=영업 중;' + tail_ + sw_
    ends = sorted((r.get('CLSBIZ_YMD') or '')[:4] for r in fit if (r.get('CLSBIZ_YMD') or '')[:4].isdigit())
    return '계열(영업 중단) → 모출판사', '등록 상태=영업 중단;폐업 연도=%s;' % (ends[-1] if ends else '') + tail_ + sw_
NUMALL_PAIRS = 0
ANY_REG_BOOKS = defaultdict(set)
for bid in sorted(book_pubs):
    for e in {ENT_OF[v] for v in book_pubs[bid] if v in ENT_OF}:
        for r in book_regs[bid]:
            ANY_REG_BOOKS[(e, r)].add(bid)
REG_ANY, ALL_ANY, ALL_OWN = defaultdict(set), defaultdict(set), defaultdict(set)
for e in sorted(ENT):
    for r in ERA[e]:
        REG_ANY[r].add(e)
    for g_, (b_, s_) in (EALL.get(e) or {}).items():
        if b_ > 0:
            ALL_ANY[g_].add(e)
        if s_ > 0:
            ALL_OWN[g_].add(e)
for r in sorted(reg_owner):
    for o in sorted(x for x, n in reg_owner[r].items() if n >= 1):
        for u in sorted(REG_ANY.get(r, ())):
            if u != o:
                addp(o, u, '발행자번호 공유(대상 도서)')
for g_ in sorted(ALL_OWN):
    for o in sorted(ALL_OWN[g_]):
        for u in sorted(ALL_ANY.get(g_, ())):
            if u != o:
                if tuple(sorted((o, u))) not in pairs:
                    NUMALL_PAIRS += 1
                addp(o, u, '발행자번호 공유(국가서지 LOD 도서 전체)')
EVB_CNT = {}
def ev_books(a, b, cof):
    bk, nall, evb = set(), 0, []
    for x, y in ((a, b), (b, a)):
        for r in ERA[x]:
            x_books_, x_solo_, y_solo_ = num_counts_in_op(x, y, r, ERA[x][r], ERS[x].get(r, 0), ERS[y].get(r, 0))
            if x_books_ and y_solo_ >= 1 and (y_solo_ > x_solo_) and _own_ok(r, x, y) and num_span_in_op(x, y, r):
                bk |= num_books_in_op(x, y, r, ANY_REG_BOOKS.get((x, r), set()))
                if '발행자번호 공유(대상 도서)' not in evb:
                    evb.append('발행자번호 공유(대상 도서)')
        ex_, ey_ = EALL.get(x) or {}, EALL.get(y) or {}
        q = sum((v_[0] for g_, v_ in ex_.items() if ey_.get(g_, [0, 0])[1] >= 1 and ey_.get(g_, [0, 0])[1] > v_[1] and _own_ok(g_, x, y) and num_span_in_op(x, y, g_)))
        if q:
            nall += q
            if '발행자번호 공유(국가서지 LOD 도서 전체)' not in evb:
                evb.append('발행자번호 공유(국가서지 LOD 도서 전체)')
    nnum_, nco_ = len(bk), 0
    if cof:
        cb_ = set(PAIR_BOOKS.get(tuple(sorted((a, b))), []))
        nco_ = len(cb_)
        bk |= cb_
        evb.append('복수 발행처 기재')
    EVB_CNT[tuple(sorted((a, b)))] = (nnum_, nall, nco_)
    return evb, max(len(bk), nall)
def numall_share(x, y):
    if not EALL or not EALL_TOT.get(x):
        return 0.0
    return sum((v_[0] for g_, v_ in EALL[x].items() if EALL[y].get(g_, [0, 0])[1] >= P['number_user_min_books'] and EALL[y].get(g_, [0, 0])[1] > v_[1] and num_span_in_op(x, y, g_))) / EALL_TOT[x]
SUCC = {}
SUCC_DIR = set()
if authlink_p:
    A2E = defaultdict(set)
    for e in ENT:
        for i_ in EA[e]:
            A2E[i_].add(e)
    for r in rd(authlink_p):
        if r['link'] in ('이전 단체', '이후 단체'):
            for x_ in sorted(A2E.get(r['subject'], ())):
                for y_ in sorted(A2E.get(r['object'], ())):
                    if x_ != y_:
                        SUCC[tuple(sorted((x_, y_)))] = r['link']
                        SUCC_DIR.add((x_, y_) if r['link'] == '이후 단체' else (y_, x_))
                        addp(x_, y_, '이전 단체와 이후 단체의 전거')
NOTE = {}
NOTE_STAT = dict(notes=0, parsed=0, pairs=0)
if note_p:
    NOTEWORD = {r[0]: r[1] for r in D['note_relation_words']}
    NOTE_PAT = re.compile(r'^(?P<x>.{1,60}?)[은는]\s+(?P<y>.{1,60}?)(?:의|이|가)\s+(?P<mid>.{0,60}?)(?P<t>' + '|'.join(re.escape(w) for w in sorted(NOTEWORD, key=len, reverse=True)) + ')')
    NOTE_PAT2 = re.compile(r'^(?P<x>.{1,60}?)[은는]\s+(?P<y>\S.{0,58}?)\s+(?P<mid>)(?P<t>' + '|'.join(re.escape(w) for w in sorted(NOTEWORD, key=len, reverse=True)) + ')')
    INNER_KEY = defaultdict(set)
    for l_ in ENT_OF:
        for m_ in re.finditer(r'\(([^()]+)\)', l_):
            k_ = n1(m_.group(1))
            if len(k_) >= 2:
                INNER_KEY[k_].add(ENT_OF[l_])
    def note_ent(name, short=False):
        name = re.sub(r'[<>《》〈〉]', '', name).strip()
        base = [name, re.sub(r'\(.*?\)', '', name)] + ([name.split(' ')[0]] if ' ' in name.strip() else [])
        base += [m_.group(1) for m_ in re.finditer(r'\(([^()]+)\)', name)]
        base += [re.sub(r'^(출판인쇄그룹|출판그룹)\s*', '', c) for c in list(base) if re.match(r'^(출판인쇄그룹|출판그룹)', c)]
        for c in base:
            k = n1(c)
            if len(k) >= 2 or (k and not HANGUL.search(k) and len(k) >= P['name_min_length_latin']) or (short and len(k) == 1):
                e = ent_by_key(k)
                if e:
                    return e
                if len(k) >= 2 and len(INNER_KEY.get(k, ())) == 1:
                    return next(iter(INNER_KEY[k]))
        return None
    import bisect
    _NKEYS = sorted({(k_, ENT_OF[l_]) for k_, ls_ in N1_FORMS.items() for l_ in ls_ if l_ in ENT_OF})
    _NK0 = [k_ for k_, _ in _NKEYS]
    NOTE_PICK = Counter()
    def note_par(name, bid, ch, e0):
        nm_ = re.sub(r'[<>《》〈〉]', '', name).strip()
        nm_ = re.sub(r'^(출판인쇄그룹|출판그룹)\s*', '', re.sub(r'\(.*?\)', '', nm_)).strip()
        k0 = n1(nm_)
        if len(k0) < 2:
            return e0
        i_ = bisect.bisect_left(_NK0, k0)
        cands = set()
        while i_ < len(_NKEYS) and _NKEYS[i_][0].startswith(k0):
            cands.add(_NKEYS[i_][1])
            i_ += 1
        cands.discard(ch)
        if e0:
            cands.add(e0)
        if len(cands) <= 1 or len(cands) > 30:
            return e0
        regs_ = [g_ for g_ in book_regs.get(bid, []) if g_]
        sc = {c_: sum(EALL.get(c_, {}).get(g_, [0, 0])[0] for g_ in regs_) for c_ in cands}
        best = max(sc.values()) if sc else 0
        if best > 0:
            top = sorted(c_ for c_ in cands if sc[c_] == best)
            if e0 in top or (e0 and sc.get(e0, 0) > 0):
                return e0
            if len(top) == 1:
                NOTE_PICK['번호'] += 1
                return top[0]
            return e0
        pl_ = BOOK_PL.get(bid, '')
        if pl_ and not (e0 and E_PLACES.get(e0, {}).get(pl_)):
            top = [c_ for c_ in cands if E_PLACES.get(c_, {}).get(pl_)]
            if len(top) == 1:
                NOTE_PICK['발행지'] += 1
                return top[0]
        return e0
    acc = defaultdict(lambda: [0, Counter()])
    for r in rd(note_p):
        if r['book'] not in BOOK:
            continue
        NOTE_STAT['notes'] += 1
        m = NOTE_PAT.match(r['note'].strip()) or NOTE_PAT2.match(r['note'].strip())
        if not m:
            continue
        NOTE_STAT['parsed'] += 1
        par0 = note_ent(m.group('y').strip())
        for x in re.split(r'[·ㆍ,/]', m.group('x')):
            ch = note_ent(x.strip(), short=bool(par0)) if x.strip() else None
            par = note_par(m.group('y').strip(), r['book'], ch, par0) if ch else par0
            if ch and par and ch != par:
                acc[(ch, par)][0] += 1
                acc[(ch, par)][1][NOTEWORD[m.group('t')]] += 1
    for (ch, par) in sorted(acc, key=lambda k: (-acc[k][0], k)):
        k = tuple(sorted((ch, par)))
        if k not in NOTE:
            NOTE[k] = (ch, par, sorted(acc[(ch, par)][1].items(), key=lambda x: (-x[1], x[0]))[0][0], acc[(ch, par)][0])
            addp(ch, par, '주기사항 기재')
    NOTE_STAT['pairs'] = len(NOTE)
ONECHAR_TAIL = {'사', '社'}
def onechar_keys(a, b):
    for x in sorted(E_NKEYS[a]):
        for y in sorted(E_NKEYS[b]):
            if len(x) == len(y) >= 2:
                d = [(i_, p, q) for i_, (p, q) in enumerate(zip(x, y)) if p != q]
                if len(d) == 1 and not HAN.search(d[0][1] + d[0][2]):
                    if d[0][0] == len(x) - 1 and ({d[0][1], d[0][2]} & ONECHAR_TAIL):
                        continue
                    return '%s/%s' % (x, y)
    return ''
def _sab(x):
    if x not in SETMAP:
        return ent_allbooks(x)
    return sum(ent_allbooks(m_) for m_ in SMEM[SETMAP[x]])
def kind_set(ch):
    ms_ = sorted(SMEM[SETMAP[ch]], key=lambda m_: (m_ != ch, -ent_books(m_), m_)) if ch in SETMAP else [ch]
    ks_ = [(m_, kind_of(m_)) for m_ in ms_]
    live = [t_ for t_ in ks_ if t_[1][0] == '계열 → 모출판사']
    if live:
        return live[0][1][0], live[0][1][1] + ('' if live[0][0] == ch else ';종류를 판정한 후보=' + live[0][0])
    stop = [t_ for t_ in ks_ if t_[1][0] != '브랜드 → 모출판사']
    if stop:
        return stop[0][1][0], stop[0][1][1] + ('' if stop[0][0] == ch else ';종류를 판정한 후보=' + stop[0][0])
    return ks_[0][1]
_FORM_COMPANY_WORDS = sorted(['출판회사', '출판사', '出版社', '출판부', '출판국', '출판', '사', '社', '출판문화사', '출판문화', '출판그룹', '미디어그룹'], key=len, reverse=True)
def core_name_key(nm):
    k = n1(re.sub(r'\(.*?\)', '', nm)) or n1(nm)
    for _ in range(2):
        for t in _FORM_COMPANY_WORDS:
            if k.endswith(t) and len(k) > len(t):
                k = k[:-len(t)]
                break
    return k
def _rawregs(e):
    out = defaultdict(list)
    for i in reg_own(e)[0]:
        out[biz_of(i)[0]].append(REC[i])
    return out
def _numshare(a, b):
    k_ = tuple(sorted((a, b)))
    had, old = k_ in EVB_CNT, EVB_CNT.get(k_)
    evb_, n_ = ev_books(a, b, False)
    if had:
        EVB_CNT[k_] = old
    else:
        EVB_CNT.pop(k_, None)
    return n_ if ('발행자번호 공유(대상 도서)' in evb_ or '발행자번호 공유(국가서지 LOD 도서 전체)' in evb_) else 0
_RD = {}
_SAME_REG_CACHE = {}
def _bizregs(e):
    out = defaultdict(lambda: [[], set()])
    for i in reg_own(e)[0]:
        b_ = biz_of(i)[0]
        out[b_][0].append(REC[i])
        if i in REC_TEL:
            out[b_][1].add(REC_TEL[i])
    return out
def same_registrant(a, b):
    k_ = tuple(sorted((a, b)))
    if k_ in _SAME_REG_CACHE:
        return _SAME_REG_CACHE[k_]
    A, B = _bizregs(a), _bizregs(b)
    if not A or not B:
        w_ = 'noreg'
    elif set(A) & set(B):
        w_ = 'biz'
    else:
        w_ = 'diff'
        da = {r.get('LCPMT_YMD') for v_ in A.values() for r in v_[0] if r.get('LCPMT_YMD')}
        db = {r.get('LCPMT_YMD') for v_ in B.values() for r in v_[0] if r.get('LCPMT_YMD')}
        if da & db:
            w_ = 'date'
        if w_ == 'diff':
            if any(core_name_key(x) == core_name_key(y) and (A[x][1] & B[y][1]) for x in A for y in B):
                w_ = 'tel'
        if w_ == 'diff':
            for x in sorted(A):
                for y in sorted(B):
                    if w_ == 'diff' and core_name_key(x) == core_name_key(y):
                        sa = {(r.get('SIDO'), r.get('SGG')) for r in A[x][0] if r.get('SGG')}
                        sb = {(r.get('SIDO'), r.get('SGG')) for r in B[y][0] if r.get('SGG')}
                        if (sa & sb) or _numshare(a, b) >= 5:
                            w_ = 'place_or_number'
    _SAME_REG_CACHE[k_] = w_
    return w_
_SBR = {}
def succ_branch():
    if not _SBR:
        so_, po_ = defaultdict(set), defaultdict(set)
        for p_, q_ in SUCC_DIR:
            so_[p_].add(q_)
            po_[q_].add(p_)
        for p_, q_ in sorted(SUCC_DIR):
            w_ = []
            if len(so_[p_]) >= 2:
                w_.append('이후 단체 2개 이상(%s)' % p_)
            if len(po_[q_]) >= 2:
                w_.append('이전 단체 2개 이상(%s)' % q_)
            if w_:
                _SBR[tuple(sorted((p_, q_)))] = (p_, q_, '; '.join(w_))
        _SBR['__done__'] = 1
    return _SBR
_GCP = {}
def _gcomp(e):
    if not _GCP:
        par_ = {}
        def f_(x):
            par_.setdefault(x, x)
            while par_[x] != x:
                par_[x] = par_[par_[x]]
                x = par_[x]
            return x
        for (x, y) in SUCC:
            if (x, y) in succ_branch():
                continue
            par_[f_(x)] = f_(y)
        ix_ = defaultdict(set)
        for e2 in ENT:
            for b_ in _bizregs(e2):
                ix_[('b', b_)].add(e2)
                if core_name_key(b_):
                    ix_[('k', core_name_key(b_))].add(e2)
        for key_, es_ in sorted(ix_.items()):
            es_ = sorted(es_)
            if len(es_) < 2:
                continue
            if len(es_) > 30:
                continue
            for i_ in range(len(es_)):
                for j_ in range(i_ + 1, len(es_)):
                    if f_(es_[i_]) != f_(es_[j_]) and same_registrant(es_[i_], es_[j_]) in ('biz', 'date', 'tel', 'place_or_number'):
                        par_[f_(es_[i_])] = f_(es_[j_])
        for x in list(par_):
            _GCP[x] = f_(x)
        _GCP['__done__'] = 1
    return _GCP.get(e, e)
def reg_diff(a, b):
    k_ = tuple(sorted((a, b)))
    if k_ in _RD:
        return _RD[k_]
    why_ = same_registrant(a, b)
    if why_ == 'diff':
        if _gcomp(a) == _gcomp(b):
            why_ = 'chain_grp'
    res = why_ == 'diff'
    if res:
        A, B = _rawregs(a), _rawregs(b)
    _RD[k_] = res
    return res
def registry_differs(a, b):
    return reg_diff(a, b)
SETMAP, SMEM = {}, defaultdict(list)
def _srf(x):
    if x not in SETMAP:
        return reg_first(x)
    v_ = [reg_first(m_) for m_ in SMEM[SETMAP[x]] if reg_first(m_)]
    return min(v_) if v_ else ''
def _sfa(x):
    if x not in SETMAP:
        return ent_first_all(x)
    v_ = [ent_first_all(m_) for m_ in SMEM[SETMAP[x]] if ent_first_all(m_)]
    return min(v_) if v_ else 0
def direction_of(a, b, cof, cr, own, nm_, nsa, nm_par, na, nb, ra, rb, fy):
    rda_, rdb_ = _srf(a), _srf(b)
    if rda_ and rdb_ and rda_ != rdb_:
        return (a if rda_ < rdb_ else b), '인허가일이 이른 쪽'
    if bool(rda_) != bool(rdb_):
        return (a if rda_ else b), '등록이 있는 쪽'
    fa_, fb_ = _sfa(a), _sfa(b)
    if fa_ and fb_ and fa_ != fb_:
        return (a if fa_ < fb_ else b), '첫 발행 연도가 이른 쪽'
    if na != nb:
        return (a if na > nb else b), '발행처 값이 많은 쪽'
    return min(a, b), '후보 번호가 앞선 쪽'
ALLBK_STR = {}
if allbk_p:
    for r_ in rd(allbk_p):
        if r_['books'].isdigit():
            ALLBK_STR[r_['publisher']] = int(r_['books'])
_ESTR = defaultdict(set)
for e_ in ENT:
    _ESTR[e_] |= set(ENT[e_])
for l_, ps_ in SPLIT_OF.items():
    for x_ in ps_:
        if x_ in ENT_OF:
            _ESTR[ENT_OF[x_]].add(l_)
_ALLBK = {}
ALLFY = {}
if allbk_p:
    for r_ in rd(allbk_p):
        if (r_.get('first_year') or '').isdigit():
            ALLFY[r_['publisher']] = int(r_['first_year'])
def ent_first_all(e):
    ys = [ALLFY[x_] for x_ in _ESTR[e] if x_ in ALLFY]
    y0 = ent_first_year(e)
    if y0:
        ys.append(y0)
    return min(ys) if ys else 0
def ent_allbooks(e):
    if e not in _ALLBK:
        n_ = sum(ALLBK_STR.get(x_, 0) for x_ in _ESTR[e]) if ALLBK_STR else 0
        _ALLBK[e] = max(n_, ent_books(e))
    return _ALLBK[e]
ALTMAT_ENT = {e_ for e_ in ENT if any_contains(re.sub(r'\s+', '', ENT[e_][0]), ALTMAT)}
_SAUTH = {e_: s5[e_]['ids'][0] for e_ in ENT if s5[e_]['status'] == '부여' and len(s5[e_]['ids']) == 1}
_byid = defaultdict(list)
for e_, i_ in sorted(_SAUTH.items()):
    _byid[i_].append(e_)
for i_, es_ in sorted(_byid.items()):
    for x_ in es_:
        for y_ in es_:
            if x_ < y_:
                addp(x_, y_, '전거 일치')
for e_, o_ in read_pairs:
    if registry_differs(*sorted((e_, o_))):
        addp(e_, o_, '한자 독음 일치')
for a_, b_, lv_, code_, g_ in same_cand:
    if g_ != 'diff' and registry_differs(*sorted((EID[find(a_)], EID[find(b_)]))):
        addp(EID[find(a_)], EID[find(b_)], '정규화 결과 일치')
def _link_weight(x):
    k_ = tuple(sorted((x[0], x[2])))
    t_ = EVB_CNT.get(k_, (0, 0, 0))
    return max(t_[0], t_[1]) + t_[2]
def cut_weak_links(rels_):
    SK_ = ('같은 개체 후보', '대등 표기 후보')
    lad_ = {frozenset((x[0], x[2])) for x in rels_ if x[1] == '다른 개체'}
    rows_ = [x for x in rels_ if x[1] in SK_ and x[0] in ENT and x[2] in ENT]
    drop_ = set()
    while True:
        adj = defaultdict(list)
        for x in rows_:
            if id(x) not in drop_:
                adj[x[0]].append(x)
                adj[x[2]].append(x)
        seen, found = set(), None
        for s0 in sorted(adj):
            if s0 in seen:
                continue
            comp, st = [], [s0]
            seen.add(s0)
            while st:
                v = st.pop()
                comp.append(v)
                for x in adj[v]:
                    w = x[2] if x[0] == v else x[0]
                    if w not in seen:
                        seen.add(w)
                        st.append(w)
            if len(comp) < 2:
                continue
            comp = sorted(comp)
            for i_ in range(len(comp)):
                for j_ in range(i_ + 1, len(comp)):
                    u, v = comp[i_], comp[j_]
                    if frozenset((u, v)) in lad_ or (reg_own(u)[0] and reg_own(v)[0] and reg_diff(u, v)):
                        found = (u, v, 'ladder' if frozenset((u, v)) in lad_ else 'reg')
                        break
                if found:
                    break
            if found:
                break
        if not found:
            break
        u, v, why_ = found
        prev = {u: None}
        q = [u]
        while q:
            z = q.pop(0)
            if z == v:
                break
            for x in adj[z]:
                w = x[2] if x[0] == z else x[0]
                if w not in prev:
                    prev[w] = (z, x)
                    q.append(w)
        path, z = [], v
        while prev.get(z):
            z0, x = prev[z]
            path.append(x)
            z = z0
        cand_ = path
        fb_ = ''
        prot_ = ('R3.1b', 'R2.4', 'R6.8c')
        cand_ = [x for x in path if x[5] not in prot_ or (x[5] == 'R6.8c' and tuple(sorted((x[0], x[2]))) in succ_branch())]
        if not cand_:
            cand_, fb_ = path, ';fallback'
        if fb_:
            nodes_ = {n for x in path for n in (x[0], x[2])} - {u, v}
            mids_ = sorted([n for n in nodes_ if not reg_own(n)[0]], key=lambda n: (ent_books(n), n))
            if mids_:
                z_ = mids_[0]
                for x in rows_:
                    if z_ in (x[0], x[2]):
                        drop_.add(id(x))
                continue
            fb_ = ';unsplit'
        worst = min(cand_, key=lambda x: (_link_weight(x), 0 if x[5] in ('R3.3a', 'R3.1b', 'R2.4') else 1, min(ent_books(x[0]), ent_books(x[2])), x[0], x[2]))
        drop_.add(id(worst))
    return [x for x in rels_ if id(x) not in drop_]
for x_, y_ in sorted(SAME_RECORD_PAIRS):
    addp(x_, y_, '등록 일치')
_GS = []
def _gsucc(a_, b_):
    if not _GS:
        _GS.append(set())
        if authlink_p:
            for r_ in rd(authlink_p):
                if r_['link'] in ('이전 단체', '이후 단체'):
                    _GS[0].add((r_['subject'], r_['object']))
                    _GS[0].add((r_['object'], r_['subject']))
    return any((x_, y_) in _GS[0] for x_ in s5[a_]['ids'] for y_ in s5[b_]['ids'])
for e_, o_ in XLANG_PAIRS:
    addp(e_, o_, '번역어 일치')
M_PAIRS = {}
NAME_LEVEL = {'N3': '끝에 있는 낱말을 제거하면 일치', 'N4': '문장부호까지 제거하면 일치'}
_mk = defaultdict(set)
for e_ in ENT:
    for i_ in s5[e_]['ids']:
        if i_ in orgs:
            for n_ in orgs[i_]['alts']:
                k_ = n1(n_)
                if keyok(k_):
                    _mk[k_].add(e_)
for k_, es_ in sorted(_mk.items()):
    if len(es_) < 2:
        continue
    if len(es_) > 5:
        continue
    for x_ in sorted(es_):
        for y_ in sorted(es_):
            if x_ < y_ and (x_, y_) not in M_PAIRS:
                M_PAIRS[(x_, y_)] = k_
for _PASS in (1, 2):
    NAME_DEM = []
    rels = []
    TRACE = {}
    for (a, b) in sorted(pairs):
        why = pairs[(a, b)]
        _differs = registry_differs(a, b)
        cof = ECO[a].get(b, 0)
        noted = (a, b) in NOTE
        if (a, b) in SAME_RECORD_PAIRS:
            TRACE[(a, b)] = '판정 있음'
            rels.append((a, '같은 개체 후보', b, V_CAND, '등록 일치', 'R6.8k', ','.join(sorted(why)), '등록 일치', cof, '근거=등록 일치'))
            continue
        if frozenset((a, b)) in READ_SET and not _differs:
            TRACE[(a, b)] = '검토 종료(한자 독음 일치)'
            continue
        sig = []
        if BCO[a] == b or BCO[b] == a:
            sig.append('한쪽이 대부분 다른 쪽과 함께 기재됨')
        if (BNAME[a] and ent_by_key(BNAME[a]) == b) or (BNAME[b] and ent_by_key(BNAME[b]) == a):
            sig.append('다른 쪽 이름에 브랜드 낱말을 추가한 이름')
        if '다른 쪽 전거의 별칭과 일치' in why:
            sig.append('다른 쪽 전거의 별칭과 일치')
        ra, rb = bool(E_REG[a]), bool(E_REG[b])
        if cof and ra != rb:
            sig.append('한쪽만 이름이 같은 등록이 있음')
        if contains_pref(a, b) or contains_pref(b, a):
            sig.append('한쪽 이름이 다른 쪽 이름 안에 있음')
        if '괄호로 병기' in why:
            sig.append('괄호로 병기')
        co_strong = bool(cof) and (cof >= P['strong_joint_min_books'] or cof / max(1, min(ent_books(a), ent_books(b))) >= P['strong_joint_min_share'])
        succ = (a, b) in SUCC
        if succ:
            sig.append('이전 단체와 이후 단체의 전거')
        sig_n = list(sig)
        own = owner_side(a, b) if cof else None
        if own and own != 'third':
            sig.append('한쪽이 발행자번호를 주로 사용함')
        na, nb = ent_books(a), ent_books(b)
        cr = {a: (cof / na if na else 0), b: (cof / nb if nb else 0)}
        ns = {a: num_share(a, b), b: num_share(b, a)}
        nm_ = {a: num_share(a, b, REG_MAIN), b: num_share(b, a, REG_MAIN)}
        nsa = {a: numall_share(a, b), b: numall_share(b, a)}
        ev = []
        evb_, nbk_ = ev_books(a, b, cof)
        if evb_ and nbk_ >= P['evidence_min_books']:
            ev += [c_ for c_ in ('복수 발행처 기재', '발행자번호 공유(대상 도서)', '발행자번호 공유(국가서지 LOD 도서 전체)') if c_ in evb_]
        if E_TEL_OWN and E_TEL_OWN[a] & E_TEL_OWN[b]:
            ev.append('등록 전화번호 일치')
        if why & {'괄호로 병기', '문장부호로 병기', '띄어쓰기로 병기'}:
            ev.insert(0, '병기')
        if _SAUTH.get(a) and _SAUTH.get(a) == _SAUTH.get(b) and (a, b) not in NOTE and not _differs:
            TRACE[(a, b)] = '판정 있음(R6.8g)'
            rels.append((a, '같은 개체 후보', b, V_CAND, '전거 일치', 'R6.8g', ','.join(sorted(why)), ','.join(sig), cof, '근거=' + '+'.join(ev)))
            continue
        if '번역어 일치' in why and ev and not _differs and (a, b) not in NOTE and not names_separate(a, b, sig):
            TRACE[(a, b)] = '판정 있음(R3.1c)'
            rels.append((a, '대등 표기 후보', b, V_CAND, '번역어가 일치하고 다른 근거도 있음', 'R3.1c', ','.join(sorted(why)), ','.join(sig), cof, '근거=' + '+'.join(ev)))
            continue
        if E_ADDR_OWN[a] & E_ADDR_OWN[b]:
            sig.append('등록 주소 일치')
        num_ev = '발행자번호 공유(대상 도서)' in ev or '발행자번호 공유(국가서지 LOD 도서 전체)' in ev
        nm_par = name_parent(a, b)
        if nm_par and ev:
            ev.append('이름의 포함 관계')
        whys, sigs = ','.join(sorted(why)), ','.join(sig + ev)
        fy = {a: ent_first_year(a), b: ent_first_year(b)}
        ly = {a: ent_last_year(a), b: ent_last_year(b)}
        years = '발행 연도=%s-%s/%s-%s' % (fy[a] or '', ly[a] or '', fy[b] or '', ly[b] or '')
        if noted:
            ch, par, nkind, nbooks = NOTE[(a, b)]
            nch = ent_books(ch)
            evn = ['주기사항 기재']
            if co_strong:
                evn.append('복수 발행처 기재')
            if max(num_share(a, b), num_share(b, a)) >= P['shared_number_min_share']:
                evn.append('발행자번호 공유(대상 도서)')
            if max(numall_share(a, b), numall_share(b, a)) >= P['shared_number_min_share']:
                evn.append('발행자번호 공유(국가서지 LOD 도서 전체)')
            if E_TEL_OWN and E_TEL_OWN[a] & E_TEL_OWN[b]:
                evn.append('등록 전화번호 일치')
            klabel, kdetail = kind_set(ch)
            detail = '근거=%s;방향 근거=주기사항 기재;하위 출판사의 발행처 값 수=%d;주기가 있는 도서 수=%d;주기의 관계 종류=%s;하위 출판사의 등록=%s;%s' % ('+'.join(evn), nch, nbooks, nkind, '있음' if OWNBIZ[ch] else '없음', kdetail)
            if _sab(ch) < P['relation_min_books']:
                rels.append((ch, '관계 판정 대상 밖', par, V_HOLD, '도서 수가 기준값보다 적음', 'R6.10', whys, ','.join(sig_n + evn), cof, detail))
            else:
                rels.append((ch, klabel, par, V_CAND, '주기사항 기재에 따른 관계', 'R6.11', whys, ','.join(sig_n + evn), cof, detail))
            continue
        org_pair = is_org(a) or is_org(b)
        variant_ev = [x for x in ev if not (org_pair and x in ('발행자번호 공유(대상 도서)', '발행자번호 공유(국가서지 LOD 도서 전체)'))]
        if variant_ev == ['이름의 포함 관계']:
            variant_ev = []
        variant_num_ev = num_ev and not org_pair
        variant_sigs = ','.join(sig + variant_ev)
        if '다른 쪽 전거의 별칭과 일치' in why and not cof and translit_ent(a, b) and not _differs:
            if any({x, y} == {a, b} for x, y, _ in equiv_pairs):
                TRACE[(a, b)] = '검토 종료(다른 문자로 된 표기)'
                continue
            rels.append((a, '대등 표기 후보', b, V_CAND, '전거의 별칭으로 대응하는 표기', 'R3.3a', whys, '다른 쪽 전거의 별칭과 일치', 0))
            continue
        if succ and (not _differs) and _gsucc(a, b):
            rels.append((a, '같은 개체 후보', b, V_CAND, '이전 단체와 이후 단체의 전거', 'R6.8c', whys, ','.join(sig_n), cof,
                         '근거=단체명 전거의 연결;발행 연도=%s-%s/%s-%s' % (ent_first_year(a) or '', ent_last_year(a) or '', ent_first_year(b) or '', ent_last_year(b) or '')))
            continue
        if variant_num_ev and group_suffix(a, b) and not _differs:
            rels.append((a, '같은 개체 후보', b, V_CAND, '그룹을 의미하는 낱말만 다른 이름', 'R6.8e', whys, variant_sigs, cof, '근거=' + '+'.join(variant_ev)))
            continue
        if variant_ev and same_stem(a, b) and not _differs:
            separate = names_separate(a, b, sig) and '등록 전화번호 일치' not in variant_ev
            if not separate:
                rels.append((a, '같은 개체 후보', b, V_CAND, '회사 형태의 낱말만 다른 이름', 'R6.8', whys, variant_sigs, cof, '근거=' + '+'.join(variant_ev)))
                continue
        if variant_ev and not _differs and is_abbrev(a, b) and not (names_separate(a, b, sig) and '등록 전화번호 일치' not in variant_ev):
            rels.append((a, '같은 개체 후보', b, V_CAND, '이름과 줄임말', 'R6.8d', whys, variant_sigs, cof, '근거=' + '+'.join(variant_ev)))
            continue
        if '발행자번호 공유(대상 도서)' in variant_ev and not noted and not _differs:
            oc_ = onechar_keys(a, b)
            if oc_:
                parent_e, _ = direction_of(a, b, cof, cr, own, nm_, nsa, nm_par, na, nb, ra, rb, fy)
                child_e = b if parent_e == a else a
                if not OWNBIZ[child_e]:
                    rels.append((a, '같은 개체 후보', b, V_CAND, '한 글자만 다른 이름', 'R6.8f', whys, variant_sigs, cof, '근거=%s;한 글자만 다른 이름=%s;하위 출판사=%s' % ('+'.join(variant_ev), oc_, child_e)))
                    continue
        if variant_num_ev and not cof and not _differs:
            if '발행자번호 공유(대상 도서)' in variant_ev and script_of(a) != script_of(b) and not names_separate(a, b, sig) and name_corr(a, b) != 'diff':
                if any({x, y} == {a, b} for x, y, _ in equiv_pairs):
                    TRACE[(a, b)] = '검토 종료(다른 문자로 된 표기)'
                    continue
                _nk = name_ok(a, b)
                if _nk:
                    rels.append((a, '대등 표기 후보', b, V_CAND, '다른 문자로 된 표기의 대응', 'R6.8a', whys, variant_sigs, cof, '근거=' + '+'.join(variant_ev) + ';이름 대조=' + _nk))
                    continue
                NAME_DEM.append((a, b, 'R6.8a'))
            if ('이름의 포함 관계' not in variant_ev and name_near(a, b) and min(na, nb) >= P['rename_min_books'] and sequential(a, b)
                    and year_overlap(a, b) <= P['rename_max_overlap_years']
                    and year_overlap_ratio(a, b) <= P['rename_max_overlap_share']):
                NAME_DEM.append((a, b, 'R6.8b'))
        if _O_ON and _PASS == 2:
            _O_ACT[0] = True
            evb2_, nbk2_ = ev_books(a, b, cof)
            _O_ACT[0] = False
            add_ = [c_ for c_ in ('복수 발행처 기재', '발행자번호 공유(대상 도서)', '발행자번호 공유(국가서지 LOD 도서 전체)') if c_ in evb2_] if evb2_ and nbk2_ >= P['evidence_min_books'] else []
            rest_ = [x_ for x_ in ev if x_ not in ('복수 발행처 기재', '발행자번호 공유(대상 도서)', '발행자번호 공유(국가서지 LOD 도서 전체)', '이름의 포함 관계')]
            ev = [x_ for x_ in rest_ if x_ == '병기'] + add_ + [x_ for x_ in rest_ if x_ != '병기']
            if nm_par and ev:
                ev.append('이름의 포함 관계')
            num_ev = '발행자번호 공유(대상 도서)' in ev or '발행자번호 공유(국가서지 LOD 도서 전체)' in ev
            sigs = ','.join(sig + ev)
        if not ev:
            TRACE[(a, b)] = '검토 종료(근거 없음)'
            continue
        if cof and (is_selfpub(a) != is_selfpub(b)):
            plat, oth = (a, b) if is_selfpub(a) else (b, a)
            rels.append((oth, '관계 후보에서 제외', plat, V_NONE, '자비 출판 플랫폼', 'R6.7', whys, '', cof, '사유=한쪽이 자비 출판 플랫폼 목록에 있고 함께 기재됨'))
            continue
        if own == 'third':
            TRACE[(a, b)] = '검토 종료(다른 출판사의 발행자번호)'
            continue
        if a in ALTMAT_ENT or b in ALTMAT_ENT:
            TRACE[(a, b)] = '검토 종료(대체자료 제작 기관)'
            rels.append((a, '관계 후보에서 제외', b, V_NONE, '대체자료 제작 기관', 'R6.5', whys, sigs, cof, '사유=대체자료 제작 기관이 포함됨'))
            continue
        if s4.get(a) == S_ORG or s4.get(b) == S_ORG:
            TRACE[(a, b)] = '검토 종료(단체 발행)'
            rels.append((a, '관계 후보에서 제외', b, V_NONE, '관계 후보에서 제외', 'R6.9', whys, sigs, cof, '사유=단체 발행 유형이 포함됨(주기 없음)'))
            continue
        if is_excl(a) or is_excl(b) or (is_selfpub(a) != is_selfpub(b)):
            TRACE[(a, b)] = '검토 종료(출판 주체가 아닌 기관이나 자비 출판 플랫폼)'
            rels.append((a, '관계 후보에서 제외', b, V_NONE, '관계 후보에서 제외', 'R6.9', whys, sigs, cof,
                         '사유=' + ('전거가 출판기관이 아닌 단체에만 맞는 유형(R4.7), 행정 단위 유형(R4.6a), 출판 주체가 아닌 기관 종류(R4.6)가 포함됨' if (is_excl(a) or is_excl(b)) else '한쪽만 자비 출판 플랫폼 목록에 있음')))
            continue
        par, basis = direction_of(a, b, cof, cr, own, nm_, nsa, nm_par, na, nb, ra, rb, fy)
        tel_only = ev == ['등록 전화번호 일치'] and not cof
        name_only = ev == ['이름의 포함 관계']
        num_only = not cof and num_ev and '등록 전화번호 일치' not in ev
        ch = b if par == a else a
        klabel, kdetail = kind_set(ch)
        detail = '근거=%s;방향 근거=%s;하위 출판사의 발행처 값 수=%d;함께 기재된 비율=%.2f;발행자번호 공유 비율(대상 도서)=%.2f;발행자번호 공유 비율(국가서지 LOD 도서 전체)=%.2f;%s;%s' % ('+'.join(ev), basis, ent_books(ch), cr[ch], ns[ch], nsa[ch], kdetail, years)
        if min(_sab(ch), _sab(par)) < P['relation_min_books']:
            rel = (ch, '관계 판정 대상 밖', par, V_HOLD, '도서 수가 기준값보다 적음', 'R6.10')
        else:
            rel = (ch, klabel, par, V_HOLD if name_only else V_CAND,
                   '등록 전화번호 일치에 따른 관계' if tel_only else ('이름의 포함 관계에 따른 관계' if name_only else ('발행자번호 공유에 따른 관계' if num_only else '복수 발행처 기재 등에 따른 관계')), 'R6.10')
        rels.append(rel + (whys, sigs, cof, detail))
    for e in sorted(ENT):
        name = re.sub(r'\s+', '', ENT[e][0])
        if s4[e] != S_ORG and not any_contains(name, ALTMAT):
            continue
        owners = Counter()
        for r, n in ent_regs_all(e).items():
            for o, k in reg_owner[r].items():
                if o != e and k >= P['number_user_min_books'] and s4.get(o) != S_ORG:
                    owners[o] += n
        for o, n in sorted(owners.items(), key=lambda x: (-x[1], x[0]))[:1]:
            if any_contains(name, ALTMAT):
                rels.append((e, '관계 후보에서 제외', o, V_NONE, '대체자료 제작 기관', 'R6.5', '발행자번호 공유(대상 도서)', '', n, '사유=대체자료 제작 기관이 원 출판사의 발행자번호를 사용함'))
    for e, o, c in equiv_pairs:
        if registry_differs(*sorted((e, o))):
            continue
        if names_separate(e, o):
            continue
        rels.append((e, '대등 표기 후보', o, V_CAND, c, 'R3.1' if c == '국내 발행처의 한자 표기' else 'R3.3', '발행자번호 공유(대상 도서)', '', 0))
    for e, o in read_pairs:
        if registry_differs(*sorted((e, o))):
            continue
        rels.append((e, '대등 표기 후보', o, V_CAND, '한자 독음이 한글 표기와 일치', 'R3.1b', '한자 독음 일치', '', 0))
    for a, b, lv, code, g in same_cand:
        if g != 'diff' and registry_differs(*sorted((EID[find(a)], EID[find(b)]))):
            continue
        if g == 'diff' and code == '정규화 결과가 같으나 발행지가 서로 다름':
            _shared = _numshare(EID[find(a)], EID[find(b)])
            if _shared >= 5:
                continue
        rels.append((EID[find(a)], '같은 개체 후보' if g != 'diff' else '다른 개체', EID[find(b)], g if g != 'diff' else V_NONE, code, 'R2.4', NAME_LEVEL[lv], '', 0))
    rels = cut_weak_links(rels)
    if _PASS == 1:
        _pp = {e_: e_ for e_ in ENT}
        def _fp(x):
            while _pp[x] != x:
                _pp[x] = _pp[_pp[x]]
                x = _pp[x]
            return x
        for x_ in rels:
            if x_[1] in ('같은 개체 후보', '대등 표기 후보') and x_[0] in _pp and x_[2] in _pp:
                _pp[_fp(x_[0])] = _fp(x_[2])
        SETMAP = {e_: _fp(e_) for e_ in ENT}
        if _O_ON and EALL:
            _dec = {}
            for l_, ps_ in SPLIT_OF.items():
                if s1[l_][0] == '띄어쓰기로 구분한 값' and ps_:
                    t_ = ent_by_key(n1(ps_[0]))
                    if t_:
                        _dec[n1(l_)] = t_
            _agg = defaultdict(lambda: defaultdict(int))
            for e_ in sorted(ENT):
                st_ = SETMAP[e_]
                ks_ = {n1(m_) for m_ in ENT[e_]}
                tg_ = [_dec[k_] for k_ in sorted(ks_) if k_ in _dec and SETMAP.get(_dec[k_]) != st_]
                if tg_:
                    st_ = SETMAP[tg_[0]]
                for g_, v_ in (EALL.get(e_) or {}).items():
                    if g_.startswith(_O_DOM) and v_[0] > 0:
                        _agg[g_][st_] += v_[0]
            for g_ in sorted(_agg):
                top_ = sorted(_agg[g_].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
                NUM_OWNER[g_] = top_
        SMEM = defaultdict(list)
        for e_, g_ in SETMAP.items():
            SMEM[g_].append(e_)
        PASS1_SETS = len(SMEM)

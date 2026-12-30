# 바. 출판 그룹 확정
REL_UP = ('브랜드 → 모출판사', '계열 → 모출판사', '계열(영업 중단) → 모출판사')
UP_OF = defaultdict(set)
for x in rels:
    if x[1] in REL_UP:
        UP_OF[x[0]].add(x[2])
rels_ = []
for x in rels:
    if x[1] in REL_UP and (UP_OF[x[0]] & UP_OF[x[2]]) - {x[0], x[2]} and (not {'띄어쓰기로 병기', '문장부호로 병기', '괄호로 병기'} & set(str(x[6]).split(','))) and (not ('주기사항 기재' in str(x[6]).split(',') or '방향 근거=주기사항 기재' in str(x[9] if len(x) > 9 else ''))):
        x = (x[0], '같은 모출판사', x[2], x[3], '같은 모출판사를 둔 출판사', 'R6.13') + tuple(x[6:])
    rels_.append(x)
rels = rels_
rels = [x if len(x) == 10 else x + ('',) for x in rels]
def _evb_suffix(x):
    k_ = tuple(sorted((x[0], x[2])))
    if k_ not in EVB_CNT:
        return x
    t_ = '발행자번호 공유 도서 수(대상 도서)=%d;발행자번호 공유 도서 수(국가서지 LOD 도서 전체)=%d;함께 기재된 도서 수=%d' % EVB_CNT[k_]
    return x[:9] + ((x[9] + ';' + t_) if x[9] else t_,)
rels = [_evb_suffix(x) for x in rels]
REL_CLASS = {'관계 후보에서 제외': (2, 0), '같은 개체 후보': (0, 0), '대등 표기 후보': (0, 0), '다른 개체': (1, 0),
             '그룹 외부 연결': (2, 4),
             '브랜드 → 모출판사': (3, 0), '계열 → 모출판사': (3, 0), '계열(영업 중단) → 모출판사': (3, 0), '같은 모출판사': (3, 0), '방향을 결정하지 않은 관계': (3, 0),
             '관계 판정 대상 밖': (4, 0)}
RULE_ORDER = ['R2.4', 'R3.1', 'R3.3', 'R3.1b', 'R3.1c', 'R3.3a', 'R6.8k', 'R6.8c', 'R6.8g', 'R6.8e', 'R6.8', 'R6.8d', 'R6.8f', 'R6.8a', 'R6.8b',
              'R6.7', 'R6.5', 'R6.9', 'R6.11', 'R6.10', 'R6.13', 'R6.15', 'R6.16', 'R4.9']
def rel_rank(x):
    if x[1] not in REL_CLASS or x[5] not in RULE_ORDER:
        raise SystemExit('순서 목록에 없는 판정: %s %s' % (x[1], x[5]))
    return REL_CLASS[x[1]] + (RULE_ORDER.index(x[5]), tuple(str(v) for v in x))
ONE_BEST = {}
for x in sorted(rels, key=rel_rank):
    k_ = tuple(sorted((x[0], x[2])))
    if k_ not in ONE_BEST:
        ONE_BEST[k_] = x
ONE_DROPPED = Counter()
for x in rels:
    k_ = tuple(sorted((x[0], x[2])))
    if ONE_BEST[k_] is not x and ONE_BEST[k_] != x:
        ONE_DROPPED['%s <- %s' % (ONE_BEST[k_][1], x[1])] += 1
rels = list(ONE_BEST.values())
for x in rels:
    for side in (x[0], x[2]):
        if side in ENT:
            for m in ENT[side]:
                add_code(m, x[4], x[5])
_UPL = ('브랜드 → 모출판사', '계열 → 모출판사', '계열(영업 중단) → 모출판사')
_ps = lambda e_: PUBLISHER_OF.get(e_, e_)
def _str(x):
    d_ = x[9] if len(x) > 9 else ''
    if '방향 근거=주기사항 기재' in d_:
        return 3
    ev_ = ([v_[3:] for v_ in d_.split(';') if v_.startswith('근거=')] or [''])[0].split('+')
    return 2 if set(ev_) & {'발행자번호 공유(대상 도서)', '발행자번호 공유(국가서지 LOD 도서 전체)', '복수 발행처 기재', '병기', '주기사항 기재'} else 1
_UPG = defaultdict(dict)
for x in rels:
    if x[1] in _UPL and _ps(x[0]) != _ps(x[2]):
        k_ = _ps(x[2])
        _UPG[_ps(x[0])][k_] = max(_UPG[_ps(x[0])].get(k_, 0), _str(x))
def _reach(s_, t_, ban_, th_=0):
    st_, vs_ = [s_], {s_, ban_}
    while st_:
        y_ = st_.pop()
        for z_, w_ in _UPG.get(y_, {}).items():
            if w_ < th_:
                continue
            if z_ == t_:
                return True
            if z_ not in vs_:
                vs_.add(z_)
                st_.append(z_)
    return False
CHAIN_DROP = 0
_r = []
for x in rels:
    c_, p2_ = _ps(x[0]), _ps(x[2])
    sx_ = _str(x)
    if x[1] in _UPL and c_ != p2_ and any(p1_ != p2_ and w1_ >= sx_ and _reach(p1_, p2_, c_, sx_) and not _reach(p2_, p1_, c_) for p1_, w1_ in _UPG.get(c_, {}).items()):
        x = (x[0], '관계 후보에서 제외', x[2], V_NONE, '다른 모출판사를 경유하여 연결됨', 'R6.15') + tuple(x[6:9]) + ((x[9] + ';' if x[9] else '') + '사유=다른 모출판사를 경유하여 연결됨;변경 전 판정=' + x[1],)
        CHAIN_DROP += 1
        for side in (x[0], x[2]):
            if side in ENT:
                for m in ENT[side]:
                    add_code(m, x[4], x[5])
    _r.append(x)
rels = _r
print('직접 관계 제외(모출판사 경유)', CHAIN_DROP, '| 주기사항 모출판사 결정 기준', dict(NOTE_PICK) if 'NOTE_PICK' in globals() else {})

_GENN = {n1(r_[0]) for r_ in load_dict('generic_names') if r_ and r_[0].strip()}
def _isgen(e_):
    return n1(ENT[e_][0]) in _GENN if e_ in ENT else False
def _dget(x_, k_):
    for v_ in (x_[9] if len(x_) > 9 else '').split(';'):
        if v_.startswith(k_ + '='):
            return v_[len(k_) + 1:]
    return ''
def _relabel(x_, rel_, code_, reason_):
    for side_ in (x_[0], x_[2]):
        if side_ in ENT:
            for m_ in ENT[side_]:
                add_code(m_, code_, 'R6.16')
    return (x_[0], rel_, x_[2], V_NONE, code_, 'R6.16') + tuple(x_[6:9]) + (((x_[9] + ';') if x_[9] else '') + '사유=' + reason_ + ';변경 전 판정=' + x_[1],)
R616 = Counter()
_r = []
for x in rels:
    if x[1] in _UPL and _ps(x[0]) != _ps(x[2]) and _dget(x, '방향 근거') != '주기사항 기재':
        ev_ = set(_dget(x, '근거').split('+')) - {''}
        if _isgen(x[0]) or _isgen(x[2]):
            x = _relabel(x, '관계 후보에서 제외', '관계 후보에서 제외', '이름이 일반 명사임')
            R616['이름이 일반 명사임'] += 1
        elif ev_ <= {'등록 전화번호 일치', '이름의 포함 관계'}:
            x = _relabel(x, '관계 후보에서 제외', '관계 후보에서 제외', '근거가 등록 전화번호 일치나 이름의 포함 관계뿐임')
            R616['근거가 등록 전화번호 일치나 이름의 포함 관계뿐임'] += 1
    _r.append(x)
rels = _r
MEMBERS_OF = defaultdict(list)
for e_ in ENT:
    MEMBERS_OF[_ps(e_)].append(e_)
_AYR = {}
if allnum_p:
    for r_ in csv.DictReader(open(allnum_p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if (r_.get('first_year') or '').isdigit():
            _AYR[(r_['normalized_name'], r_['registrant'])] = (int(r_['first_year']), int(r_.get('last_year') or r_['first_year']))
_PSPAN = {}
def _pspan(p_):
    if p_ not in _PSPAN:
        ks_ = {k_ for e_ in MEMBERS_OF[p_] for m_ in ENT[e_] for k_ in (n1(m_), n1(eff(m_))) if k_}
        d_ = {}
        for k_ in ks_:
            for g_, (f_, l_) in _AYR_BYK.get(k_, {}).items():
                o_ = d_.get(g_)
                d_[g_] = (min(f_, o_[0]), max(l_, o_[1])) if o_ else (f_, l_)
        _PSPAN[p_] = d_
    return _PSPAN[p_]
_AYR_BYK = defaultdict(dict)
for (k_, g_), v_ in _AYR.items():
    _AYR_BYK[k_][g_] = v_
_r = []
for x in rels:
    if x[1] in _UPL and _ps(x[0]) != _ps(x[2]) and _dget(x, '방향 근거') != '주기사항 기재' and set(_dget(x, '근거').split('+')) - {''} == {'발행자번호 공유(국가서지 LOD 도서 전체)'} and _AYR:
        sa_, sb_ = _pspan(_ps(x[0])), _pspan(_ps(x[2]))
        if not any(sa_[g_][0] <= sb_[g_][1] and sb_[g_][0] <= sa_[g_][1] for g_ in set(sa_) & set(sb_)):
            x = _relabel(x, '관계 후보에서 제외', '관계 후보에서 제외', '번호 사용 기간이 겹치지 않음')
            R616['번호 사용 기간이 겹치지 않음'] += 1
        else:
            R616['번호 사용 기간이 겹침(유지)'] += 1
    _r.append(x)
rels = _r
_PNUM = {}
def _pnum(p_):
    if p_ not in _PNUM:
        _PNUM[p_] = {g_ for e_ in MEMBERS_OF[p_] for g_, v_ in (EALL.get(e_) or {}).items() if v_[0] > 0}
    return _PNUM[p_]
def _pco(p_, q_):
    qs_ = set(MEMBERS_OF[q_])
    return sum(n_ for e_ in MEMBERS_OF[p_] for o_, n_ in ECO.get(e_, {}).items() if o_ in qs_)
def _pbooks(p_):
    return sum(ent_allbooks(e_) for e_ in MEMBERS_OF[p_])
def parent_rank(x_):
    ev_ = [v_ for v_ in _dget(x_, '근거').split('+') if v_]
    nb_ = _dget(x_, '주기가 있는 도서 수')
    return (_str(x_), len(ev_), x_[8] if isinstance(x_[8], int) else 0, int(nb_) if nb_.isdigit() else 0, _pbooks(_ps(x_[2])))
def _upmap():
    m_ = defaultdict(lambda: defaultdict(list))
    for i_, x_ in enumerate(rels):
        if x_[1] in _UPL and _ps(x_[0]) != _ps(x_[2]):
            m_[_ps(x_[0])][_ps(x_[2])].append(i_)
    return m_
def top_parent(ps_):
    best_ = ps_[0]
    for q_ in ps_[1:]:
        best_ = direction_of(best_, q_, 0, 0, None, None, None, None, _pbooks(best_), _pbooks(q_), None, None, None)[0]
    return best_
_um = _upmap()
_new, _chg = [], {}
_have = {(c_, p_) for c_, d_ in _um.items() for p_ in d_}
for c_, d_ in sorted(_um.items()):
    if len(d_) < 2:
        continue
    ps_ = sorted(d_)
    uf_ = {p_: p_ for p_ in ps_}
    def _f(a_):
        while uf_[a_] != a_:
            a_ = uf_[a_]
        return a_
    why_ = {}
    for i_, p_ in enumerate(ps_):
        for q_ in ps_[i_ + 1:]:
            w_ = []
            if _pnum(p_) & _pnum(q_):
                w_.append('발행자번호 공유')
            if _pco(p_, q_) or _pco(q_, p_):
                w_.append('복수 발행처 기재나 병기')
            if all(any(_dget(rels[j_], '방향 근거') == '주기사항 기재' for j_ in d_[r_]) for r_ in (p_, q_)):
                w_.append('주기사항 기재')
            if w_:
                uf_[_f(q_)] = _f(p_)
                why_[frozenset((p_, q_))] = '+'.join(w_)
    cl_ = defaultdict(list)
    for p_ in ps_:
        cl_[_f(p_)].append(p_)
    keep_ = max(cl_, key=lambda r_: max(parent_rank(rels[j_]) for p_ in cl_[r_] for j_ in d_[p_])) if len(cl_) >= 2 else next(iter(cl_))
    for r_, mem_ in cl_.items():
        if r_ == keep_:
            continue
        for p_ in mem_:
            for j_ in d_[p_]:
                if j_ not in _chg:
                    _chg[j_] = ('그룹 외부 연결', '외부 협업 관계', '유지한 모출판사와 근거로 연결되지 않음')
                    R616['그룹 외부 연결'] += 1
    mem_ = cl_[keep_]
    if len(mem_) >= 2:
        top_ = top_parent(sorted(mem_))
        for q_ in mem_:
            if q_ != top_ and (q_, top_) not in _have and (top_, q_) not in _have:
                w_ = why_.get(frozenset((q_, top_))) or '다른 모출판사를 경유하여 연결됨'
                _new.append((q_, '계열 → 모출판사', top_, V_CAND, '출판 그룹 확정에서 추가한 관계', 'R6.16', '', '', 0, '근거=출판 그룹 확정에서 추가한 관계;방향 근거=출판 그룹 확정;공통 하위 출판사=%s;모출판사 사이의 근거=%s;사유=같은 출판사의 모출판사로 판정됨(%s)' % (c_, w_, w_)))
                _have.add((q_, top_))
                R616['모출판사 간 관계 추가'] += 1
        for j_ in d_[top_]:
            if j_ not in _chg:
                _chg[j_] = ('관계 후보에서 제외', '다른 모출판사를 경유하여 연결됨', '다른 모출판사를 경유하여 최상위 모출판사와 연결됨')
                R616['직접 관계 제외(최상위 모출판사)'] += 1
for j_, (rel_, code_, why_) in _chg.items():
    rels[j_] = _relabel(rels[j_], rel_, code_, why_)
rels = rels + _new
_um = _upmap()
_chg = {}
for c_, d_ in _um.items():
    if len(d_) < 2:
        continue
    best_ = max(d_, key=lambda p_: max(parent_rank(rels[j_]) for j_ in d_[p_]))
    for p_, js_ in d_.items():
        if p_ != best_:
            for j_ in js_:
                _chg[j_] = 1
                R616['관계 제외(모출판사 1개로 정리)'] += 1
for j_ in _chg:
    rels[j_] = _relabel(rels[j_], '관계 후보에서 제외', '가장 앞서는 모출판사와의 관계만 유지', '가장 앞서는 모출판사와의 관계만 유지함')
print('출판 그룹 확정', dict(R616))
rels = sorted(set(rels), key=lambda x: tuple(str(v) for v in x))

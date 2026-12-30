# 라. 발행처 개체 병합
MERGE_LOG = [('이름 대조에 따른 이형 표기 판정에서 제외', a_, '', b_, '', '', r_) for a_, b_, r_ in sorted(set(NAME_DEM))] + [('이름 대조에 따른 이형 표기 판정에서 제외', a_, '', b_, '', '', 'R3.3') for a_, b_ in NAME_DEM_R33]
MERGE_PARENT = {e_: e_ for e_ in ENT}
def merge_root(x):
    while MERGE_PARENT[x] != x:
        MERGE_PARENT[x] = MERGE_PARENT[MERGE_PARENT[x]]
        x = MERGE_PARENT[x]
    return x
for x in rels:
    if x[1] in ('같은 개체 후보', '대등 표기 후보') and x[0] in MERGE_PARENT and x[2] in MERGE_PARENT:
        MERGE_PARENT[merge_root(x[0])] = merge_root(x[2])
_r = []
for x in rels:
    if x[5] in ('R6.10', 'R6.11') and x[0] in ENT and x[2] in ENT and merge_root(x[0]) == merge_root(x[2]):
        MERGE_LOG.append(('병합한 발행처 개체 내 관계 제외',) + tuple(x[:6]))
        continue
    _r.append(x)
rels = _r
PARENT_RELS = ('브랜드 → 모출판사', '계열 → 모출판사', '계열(영업 중단) → 모출판사')
_best = {}
for x in rels:
    if x[1] in PARENT_RELS and x[0] in ENT and x[2] in ENT:
        k_ = (merge_root(x[0]), merge_root(x[2]))
        if k_ not in _best or (ent_books(x[2]), x[2]) > (ent_books(_best[k_][2]), _best[k_][2]):
            _best[k_] = x
_keep = {id(v_) for v_ in _best.values()}
_r = []
for x in rels:
    if x[1] in PARENT_RELS and x[0] in ENT and x[2] in ENT and id(x) not in _keep:
        MERGE_LOG.append(('출판사 간 중복 관계 제외',) + tuple(x[:6]))
        continue
    _r.append(x)
rels = _r
PUBLISHER_OF = {e_: merge_root(e_) for e_ in ENT}
_members = defaultdict(list)
for e_, g_ in PUBLISHER_OF.items():
    _members[g_].append(e_)
_root = {g_: sorted(es_, key=lambda e_: (-ent_books(e_), e_))[0] for g_, es_ in _members.items()}
PUBLISHER_OF = {e_: _root[g_] for e_, g_ in PUBLISHER_OF.items()}
_DORD = {'주기사항 기재': 0, '인허가일이 이른 쪽': 1, '등록이 있는 쪽': 2, '첫 발행 연도가 이른 쪽': 3, '발행처 값이 많은 쪽': 4, '후보 번호가 앞선 쪽': 5}
def _dk(x):
    m_ = re.search(r'방향 근거=([^;]*)', x[9] if len(x) > 9 else '')
    return _DORD.get(m_.group(1) if m_ else '', 6)
_ups = [x for x in rels if x[1] in PARENT_RELS and x[0] in ENT and x[2] in ENT]
_byp = defaultdict(list)
for x in _ups:
    _byp[frozenset((merge_root(x[0]), merge_root(x[2])))].append(x)
_drop, _conv = set(), set()
for k_, xs in _byp.items():
    if len({(merge_root(x[0]), merge_root(x[2])) for x in xs}) > 1:
        keep = sorted(xs, key=lambda x: (_dk(x), -ent_books(x[0]), x[0], x[2]))[0]
        for x in xs:
            if x is not keep:
                _drop.add(id(x))
                MERGE_LOG.append(('반대 방향 관계 제외',) + tuple(x[:6]))
while True:
    live = [x for x in _ups if id(x) not in _drop]
    g_ = defaultdict(list)
    for x in live:
        g_[merge_root(x[0])].append(x)
    cyc = None
    color = {}
    for st0 in sorted(g_):
        if cyc or color.get(st0):
            continue
        stack = [(st0, iter(g_[st0]))]
        path, onp = [], {st0}
        color[st0] = 1
        while stack and not cyc:
            v_, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                stack.pop()
                onp.discard(v_)
                color[v_] = 2
                if path:
                    path.pop()
                continue
            w_ = merge_root(nxt[2])
            if w_ in onp:
                i_ = [k for k, e in enumerate(path) if merge_root(e[0]) == w_]
                cyc = path[i_[0]:] + [nxt] if i_ else [nxt]
                break
            if not color.get(w_):
                color[w_] = 1
                onp.add(w_)
                path.append(nxt)
                stack.append((w_, iter(g_.get(w_, []))))
    if not cyc:
        break
    for x in cyc:
        _drop.add(id(x))
        _conv.add(id(x))
        MERGE_LOG.append(('순환 관계를 방향 미상 관계로 처리',) + tuple(x[:6]))
rels = [((x[0], '방향을 결정하지 않은 관계', x[2]) + tuple(x[3:9]) + ((x[9] + ';순환 관계=있음') if len(x) > 9 else '순환 관계=있음',) if id(x) in _conv else x) for x in rels if id(x) not in _drop or id(x) in _conv]

# 공통 도구
import sys, os, re, csv, gzip, json, hashlib
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

booktsv, orgtsv, snap, rm, ALG, OUT = sys.argv[1:7]
tel_p = sys.argv[7] if len(sys.argv) > 7 and sys.argv[7] != '-' else ''
note_p = sys.argv[8] if len(sys.argv) > 8 and sys.argv[8] != '-' else ''
allnum_p = sys.argv[9] if len(sys.argv) > 9 and sys.argv[9] != '-' else ''
authlink_p = sys.argv[10] if len(sys.argv) > 10 and sys.argv[10] != '-' else ''
allbk_p = sys.argv[11] if len(sys.argv) > 11 and sys.argv[11] != '-' else ''
VERSION = '1.0'
os.makedirs(OUT, exist_ok=True)
csv.field_size_limit(10**8)
V_AUTO, V_CAND, V_HOLD, V_NONE = '자동', '후보', '보류', '연결 안 함'
S_PUB, S_ORG, S_SELF, S_UNRES = '출판사', '단체 발행', '저자 겸 발행', '미정'

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def rd(p, q=csv.QUOTE_NONE):
    with open(p, encoding='utf-8', newline='') as f:
        return [{k: (v or '') for k, v in r.items()} for r in csv.DictReader(f, delimiter='\t', quoting=q)]
LOADED = set()
def load_dict(name):
    LOADED.add(name)
    rows = []
    for line in open(os.path.join(ALG, 'dictionaries', name + '.tsv'), encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('# '):
            continue
        rows.append(line.split('\t'))
    return rows
P = json.load(open(os.path.join(ALG, 'params.json'), encoding='utf-8'))
DICT_NAMES = ['english_company_words', 'non_publishing_institutions', 'corporate_markers', 'publisher_endings', 'company_type_words', 'symbol_readings', 'punctuation', 'value_separators', 'error_strings', 'unknown_publisher_marks', 'institution_words', 'press_unit_words', 'alternative_format_words', 'distribution_platforms', 'brand_endings', 'publisher_authority_types', 'province_names', 'place_names_latin', 'place_names_hanja', 'self_publishing_platforms', 'department_words',
              'role_words', 'company_form_endings', 'institution_endings', 'note_relation_words']
D = {n: load_dict(n) for n in DICT_NAMES}
GENERIC_PARTS = {r_[0].strip() for r_ in load_dict('unsplit_generic_words') if r_ and r_[0].strip()}
UNSPLIT_GENERIC = []
def has_generic_part(l, ps):
    g_ = [p_ for p_ in ps if n1(p_) in GENERIC_PARTS]
    if g_:
        UNSPLIT_GENERIC.append((l, '|'.join(ps), '|'.join(g_)))
        return True
    return False
VAR = defaultdict(lambda: defaultdict(set))
for r in load_dict('hanja_variants'):
    if len(r) >= 3:
        VAR[r[1]][r[0]] |= set(r[2].split())
_ZP = {}
def _zf(c):
    while _ZP.get(c, c) != c:
        c = _ZP[c]
    return c
for c in sorted(VAR['kZVariant']):
    for v in sorted(VAR['kZVariant'][c]):
        a, b = _zf(c), _zf(v)
        if a != b:
            _ZP[max(a, b)] = min(a, b)
VMAP = {}
for c in set(VAR['kZVariant']) | {v for vs in VAR['kZVariant'].values() for v in vs} | set(VAR['kTraditionalVariant']):
    t = c
    tv = VAR['kTraditionalVariant'].get(c, set()) - {c}
    if len(tv) == 1 and c not in VAR['kTraditionalVariant'].get(c, set()):
        t = next(iter(tv))
    t = _zf(t)
    if t != c:
        VMAP[ord(c)] = t
LEGAL = sorted((r[0] for r in D['corporate_markers']), key=len, reverse=True)
TAIL_STRIP = sorted((r[0] for r in D['publisher_endings'] if r[1] == 'strip'), key=len, reverse=True)
TAIL_BOTH = [r[0] for r in D['publisher_endings'] if r[1] == 'both']
GENERIC = sorted((r[0] for r in D['company_type_words']), key=len, reverse=True)
SYMREAD = defaultdict(list)
for r in D['symbol_readings']:
    SYMREAD[r[0]].append(r[1])
PUNCT = set(r[0] for r in D['punctuation'])
SPLIT = [r[0] for r in D['value_separators']]
ERROR = [r[0] for r in D['error_strings']]
UNKNOWN = set(r[0] for r in D['unknown_publisher_marks'])
INST = [r[0] for r in D['institution_words']]
PRESS = [(r[0], r[1]) for r in D['press_unit_words']]
ALTMAT = [r[0] for r in D['alternative_format_words']]
PLATFORM = set(r[0] for r in D['distribution_platforms'])
PLACE_LATIN = {r[0].lower(): r[1] for r in load_dict('place_names_latin')}
PLACE_HANJA = {r[0]: r[1] for r in load_dict('place_names_hanja')}
SELFPUB_PLATFORM = set(r[0] for r in load_dict('self_publishing_platforms'))
SUBUNIT_WORD = [r[0] for r in load_dict('department_words')]
SUBUNIT = re.compile(r'^(.+?)\.\s*\S')
def place_canon(p):
    p = re.sub(r'[\[\]\s]', '', p or '')
    if not p:
        return ''
    if p.lower() in PLACE_LATIN:
        return PLACE_LATIN[p.lower()]
    if p in PLACE_HANJA:
        return PLACE_HANJA[p]
    return p
def place_domestic(p):
    c = place_canon(p)
    return bool(c) and bool(HANGUL.search(c))
BRANDTAIL = sorted((r[0] for r in D['brand_endings']), key=len, reverse=True)
PUBTYPE = set(r[0] for r in D['publisher_authority_types'])
SIDO = {r[0]: r[1] for r in D['province_names']}
SIDO_SET = set(SIDO.values())
HANGUL = re.compile('[가-힣]')
KANA = re.compile('[぀-ヿ]')
HAN = re.compile('[一-鿿]')
LATIN = re.compile('[A-Za-z]')
ROLEWORD = set(r[0] for r in D['role_words'])
INST_SUFFIX = [r[0] for r in D['institution_endings']]
FORMTAIL = sorted((r[0] for r in D['company_form_endings']), key=len, reverse=True)
PLACE_FULL = set(SIDO)
PLACE_NAMES = SIDO_SET | set(PLACE_HANJA) | set(PLACE_HANJA.values()) | set(PLACE_LATIN.values())
def is_place(s):
    t = re.sub(r'[\s\[\]]', '', s or '')
    return bool(t) and (t in PLACE_NAMES or t.lower() in PLACE_LATIN)

_N1_RAW = [False]
def n1(s):
    s = re.sub(r'\s+', '', s)
    if s.startswith('['):
        s = s[1:]
    if s.endswith(']'):
        s = s[:-1]
    for m in LEGAL:
        s = s.replace(m, '')
    if s.startswith('도서출판'):
        s = s[len('도서출판'):]
    _paren = re.fullmatch(r'\(([^()]+)\)', s)
    if _paren and not _N1_RAW[0]:
        s = _paren.group(1)
    return s.translate(VMAP).lower()
def tail3(k):
    for t in TAIL_STRIP:
        if k.endswith(t) and len(k) > len(t):
            k = k[:-len(t)]
            break
    out = {k}
    for t in TAIL_BOTH:
        out.add(k + t)
        if k.endswith(t) and len(k) > len(t) + 1:
            out.add(k[:-len(t)])
    return out
def depunct(k):
    return ''.join(c for c in k if c not in PUNCT)
def keyok(k):
    return bool(k) and len(k) >= (P['name_min_length_hangul'] if HANGUL.search(k) else P['name_min_length_latin'])
BRACKET = re.compile(r'^(.*?\S)\s*\((.+)\)\s*$')
def eff(s):
    m = BRACKET.match(s)
    return m.group(1).strip() if m and m.group(1).strip() and (is_place(m.group(2)) or re.sub(r'\s', '', m.group(2)) in PLACE_FULL) else s
def parts(s):
    m = BRACKET.match(s)
    return [s] + ([m.group(1), m.group(2)] if m else [])
_DIG = '영일이삼사오육칠팔구'
def num_read(s):
    def rd_(m):
        d = m.group(0)
        if len(d) > 1 and d[0] == '0':
            return d
        if d == '0':
            return '영'
        out = ''
        for i, ch in enumerate(d):
            v, pos = int(ch), len(d) - 1 - i
            if v:
                out += ('' if (v == 1 and pos > 0) else _DIG[v]) + ('', '십', '백', '천')[pos]
        return out
    return re.sub(r'(?<!\d)\d{1,4}(?!\d)', rd_, s)
def sym_read_all(s):
    for sym in sorted(SYMREAD, key=len, reverse=True):
        if sym in s:
            s = s.replace(sym, SYMREAD[sym][0])
    return s
def ladder(s):
    s = eff(s)
    out = {}
    k1 = {n1(p) for p in parts(s)}
    k2 = set(k1)
    for p in parts(s):
        if re.search(r'\d', p):
            k2.add(n1(num_read(p)))
        if any(sym in p for sym in SYMREAD):
            k2.add(n1(sym_read_all(p)))
    for p in parts(s):
        for sym, reads in SYMREAD.items():
            if sym in p:
                for r in reads:
                    k2.add(n1(p.replace(sym, r)))
    k3 = set(k2)
    for k in k2:
        k3 |= tail3(k)
    k4 = set(k3) | {depunct(k) for k in k3}
    full = n1(s)
    for lv, ks in (('N1', k1), ('N2', k2), ('N3', k3), ('N4', k4)):
        out[lv] = {k for k in ks if keyok(k)} | ({full} if full else set())
    return out
LEVELS = ['N1', 'N2', 'N3', 'N4']

root = ET.parse(rm).getroot()
def _rules(el):
    return [(r.findtext('Range').split('-')[0], r.findtext('Range').split('-')[1], int(r.findtext('Length'))) for r in el.find('Rules').findall('Rule')]
EAN = {e.findtext('Prefix'): _rules(e) for e in root.find('EAN.UCCPrefixes').findall('EAN.UCC')}
GRP = {g.findtext('Prefix'): _rules(g) for g in root.find('RegistrationGroups').findall('Group')}
def registrant(v):
    v = v.upper()
    m = re.match(r'(97[89]\d{10})', v)
    if m:
        i = m.group(1)
    else:
        m = re.match(r'(\d{9}[\dX])', v)
        if not m:
            return None
        c = '978' + m.group(1)[:9]
        i = c + str((10 - sum((1 if k % 2 == 0 else 3) * int(x) for k, x in enumerate(c)) % 10) % 10)
    p, rest = i[:3], i[3:12]
    if p not in EAN:
        return None
    gl = next((L for lo, hi, L in EAN[p] if lo <= rest[:7].ljust(7, '0') <= hi), 0)
    gp = f'{p}-{rest[:gl]}'
    if not gl or gp not in GRP:
        return None
    r2 = rest[gl:]
    rl = next((L for lo, hi, L in GRP[gp] if lo <= r2[:7].ljust(7, '0') <= hi), 0)
    return f'{gp}-{r2[:rl]}' if rl else None

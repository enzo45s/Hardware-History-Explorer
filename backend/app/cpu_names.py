"""Lossless CPU identity parsing, independent of presentation and database I/O.

Part numbers (including speed-grade suffixes) are identities. Clock, locale,
implementation and optional processors are separate assertions. Unrecognised
prose is reported, never silently truncated or guessed from a computer name.
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class CPUName:
    model: str
    details: tuple[tuple[str, str], ...] = ()
    unresolved: bool = False


# These compound legacy assertions cannot be interpreted by punctuation alone.
# No historical correction is inferred (e.g. the suspect "8510" stays 8510).
COMPOUNDS = {
    '8510 - Z80 - 0.5': ('8510 / Z80', [('Annotazioni', 'Valore aggiuntivo riportato: 0.5 (unità non indicata).')]),
    'Z80A + Hitachi HD64180 (Z180) alternativo': ('Z80A', [('Processore alternativo', 'Hitachi HD64180'), ('Altri identificativi (processore alternativo)', 'Z180')]),
    'ASCII R800 + Z80 (alternativo)': ('ASCII R800', [('Processore alternativo', 'Z80')]),
    'HP LPU + PPU': ('HP LPU / PPU', []),
    'Z80 (Zilog/Mostek)': ('Z80', [('Produttori riportati', 'Zilog / Mostek')]),
    'HP ibrido BPC/IOC/EMC/AEC': ('HP BPC / IOC / EMC / AEC', [('Tecnologia', 'Processore ibrido.')]),
    'DEC DC341 CVAX CPU': ('DEC DC341', [('Altri identificativi', 'CVAX')]),
    'DEC KD32-A MicroVAX I CPU': ('DEC KD32-A', [('Altri identificativi', 'MicroVAX I')]),
}
BRANDS = r'(?:MOS Technology|Hewlett-Packard|Texas Instruments|Fairchild|Motorola|Hitachi|Sharp|Harris|Intel|Zilog|ASCII|AMD|MIPS|NEC|WDC|GTE|IBM|DEC|Sun|HP|TI)'
BRAND_RE = re.compile(r'^(' + BRANDS + r')\s+', re.I)


def canonical(token):
    token = re.sub(r'\s+', ' ', token).strip(' ,;+')
    token = re.sub(r'^MOS\s+(?!Technology\b)', 'MOS Technology ', token, flags=re.I)
    token = re.sub(r'^HP-Capricorn$', 'HP Capricorn', token, flags=re.I)
    token = re.sub(r'^Nec\b', 'NEC', token, flags=re.I)
    token = re.sub(r'\bZ-80\b', 'Z80', token, flags=re.I)
    token = re.sub(r'\b6502([abc])\b', lambda m: '6502' + m[1].upper(), token, flags=re.I)
    token = re.sub(r'^(386|486)\s+(SX|SLC|SL|DX[24]?)$', lambda m: m[1] + m[2].upper(), token, flags=re.I)
    if token.lower().startswith('intel '):
        code = token[6:].strip()
        # Alternate spellings of the same Intel identifiers; never infer Intel
        # as manufacturer of a bare 8086 (several second sources existed).
        if re.fullmatch(r'i?(?:80C?\d{2,3}|[34]86)(?:\s*(?:SX|DX[24]?|SL|SLC))?(?:-\d+)?', code, re.I):
            code = re.sub(r'^i', '', code, flags=re.I)
            code = re.sub(r'\s+', '', code).upper()
            token = 'Intel ' + re.sub(r'^([34]86)', r'80\1', code)
    token = re.sub(r'^Motorola\s+(68(?:000|010|020|030|040))$', r'Motorola MC\1', token)
    return token


def identity_key(token):
    """Only exact chip identifiers share a brand; Z80 and Z80A stay distinct."""
    code = BRAND_RE.sub('', canonical(token)).upper().replace(' ', '')
    code = re.sub(r'^MC(?=68)', '', code)
    return re.sub(r'^([34]86)', r'80\1', code)


def _identity(token):
    if not token:
        return False
    code = BRAND_RE.sub('', token)
    # Named families/CPUs without digits are still documented identifiers.
    if re.fullmatch(r'(?:ARM|Pentium(?: II| Pro| MMX)?|Celeron|StrongARM|Capricorn|LPU|PPU|IOC|EMC|AEC|BPC|PALM|ROMP|NMOS-II|Micro ?8)', code, re.I):
        return True
    if re.fullmatch(r'(?:ARM\s+\d+|(?:Alpha|MicroVAX|PowerPC)\s+\d+|(?:XScale|StrongARM)\s+[\w-]+)', code, re.I):
        return True
    if re.fullmatch(r'SPARC\s*(?:v[78]|mbus)', code, re.I):
        return True
    # Compact part numbers; no whitespace-delimited prose accepted.
    return bool(re.fullmatch(r'[\wµμ]+(?:[-.][\wµμ]+)*', code) and re.search(r'\d', code))


def normalize_cpu(value):
    original = re.sub(r'\s+', ' ', str(value or '')).strip()
    if not original:
        return CPUName(original, unresolved=True)
    if original in COMPOUNDS:
        model, details = COMPOUNDS[original]
        return CPUName(model, tuple(details))
    text = original
    details = []
    unknown_parenthesis = False

    def remember(prop, value):
        value = value.strip(' ;,')
        if value and (prop, value) not in details:
            details.append((prop, value))

    # An optional card is not an installed second CPU.
    optional = re.search(r'[,/]\s*([^,/]+?)\s+on optional card\b', text, re.I)
    if optional:
        remember('Processore opzionale', canonical(optional[1]))
        text = text[:optional.start()] + text[optional.end():]
    integrated = re.search(r'\s+integrato nel\s+(.+)$', text, re.I)
    if integrated:
        remember('Integrazione', integrated[1])
        text = text[:integrated.start()]
    assembly = re.search(r',\s*secondo allestimento$', text, re.I)
    if assembly:
        remember('Allestimento', 'Processori alternativi secondo allestimento.')
        text = text[:assembly.start()]
    descriptive = re.search(r',\s*((?:processore|CPU)\b.+)$', text, re.I)
    if descriptive:
        remember('Tecnologia', descriptive[1])
        text = text[:descriptive.start()]

    # Explicitly separated clock tails, including locale-specific PAL/NTSC
    # frequencies. A hyphen inside an identifying code is never a delimiter.
    clock = re.search(r'\s+-\s*((?:[\d.,]+|(?:-|\s)*)[^/]*?\b(?:[kmg]?hz)\b)', text, re.I)
    if clock:
        value = clock[1].strip()
        if re.search(r'\d', value):
            remember('Frequenze riportate', re.sub(r'\bmhz\b', 'MHz', value, flags=re.I))
        text = text[:clock.start()] + text[clock.end():]
    # Some sources omit the unit entirely: preserve the value but do not
    # manufacture MHz from a bare number.
    text = re.sub(r'\s+-\s*(\d+(?:[.,]\d+)?)\s*(?=$|/)',
        lambda m: (remember('Annotazioni', f'Valore aggiuntivo riportato: {m[1]} (unità non indicata).') or ''), text)
    text = re.sub(r'\s+-\s*(?:-\s*)?mhz\b', '', text, flags=re.I)

    def parentheses(match):
        nonlocal unknown_parenthesis
        note = match[1].strip()
        if note.lower() in ('big', 'little'):
            remember('Ordine dei byte', note.lower() + '-endian')
        elif note.lower() == 'famiglia':
            remember('Classificazione', 'Famiglia di processori.')
        elif re.search(r'compatib', note, re.I):
            remember('Compatibilità', note)
        elif _identity(canonical(note)):
            remember('Altri identificativi', canonical(note))
        elif re.fullmatch(r'(?:Europa|Europa · \w+|Spain|Danish|Finnish|French|German|Italian|Norwegian|Spanish|Swedish|Japanese|Arabic)(?:,\s*(?:Europa|Europa · \w+|Spain|Danish|Finnish|French|German|Italian|Norwegian|Spanish|Swedish|Japanese|Arabic))*', note, re.I):
            remember('Contesto', note)
        else:
            unknown_parenthesis = True
        return ''

    text = re.sub(r'\(([^()]*)\)', parentheses, text)
    text = re.sub(r'\s+CMOS\b', lambda m: (remember('Tecnologia', 'CMOS') or ''), text, flags=re.I)
    text = re.sub(r'\s+(H?MMU|PMMU|FPU)\b', lambda m: (remember('Unità aggiuntiva', m[1]) or ''), text)
    text = re.sub(r'\s+x\s*(\d+)\b', lambda m: (remember('Numero di processori', m[1]) or ''), text, flags=re.I)
    text = re.sub(r'\s+Central Processor$', '', text, flags=re.I)
    text = re.sub(r'\s+-\s+(?=[A-Za-z]*\d)', ' / ', text)
    tokens = []
    unresolved = unknown_parenthesis
    for raw in re.split(r'\s*[/,+]\s*', text):
        if not raw.strip():
            continue
        if re.search(r'\s+compatible$', raw, re.I):
            remember('Compatibilità', raw.strip())
            continue
        token = canonical(raw)
        if not _identity(token):
            unresolved = True
        # A vendor-prefixed and a bare spelling of the *same* identifier are
        # duplicates. Different versions (Z80A, Z80B...) remain alternatives.
        key = identity_key(token)
        equal = next((i for i, t in enumerate(tokens) if identity_key(t) == key), None)
        if equal is None:
            tokens.append(token)
        elif BRAND_RE.match(token) and not BRAND_RE.match(tokens[equal]):
            tokens[equal] = token
    if not tokens:
        unresolved = True
    # No partial cleanup when an unfamiliar assertion cannot be interpreted.
    if unresolved:
        return CPUName(original, unresolved=True)
    return CPUName(' / '.join(tokens), tuple(details))

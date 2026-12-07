"""Parse documented CPU clock alternatives, preserving their labels and units."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import math
import re
from .importing.vocabulary import unit_name

SCALES = {'Hz': Decimal('0.000001'), 'kHz': Decimal('0.001'), 'MHz': Decimal(1), 'GHz': Decimal(1000)}
TOKEN = re.compile(r'(?<![\w.])(\d+(?:[.,]\d+)?)\s*(GHz|MHz|kHz|Hz)?', re.I)
PROPERTIES = {'Frequenza', 'Frequenza riportata', 'Frequenze riportate', 'Frequenze disponibili', 'Frequenze selezionabili'}


@dataclass(frozen=True)
class Clock:
    mhz: float
    label: str = ''


def near(a, b):
    return math.isclose(a, b, rel_tol=1e-10, abs_tol=0)


def clocks(number, text, unit):
    """No unit invention and no min/max inference from free-form prose."""
    if number is not None:
        try:
            value = float(Decimal(str(number)) * SCALES[unit_name(unit)])
            return [Clock(value)] if math.isfinite(value) and value > 0 else []
        except (KeyError, InvalidOperation, ValueError, OverflowError):
            return []
    text = text or ''
    if re.search(r'\d[eE][+-]?\d|(?:^|[/,;])\s*-\s*\d',text):
        return []  # Unsupported exponent/negative syntax must never lose a sign.
    matches = list(TOKEN.finditer(text))
    units = {unit_name(u) for u in re.findall(r'\b(?:GHz|MHz|kHz|Hz)\b',text,re.I)}
    shared = unit_name(unit) if unit else next(iter(units)) if len(units) == 1 else None
    result = []
    for i, match in enumerate(matches):
        scale = SCALES.get(unit_name(match[2]) if match[2] else shared)
        if scale is None:
            return []
        value = float(Decimal(match[1].replace(',', '.')) * scale)
        if not math.isfinite(value) or value <= 0:
            return []
        label = text[match.end():matches[i+1].start() if i+1 < len(matches) else len(text)]
        if i == 0:
            label = text[:match.start()] + ' ' + label
        label = re.sub(r'\b(?:GHz|MHz|kHz|Hz)\b', '', label, flags=re.I).strip(' ()/,:;–- ')
        result.append(Clock(value, label))
    return result


def clock_property(property_name):
    match = re.fullmatch(r'(.+?)(\s+\(.+\))?', property_name)
    if not match or match[1] not in PROPERTIES:
        return None
    return match[2] or ''


def market_rank(label, origin):
    """Prefer an explicitly supported home market, then USA/NTSC.

    Manufacturer country is only a tie-breaker, not proof of a launch market.
    No label is assigned to a value just because its row also cites an NTSC
    source: source/value association is established by the persistence layer.
    """
    label, origin = label.casefold(), (origin or '').casefold()
    usa = bool(re.search(r'\b(?:usa|u\.?s\.?a\.?|united states|stati uniti)\b', label))
    ntsc = bool(re.search(r'\bntsc|\b60\s*hz\b', label))
    # A model explicitly named PAL/NTSC/Japan/UK is more specific than the
    # company's home country. Otherwise USA/NTSC is the requested default.
    if origin and origin in label:
        return 6
    if usa:
        return 5
    if ntsc:
        return 4
    if re.search(r'\b(?:japan|giappone)\b', label):
        return 2
    if re.search(r'\b(?:pal|europa|europe|germany|france|spain)\b|\b50\s*hz\b', label):
        return -1
    return 0

"""Precision-first controlled lexical matching, not semantic entailment."""
import re
import unicodedata
from decimal import Decimal

ALIASES = {'cannot': 'can not', 'percent': '%', 'percentage': '%', 'non-refundable': 'not refundable', 'permitted': 'allowed', 'prohibited': 'not allowed', 'weeks': 'week', 'days': 'day', 'months': 'month', 'years': 'year', 'hours': 'hour'}
STOP: set[str] = set()
SCOPE = {'if', 'unless', 'except', 'only', 'provided', 'when', 'all', 'every', 'any', 'up', 'least', 'most', 'within', 'before', 'after', 'must', 'may', 'should', 'always', 'never'}


def tokens(text: str) -> tuple[str, ...]:
    text = unicodedata.normalize('NFC', text).lower().replace('’', "'")
    text = re.sub(r"\b(can't|isn't|aren't|doesn't|don't|won't)\b", lambda m: {'can\'t':'can not', "isn't":'is not', "aren't":'are not', "doesn't":'does not', "don't":'do not', "won't":'will not'}[m[0]], text)
    text = re.sub(r'(?<=\d),(?=\d{3}\b)', '', text)
    text = re.sub(r'\b\d+(?:\.\d+)?\b', lambda m: format(Decimal(m[0]).normalize(), 'f'), text)
    for source, target in ALIASES.items():
        text = re.sub(r'\b' + re.escape(source) + r'\b', target, text)
    text = re.sub(r'\b(\d+(?:\.\d+)?)\s+week\b', lambda m: f'{Decimal(m[1])*7:f} day', text)
    return tuple(t for t in re.findall(r'\d+(?:\.\d+)?|[^\W\d_]+(?:-[^\W\d_]+)*|[$€£₹%<>≤≥=+−/,:;()~≈±-]', text) if t not in STOP)


def compare(claim: str, evidence: str) -> tuple[str, str]:
    c, e = tokens(claim), tokens(evidence)
    # Narrow permission paraphrase; do not equate ability with permission globally.
    if re.search(r'\b(?:can|may) (?:cancel|return|apply|withdraw|opt out)\b', claim.lower()) and re.search(r'\b(?:can|may) (?:cancel|return|apply|withdraw|opt out)\b', evidence.lower()):
        c = tuple('may' if t == 'can' else t for t in c)
        e = tuple('may' if t == 'can' else t for t in e)
    if c and c == e:
        return 'SUPPORTED', 'Normalized statements match, including qualifiers.'
    # No contradiction inference across conditions, modality, or compound scope.
    guarded = {'if', 'unless', 'except', 'only', 'provided', 'when', 'and', 'or', 'all', 'any', 'every', 'up', 'least', 'most', 'before', 'after'}
    if not (set(c) | set(e)) & guarded:
        if max(c.count('not'), e.count('not')) == 1 and tuple(t for t in c if t != 'not') == tuple(t for t in e if t != 'not') and abs(c.count('not') - e.count('not')) == 1:
            return 'CONTRADICTED', 'Aligned statement has opposite explicit negation.'
        def number(t: str) -> bool:
            return bool(re.fullmatch(r'\d+(?:\.\d+)?', t))
        if sum(map(number, c)) == sum(map(number, e)) == 1 and tuple('#' if number(t) else t for t in c) == tuple('#' if number(t) else t for t in e):
            cv = next(Decimal(t) for t in c if number(t))
            ev = next(Decimal(t) for t in e if number(t))
            if cv != ev:
                if 'within' in c:
                    return 'UNSUPPORTED', 'Different bounds; eligibility and policy descriptions are not interchangeable.'
                if not (set(c) & {'may', 'should', 'can', 'not', '<', '>', '≤', '≥', '~', '≈', '±', 'approximately', 'about', 'around', 'includes', 'include', 'offers', 'supports', 'has', 'have', 'at', 'more', 'less', 'than'}):
                    return 'CONTRADICTED', 'Aligned statement specifies a different numerical value.'
    return 'UNSUPPORTED', 'Evidence does not establish the complete statement with its qualifiers.'

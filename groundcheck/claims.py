"""Conservative segmentation: retain scoped conjunctions."""
import re


def sentences(text: str) -> list[str]:
    return [s.strip(' \t-•') for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])|\n+', text) if s.strip(' \t-•')]


def extract_claims(text: str) -> list[str]:
    claims = []
    for sentence in sentences(text):
        if re.search(r'\b(if|unless|except|only|provided|when|either|neither|or|not|no|must|may|can|all|every|until|while|although|because|before|after|subject to|up to|at least|at most|within|during|unless|depending on|for eligible|for members|for orders|in case|excepting|without|with proof)\b', sentence, re.IGNORECASE):
            claims.append(sentence)
            continue
        parts = re.split(r';\s*|\s+(?:and|but)\s+(?=(?:the |a |an )?[\w-]+\s+(?:is|are|has|have|costs|includes|can|may|must)\b)', sentence)
        for part in parts:
            # Shared subject with a small set of unambiguous finite verbs.
            match = re.fullmatch(r'(.+?)\s+(costs|includes|offers|supports)\s+(.+?)\s+and\s+((?:costs|includes|offers|supports)\s+.+)', part)
            if match:
                subject, verb, obj, tail = match.groups()
                claims.extend([f'{subject} {verb} {obj}', f'{subject} {tail}'])
            else:
                claims.append(part)
    return claims

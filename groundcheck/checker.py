"""Public API and evidence aggregation."""
from dataclasses import asdict, dataclass

from sklearn.feature_extraction.text import TfidfVectorizer

from .claims import extract_claims
from .verification import compare, tokens

VERDICTS = ('SUPPORTED', 'UNSUPPORTED', 'CONTRADICTED', 'OFF_TOPIC')


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    evidence: list[str]
    explanation: str


@dataclass
class GroundingResult:
    grounding_score: float | None
    total_claims: int
    summary: dict[str, int]
    claims: list[ClaimResult]
    missing_required_facts: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def check_grounding(reference: str, answer: str, required_facts: list[str] | None = None) -> GroundingResult:
    evidence = extract_claims(reference)
    claims = extract_claims(answer)
    vectorizer = TfidfVectorizer(analyzer=lambda s: list(tokens(s)))
    matrix = vectorizer.fit_transform(evidence) if evidence and any(tokens(s) for s in evidence) else None
    results = []
    for claim in claims:
        scores = (matrix @ vectorizer.transform([claim]).T).toarray().ravel() if matrix is not None else []
        ranked = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
        # Examine every evidence unit for conflicts, not just the top hit.
        checked = [(i, *compare(claim, evidence[i])) for i in ranked]
        support = [i for i, v, _ in checked if v == 'SUPPORTED']
        conflict = [i for i, v, _ in checked if v == 'CONTRADICTED']
        if support and conflict:
            verdict, why, ids = 'UNSUPPORTED', 'Reference contains conflicting statements.', support + conflict
        elif support or conflict:
            ids = support or conflict
            _, verdict, why = next(row for row in checked if row[0] == ids[0])
        else:
            ids = [i for i in ranked if scores[i] > 0][:3]
            verdict = 'UNSUPPORTED' if ids or not evidence else 'OFF_TOPIC'
            why = 'No sufficient evidence for the complete claim.' if verdict == 'UNSUPPORTED' else 'No normalized token overlap with reference.'
        results.append(ClaimResult(claim, verdict, [evidence[i] for i in ids], why))
    summary = {v: sum(r.verdict == v for r in results) for v in VERDICTS}
    missing = [f for f in required_facts or [] if not any(r.verdict == 'SUPPORTED' and compare(f, r.claim)[0] == 'SUPPORTED' for r in results)]
    return GroundingResult(round(100 * summary['SUPPORTED'] / len(results), 2) if results else None, len(results), summary, results, missing)

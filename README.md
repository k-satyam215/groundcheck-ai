# GroundCheck AI

A local claim-level grounding checker for AI answers against a supplied reference. It checks textual evidence, not truth in the outside world. No API keys, model downloads or network calls are needed at runtime.

## Quick start

Python 3.10+; from the repository root:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m groundcheck --demo
```

## Usage

```sh
python -m groundcheck --reference "The fee is 20 USD." --answer "The fee is 30 USD." --json
python -m groundcheck --reference-file reference.txt --answer-file answer.txt
python -m groundcheck --demo --json
```

Python API:

```python
from groundcheck import check_grounding
result = check_grounding("The fee is 20 USD.", "The fee is 30 USD.")
print(result.to_dict())
```

The example produces `CONTRADICTED`, evidence `The fee is 20 USD.`, and a grounding score of 0. The demo includes fully supported, unsupported and mixed answers (100, 0 and 50 respectively). Supply `required_facts=[...]` to the API or repeat `--required-fact` in the CLI to identify facts not matched by supported answer claims.

## Architecture and methodology

`claims` segments sentences and selected compound clauses while retaining common scope markers. `verification` normalizes text, a small alias vocabulary and week/day units. `checker` ranks evidence using TF-IDF, then compares every evidence unit for support or explicit conflict. Ordered normalized token equality is required for support; similarity alone never establishes it. Single aligned numerical differences and simple explicit negation can indicate contradiction. Conflicting detected evidence causes abstention. No overlap is classified as off-topic (a lexical proxy). Other uncertain cases are unsupported. The score is 100 × supported / extracted claims, or null for an empty answer; it is not a probability.

## Optional dashboard

```sh
python -m pip install -e ".[ui]"
streamlit run app.py
```

## Tests

```sh
python -m pytest -q
ruff check .
```

## Limitations

Lexical heuristics cannot guarantee semantic entailment. Complex paraphrases, implicit reasoning, multi-sentence dependencies, coreference, punctuation, nested clauses and policy exceptions can defeat the checker. It does not infer eligibility from a shorter return interval; differing `within` bounds abstain, while aligned exact window descriptions can contradict. Conditional statements are retained rather than reasoned over. Contradiction detection only covers narrow patterns, and conflicting paraphrases can be missed. Permission aliases are restricted to selected action verbs but can still conflate ability and permission. Off-topic detection may miss unrelated claims sharing common words or misclassify unfamiliar paraphrases. Required-fact matching is similarly conservative. This is an assessment prototype, not a production fact checker.

Future improvement: add an optional locally hosted NLI model with an adversarial evaluation set, preserving deterministic checks for quantities and qualifiers.

## License

MIT. The optional dashboard integration test is skipped when Streamlit is not installed. Demo fixtures are bundled with the installed package.

import argparse
import json
from pathlib import Path

from .checker import check_grounding


def main() -> None:
    parser = argparse.ArgumentParser(description='Check claim grounding locally.')
    for name in ('reference', 'answer'):
        group = parser.add_mutually_exclusive_group()
        group.add_argument('--' + name)
        group.add_argument('--' + name + '-file', type=Path)
    parser.add_argument('--demo', action='store_true')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--required-fact', action='append')
    args = parser.parse_args()
    if args.demo:
        from importlib.resources import files

        fixtures = json.loads(files('examples').joinpath('cases.json').read_text(encoding='utf-8'))
        cases = [(case['reference'], case['answer']) for case in fixtures]
    else:
        try:
            values = [getattr(args, n) if getattr(args, n) is not None else getattr(args, n + '_file').read_text(encoding='utf-8') for n in ('reference', 'answer')]
        except (AttributeError, OSError) as exc:
            parser.error(f'Provide readable reference and answer inputs: {exc}')
        cases = [tuple(values)]
    results = [check_grounding(r, a, args.required_fact).to_dict() for r, a in cases]
    if args.json:
        print(json.dumps(results if args.demo else results[0], indent=2, ensure_ascii=False))
    else:
        for result in results:
            print(f"Grounding score: {result['grounding_score']}")
            for row in result['claims']:
                print(f"{row['verdict']}: {row['claim']}\n  {row['explanation']}\n  Evidence: {' | '.join(row['evidence'])}")

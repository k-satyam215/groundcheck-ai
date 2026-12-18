import json
import subprocess
import sys


def test_demo():
    result = subprocess.check_output([sys.executable, '-m', 'groundcheck', '--demo', '--json'], text=True)
    assert [r['grounding_score'] for r in json.loads(result)] == [100, 0, 50]


def test_files(tmp_path):
    path = tmp_path / 'text.txt'
    path.write_text('The fee is $20.', encoding='utf-8')
    result = subprocess.check_output([sys.executable, '-m', 'groundcheck', '--reference-file', str(path), '--answer-file', str(path), '--json'], text=True)
    assert json.loads(result)['grounding_score'] == 100

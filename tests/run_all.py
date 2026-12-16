"""Run the RC2 validation suites with the current Python, from any working directory."""
from pathlib import Path
import os
import re
import subprocess
import sys
import platform
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
# Fixed regression counts prevent an accidentally empty or reduced suite from passing.
SUITES = (
    ('Main XML', 'validate_mldg.py', 0, r'OK: XSD and v1\.0-rc1 semantic checks passed'),
    ('Domain regression', 'run_tests.py', 276, r'^276/276 tests passed\s*$'),
    ('Impact analysis', 'test_impact_analysis.py', 43, r'^Ran 43 tests\b'),
    ('DMMM import', 'check_core_import.py', 3, r'^3/3 ancillary checks passed\s*$'),
    ('DMMM regression', 'validate.py', 15, r'^15/15 tests passed\s*$'),
    ('RC1 hardening', 'test_hardening.py', 23, r'^Ran 23 tests\b'),
)


def main():
    results, logs = [], []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8')
    for name, script, count, marker in SUITES:
        try:
            proc = subprocess.run([sys.executable, str(ROOT / 'tests' / script)], cwd=ROOT,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding='utf-8', errors='replace', env=env)
            output = proc.stdout
            passed = proc.returncode == 0 and re.search(marker, output, re.M) is not None
            if script.startswith('test_'):
                passed = passed and re.search(r'^OK\s*$', output, re.M) is not None
            status = f'exit={proc.returncode}'
        except OSError as exc:
            output, passed, status = str(exc), False, 'launch error'
        result = f'{"PASS" if passed else "FAIL"} | {name} | {str(count)+" checks" if count else "baseline"} | {status}'
        results.append((bool(passed), count, result))
        logs.append(f'\n--- {script} ---\n{output.rstrip()}\n')
        print(result, flush=True)
    all_pass = all(p for p, _, _ in results)
    total = sum(n for _, n, _ in results)
    # Only whole suites count here; on failure this is NOT a per-case pass count.
    summary = (f'{total}/{total} tests and controls passed (main XML also passed)' if all_pass else
               f'FAIL: {sum(p for p, _, _ in results)}/{len(results)} suites passed; see individual logs')
    header = [f'MLDG-MM v1.0-RC2 | Python {platform.python_version()} | lxml {".".join(map(str, etree.LXML_VERSION[:3]))}',
              'Counts can overlap; baseline main XML is not added to 360.']
    (ROOT / 'tests' / 'final_test_results.txt').write_text('\n'.join(header + [r for _, _, r in results] + [summary] + logs)+'\n', encoding='utf-8')
    print(summary)
    print('Report: tests/final_test_results.txt')
    return 0 if all_pass else 1


if __name__ == '__main__':
    raise SystemExit(main())

from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
from xml_common import NS, parser, parse_checked, dmmm_checks
SCHEMA = etree.XMLSchema(etree.parse(str(ROOT / 'DMMM_Core.xsd'), parser()))


def semantic_checks(doc):
    dmmm_checks(doc.getroot(), 'DMMM-SEM')


def validate_file(path):
    try:
        doc = parse_checked(path, 'd', 'DMMMMetadata')
    except (etree.XMLSyntaxError, OSError, ValueError) as exc:
        return False, 'XML', str(exc)
    if not SCHEMA.validate(doc):
        return False, 'XSD', str(SCHEMA.error_log.last_error)
    try:
        semantic_checks(doc)
    except ValueError as exc:
        return False, 'SEMANTIC', str(exc)
    return True, 'OK', 'Validated with XSD and supplementary business rules'


def main():
    cases = [(ROOT / 'DMMM_Valid.xml', True), (ROOT / 'DMMM_Valid_With_ValueCheck.xml', True)]
    cases += [(p, False) for p in sorted((ROOT / 'tests').glob('Invalid_*.xml'))]
    passed = 0
    report = []
    for path, expected in cases:
        actual, layer, message = validate_file(path)
        ok = actual == expected
        passed += ok
        line = f"{'PASS' if ok else 'FAIL'} | {path.name} | expected={'accept' if expected else 'reject'} | actual={'accept' if actual else 'reject'} | layer={layer} | {message}"
        report.append(line)
        print(line)
    summary = f'{passed}/{len(cases)} tests passed'
    print(summary)
    (ROOT / 'tests' / 'test_results.txt').write_text('\n'.join(report + [summary]) + '\n', encoding='utf-8')
    return 0 if passed == len(cases) else 1


if __name__ == '__main__':
    raise SystemExit(main())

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
    # Preserve the existing CLI while running the generated DMMM regression suite.
    from test_dmmm import main as run_dmmm_tests
    return run_dmmm_tests(validate_file, SCHEMA)


if __name__ == '__main__':
    raise SystemExit(main())

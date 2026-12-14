from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
NS = {'d': 'https://example.org/dmmm'}
SCHEMA = etree.XMLSchema(etree.parse(str(ROOT / 'DMMM_Core.xsd')))


def semantic_checks(doc):
    entities = {
        e.findtext('d:EntityIdentifier', namespaces=NS): {
            a.findtext('d:AttributeIdentifier', namespaces=NS)
            for a in e.findall('d:Attribute', namespaces=NS)
        }
        for e in doc.findall('.//d:Entity', namespaces=NS)
    }
    for item in doc.findall('.//d:DataModelAttribute', namespaces=NS):
        ent = item.findtext('d:EntityIdentifier', namespaces=NS)
        attr = item.findtext('d:AttributeIdentifier', namespaces=NS)
        if attr not in entities.get(ent, set()):
            raise ValueError(f'DATA_MODEL_ATTRIBUTE refers to missing {ent}.{attr}')

    for domain in doc.findall('.//d:Domain', namespaces=NS):
        ent = domain.findtext('d:ValueCheckingEntityIdentifier', namespaces=NS)
        attr = domain.findtext('d:ValueCheckingAttributeIdentifier', namespaces=NS)
        # XSD also ensures these fields occur together; duplicated here to clarify the rule.
        if (ent is None) != (attr is None):
            raise ValueError('Value checking entity and attribute must occur together')
        if ent is not None and attr not in entities.get(ent, set()):
            raise ValueError(f'DOMAIN value checking refers to missing {ent}.{attr}')

    for rel in doc.findall('.//d:Relationship', namespaces=NS):
        dependent_min = int(rel.findtext('d:DependentCardinalityMinimum', namespaces=NS))
        dependent_max = rel.findtext('d:DependentCardinalityMaximum', namespaces=NS)
        if dependent_max is not None and dependent_min > int(dependent_max):
            raise ValueError('Dependent cardinality minimum exceeds maximum')


def validate_file(path):
    try:
        doc = etree.parse(str(path))
    except etree.XMLSyntaxError as exc:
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

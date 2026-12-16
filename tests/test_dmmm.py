"""DMMM regression: reproduce the 13 legacy negative XML fixtures from RC1 samples.
All generated XML is temporary; the two valid samples are never modified.
"""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from lxml import etree
from xml_common import NS, parser

ROOT = Path(__file__).resolve().parent.parent
BASE = 'DMMM_Valid.xml'
VALUE_CHECK = 'DMMM_Valid_With_ValueCheck.xml'


@dataclass(frozen=True)
class Case:
    name: str
    base: str
    xpath: str
    operation: str
    replacement: str | None
    layer: str
    expected_detail: str


# Names and mutations preserved from the original Invalid_*.xml files.
# An old name containing "Semantic" actually tests an XSD requirement.
CASES = (
    Case('Invalid_CardinalitySemantic', BASE, 'd:Relationship/d:DependentCardinalityMinimum', 'set', '200', 'SEMANTIC', 'DMMM-SEM: DMMM dependent cardinality min exceeds max'),
    Case('Invalid_DomainValueCheckSemantic', BASE, 'd:Domain[d:DomainIdentifier="NONNEGATIVE_DECIMAL"]', 'append_check_entity', 'CUSTOMER', 'XSD', 'ValueCheckingAttributeIdentifier'),
    Case('Invalid_DuplicateEntity', BASE, 'd:Entity[d:EntityIdentifier="ORDER"]/d:EntityIdentifier', 'set', 'CUSTOMER', 'XSD', 'EntityKey'),
    Case('Invalid_MissingAttribute', BASE, 'd:Entity[d:EntityIdentifier="ORDER"]/d:Attribute', 'remove_all', None, 'XSD', 'Attribute'),
    Case('Invalid_MissingOwner', BASE, 'd:DataModel/d:DataModelOwner', 'remove', None, 'XSD', 'DataModelOwner'),
    Case('Invalid_PartialValueCheck_XSD', VALUE_CHECK, 'd:Domain[d:DomainIdentifier="ID_DOMAIN"]/d:ValueCheckingAttributeIdentifier', 'remove', None, 'XSD', 'ValueCheckingAttributeIdentifier'),
    Case('Invalid_UnknownAttributeSemantic', BASE, 'd:DataModelAttribute/d:AttributeIdentifier', 'set', 'missing_feature', 'SEMANTIC', 'DMMM-SEM: DMMM model attribute missing: CUSTOMER.missing_feature'),
    Case('Invalid_UnknownDomain', BASE, 'd:Entity[d:EntityIdentifier="CUSTOMER"]/d:Attribute[d:AttributeIdentifier="total_spending"]/d:DomainIdentifier', 'set', 'NOT_EXISTS', 'XSD', 'AttributeToDomain'),
    Case('Invalid_UnknownModel', BASE, 'd:DataModelEntity/d:DataModelIdentifier', 'set', 'UNKNOWN_MODEL', 'XSD', 'ModelEntityToModel'),
    Case('Invalid_UnknownModelEntity', BASE, 'd:DataModelAttribute/d:EntityIdentifier', 'set', 'ORDER', 'XSD', 'ModelAttributeToModelEntity'),
    Case('Invalid_UnknownRelationshipEntity', BASE, 'd:Relationship/d:DependentEntityIdentifier', 'set', 'INVOICE', 'XSD', 'RelationshipToDependent'),
    Case('Invalid_UnknownType', BASE, 'd:Domain[d:DomainIdentifier="NONNEGATIVE_DECIMAL"]/d:AttributeTypeIdentifier', 'set', 'UNKNOWN', 'XSD', 'DomainToType'),
    Case('Invalid_UnknownValueCheckingAttribute', VALUE_CHECK, 'd:Domain[d:DomainIdentifier="ID_DOMAIN"]/d:ValueCheckingAttributeIdentifier', 'set', 'bogus', 'SEMANTIC', 'DMMM-SEM: DMMM value-check attribute missing'),
)


def generate(case, destination):
    doc = etree.parse(str(ROOT / case.base), parser())
    nodes = doc.getroot().xpath(case.xpath, namespaces=NS)
    expected_count = 2 if case.operation == 'remove_all' else 1
    if len(nodes) != expected_count:
        raise AssertionError(f'{case.name}: expected {expected_count} mutation targets, got {len(nodes)}')
    for node in nodes:
        if case.operation == 'set':
            if node.text == case.replacement:
                raise AssertionError(f'{case.name}: mutation would be a no-op')
            node.text = case.replacement
        elif case.operation in ('remove', 'remove_all'):
            node.getparent().remove(node)
        elif case.operation == 'append_check_entity':
            if node.find('d:ValueCheckingEntityIdentifier', NS) is not None:
                raise AssertionError(f'{case.name}: value-check already present')
            etree.SubElement(node, '{' + NS['d'] + '}ValueCheckingEntityIdentifier').text = case.replacement
        else:
            raise AssertionError(f'Unknown mutation: {case.operation}')
    path = Path(destination) / (case.name + '.xml')
    doc.write(str(path), encoding='UTF-8', xml_declaration=True)
    return path


def case_by_name(name):
    return next(case for case in CASES if case.name == name)


def xsd_detail_matches(case, errors):
    if case.operation in ('remove', 'remove_all', 'append_check_entity'):
        # A missing required child, not an arbitrary validation error.
        return any(e.type_name == 'SCHEMAV_ELEMENT_CONTENT' and 'Missing child element' in e.message
                   and ('}' + case.expected_detail) in e.message for e in errors)
    if case.name == 'Invalid_DuplicateEntity':
        return any(e.type_name == 'SCHEMAV_CVC_IDC' and 'Duplicate key-sequence' in e.message
                   and case.expected_detail in e.message for e in errors)
    return any(e.type_name == 'SCHEMAV_CVC_IDC' and 'No match found' in e.message
               and case.expected_detail in e.message for e in errors)


def main(validator=None, schema=None):
    if validator is None or schema is None:
        from validate import validate_file, SCHEMA
        validator, schema = validate_file, SCHEMA
    lines = []
    passed = 0
    with TemporaryDirectory(prefix='dmmm-tests-') as tmp:
        for name in (BASE, VALUE_CHECK):
            ok, layer, msg = validator(ROOT / name)
            match = ok and layer == 'OK'
            passed += match
            lines.append(f'{"PASS" if match else "FAIL"} | {name} | expected=OK actual={layer} | {msg}')
        for case in CASES:
            path = generate(case, tmp)
            ok, layer, msg = validator(path)
            # The validator reports the last XSD error; check the whole error log
            # for the intended key/required child, including multi-error cases.
            if case.layer == 'XSD':
                detail = xsd_detail_matches(case, schema.error_log)
            else:
                detail = msg == case.expected_detail
            match = not ok and layer == case.layer and detail
            passed += match
            lines.append(f'{"PASS" if match else "FAIL"} | {path.name} | expected={case.layer} actual={layer} | expected_detail={case.expected_detail} | detail_match={detail} | {msg}')
    total = 2 + len(CASES)
    lines.append(f'{passed}/{total} tests passed')
    print('\n'.join(lines))
    (ROOT / 'tests' / 'test_results.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return 0 if passed == total else 1


if __name__ == '__main__':
    raise SystemExit(main())

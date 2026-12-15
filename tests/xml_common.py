"""Shared XML reading and DMMM semantic checks for standalone and embedded records."""
import re
from lxml import etree

NS = {'ml': 'https://example.org/mldg-mm', 'd': 'https://example.org/dmmm'}


def parser():
    return etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)


def token(value):
    return re.sub(r'[\x20\t\r\n]+', ' ', value).strip(' ')


def simple_text(node):
    """XML string value includes text on both sides of comments and PIs."""
    return None if node is None else node.xpath('string(.)')


def value(node, name, prefix='ml'):
    text = simple_text(node.find(prefix + ':' + name, NS)) if node is not None else None
    return None if text is None else token(text)


def references(node, name, prefix='ml'):
    return [token(simple_text(n)) for n in node.findall(prefix + ':' + name, NS)]


def parse_checked(path, prefix, localname):
    doc = etree.parse(str(path), parser())
    if doc.docinfo.doctype:
        raise ValueError('DOCTYPE not allowed')
    expected = '{' + NS[prefix] + '}' + localname
    if doc.getroot().tag != expected:
        raise ValueError(f'Invalid document root: expected {expected}, got {doc.getroot().tag}')
    return doc


def require(condition, rule, message):
    if not condition:
        raise ValueError(f'{rule}: {message}')


def dmmm_checks(node, rule='BR-05'):
    """Shared DMMM rules. Call after XSD validation; scope is one DMMMMetadata."""
    def dval(n, key):
        return value(n, key, 'd')
    # Mandatory descriptions and relationship phrase, plus descriptions when supplied.
    required = {'AttributeTypeDescription', 'DomainDescription', 'GlobalEntityDescription',
                'GlobalAttributeDescription', 'DataModelDescription', 'RelationshipVerbalPhrase',
                'RelationshipDescription', 'DataModelEntityDescription', 'DataModelAttributeDescription'}
    for element in node.iter():
        if isinstance(element.tag, str) and etree.QName(element).namespace == NS['d'] and etree.QName(element).localname in required:
            require(bool(token(simple_text(element))), rule, f'DMMM blank definition: {etree.QName(element).localname}')
    entities = {dval(e, 'EntityIdentifier'): {dval(a, 'AttributeIdentifier') for a in e.findall('d:Attribute', NS)} for e in node.findall('d:Entity', NS)}
    for m in node.findall('d:DataModelAttribute', NS):
        ent, attr = dval(m, 'EntityIdentifier'), dval(m, 'AttributeIdentifier')
        require(attr in entities.get(ent, set()), rule, f'DMMM model attribute missing: {ent}.{attr}')
    for d in node.findall('d:Domain', NS):
        ent, attr = dval(d, 'ValueCheckingEntityIdentifier'), dval(d, 'ValueCheckingAttributeIdentifier')
        require((ent is None) == (attr is None), rule, 'DMMM value-check pair incomplete')
        require(ent is None or attr in entities.get(ent, set()), rule, 'DMMM value-check attribute missing')
    for rel in node.findall('d:Relationship', NS):
        lo, hi = dval(rel, 'DependentCardinalityMinimum'), dval(rel, 'DependentCardinalityMaximum')
        require(hi is None or int(lo) <= int(hi), rule, 'DMMM dependent cardinality min exceeds max')
    models = {dval(m, 'DataModelIdentifier') for m in node.findall('d:DataModel', NS)}
    members = {tuple(dval(m, k) for k in ('DataModelIdentifier', 'EntityIdentifier', 'AttributeIdentifier')) for m in node.findall('d:DataModelAttribute', NS)}
    return models, members

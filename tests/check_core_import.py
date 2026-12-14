"""Extra smoke checks for the unchanged DMMM dependency (not part of the 47 fixtures)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copy2
from lxml import etree
from validate_mldg import ROOT, parser


def main():
    core = etree.XMLSchema(etree.parse(str(ROOT/'DMMM_Core.xsd'), parser()))
    lines = []
    for name in ('DMMM_Valid.xml','DMMM_Valid_With_ValueCheck.xml'):
        if not core.validate(etree.parse(str(ROOT/name), parser())):
            raise AssertionError(str(core.error_log.last_error))
        lines.append(f'PASS | {name} | original DMMM XSD validation')
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)/'MLDG_MM.xsd'
        copy2(ROOT/'MLDG_MM.xsd', dest)
        try:
            etree.XMLSchema(etree.parse(str(dest), parser()))
        except etree.XMLSchemaParseError as exc:
            if 'IdentifierType' not in str(exc):
                raise
            lines.append('PASS | missing DMMM_Core.xsd | domain compilation fails: unresolved imported IdentifierType')
        else:
            raise AssertionError('Domain schema should require DMMM_Core.xsd')
    lines.append('3/3 ancillary checks passed')
    print('\n'.join(lines))
    (ROOT/'tests'/'core_import_checks.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__':main()

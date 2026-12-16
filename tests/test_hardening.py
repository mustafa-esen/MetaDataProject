"""RC1 audit regression tests. All mutations use temporary files; never change source XML."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from lxml import etree as E
import validate as core
import validate_mldg as ml
from xml_common import NS, value
import sys
sys.path.insert(0, str(ml.ROOT))
from impact_analysis import ImpactAnalyzer, load_validated

ROOT = ml.ROOT
D = ROOT / 'DMMM_Valid.xml'
M = ROOT / 'MLDG_MM_Example.xml'

def node(doc, kind, ident):
    keys = {'DMMMSnapshot':'Snapshot', 'MLArtifact':'Artifact', 'QualityAssessment':'Assessment', 'GovernancePolicy':'Policy', 'PolicyDecision':'Decision', 'MLEvent':'Event'}
    return next(n for n in doc.getroot().findall('ml:'+kind, NS) if ml.val(n,keys[kind]+'Identifier') == ident)

def field(n, key):
    return n.find('ml:'+key, NS)

def split(n, i, pi=False):
    text=n.text
    n.text=text[:i]
    child=E.ProcessingInstruction('example','data') if pi else E.Comment('ordinary comment')
    n.append(child)
    child.tail=text[i:]

def rehash(s):
    field(s,'SHA256').text=ml.snapshot_digest(s.find('d:DMMMMetadata',NS))

class HardeningTests(unittest.TestCase):
    def probe(self, path, mutation, validator, expected, rule=None):
        doc=E.parse(str(path), ml.parser())
        mutation(doc)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'test.xml';doc.write(str(p),encoding='UTF-8',xml_declaration=True)
            ok,layer,msg=validator(p)
            self.assertEqual(layer,expected,msg);self.assertEqual(ok,expected=='OK',msg)
            if rule:self.assertTrue(msg.startswith(rule),msg)
    def test_wrong_domain_root(self):
        from test_dmmm import case_by_name, generate
        with tempfile.TemporaryDirectory() as tmp:
            invalid = generate(case_by_name('Invalid_UnknownAttributeSemantic'), tmp)
            for p in (D, invalid):
                with self.subTest(path=p.name):
                    self.assertEqual(ml.validate_file(p)[1],'XML')
                    with self.assertRaisesRegex(ValueError,'Invalid document root'):load_validated(p)
    def test_wrong_core_root(self):
        self.assertEqual(core.validate_file(M)[1],'XML')
    def test_wrong_namespace(self):
        self.probe(M,lambda d:setattr(d.getroot(),'tag','{urn:wrong}MLDGMetadata'),ml.validate_file,'XML','Invalid document root')
    def test_doctype_core(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'d.xml';p.write_bytes(b'<!DOCTYPE dmmm:DMMMMetadata []>\n'+E.tostring(E.parse(str(D)).getroot()))
            self.assertEqual(core.validate_file(p)[1:3],('XML','DOCTYPE not allowed'))
    def test_blank_core_definitions(self):
        for key in ('GlobalEntityDescription','GlobalAttributeDescription','AttributeTypeDescription','DomainDescription','DataModelDescription','RelationshipVerbalPhrase','RelationshipDescription'):
            with self.subTest(field=key):self.probe(D,lambda d,k=key:setattr(d.find('.//d:'+k,NS),'text',' \t '),core.validate_file,'SEMANTIC','DMMM-SEM: DMMM blank definition')
    def test_blank_optional_definition_when_present(self):
        self.probe(D,lambda d:setattr(d.find('.//d:DataModelAttributeDescription',NS),'text',' '),core.validate_file,'SEMANTIC','DMMM-SEM: DMMM blank definition')
    def test_blank_embedded_definition(self):
        def mutate(d):
            s=node(d,'DMMMSnapshot','S1');s.find('.//d:GlobalEntityDescription',NS).text=' ';rehash(s)
        self.probe(M,mutate,ml.validate_file,'SEMANTIC','BR-05: DMMM blank definition')
    def test_core_normalization(self):
        self.probe(D,lambda d:setattr(d.find('.//d:DataModelAttribute/d:AttributeIdentifier',NS),'text','  total_spending \t '),core.validate_file,'OK')
    def test_embedded_normalization(self):
        def mutate(d):
            s=node(d,'DMMMSnapshot','S1');s.find('.//d:DataModelAttribute/d:AttributeIdentifier',NS).text='  total_spending  ';rehash(s)
        self.probe(M,mutate,ml.validate_file,'OK')
    def test_comment_core(self):
        self.probe(D,lambda d:split(d.find('.//d:DataModelAttribute/d:AttributeIdentifier',NS),2),core.validate_file,'OK')
    def test_pi_core(self):
        self.probe(D,lambda d:split(d.find('.//d:DataModelAttribute/d:AttributeIdentifier',NS),2,True),core.validate_file,'OK')
    def test_comment_domain(self):
        self.probe(M,lambda d:split(d.find('.//ml:MLEvent/ml:ArtifactRef',NS),2),ml.validate_file,'OK')
    def test_pi_domain(self):
        self.probe(M,lambda d:split(d.find('.//ml:MLEvent/ml:ArtifactRef',NS),2,True),ml.validate_file,'OK')
    def test_correct_numerator_comment(self):
        self.probe(M,lambda d:split(field(node(d,'QualityAssessment','QA_COMP_001'),'Numerator'),2),ml.validate_file,'OK')
    def test_correct_numerator_pi(self):
        self.probe(M,lambda d:split(field(node(d,'QualityAssessment','QA_COMP_001'),'Numerator'),2,True),ml.validate_file,'OK')
    def test_wrong_numerator_comment(self):
        def mutate(d):
            a=node(d,'QualityAssessment','QA_COMP_002');split(field(a,'Numerator'),1);field(a,'MeasuredValue').text='0.009'
        self.probe(M,mutate,ml.validate_file,'SEMANTIC','BR-11:')
    def test_wrong_numerator_pi(self):
        def mutate(d):
            a=node(d,'QualityAssessment','QA_COMP_002');split(field(a,'Numerator'),1,True);field(a,'MeasuredValue').text='0.009'
        self.probe(M,mutate,ml.validate_file,'SEMANTIC','BR-11:')
    def test_repeated_governance_refs(self):
        def mutate(d):
            for n in node(d,'GovernancePolicy','POL_DS_V1').findall('ml:RuleRef',NS):split(n,2)
            for n in node(d,'PolicyDecision','DEC_001').findall('ml:AssessmentRef',NS):split(n,3,True)
        self.probe(M,mutate,ml.validate_file,'OK')
    def test_analysis_same_with_comments_and_pi(self):
        d=E.parse(str(M),ml.parser())
        for n in node(d,'GovernancePolicy','POL_DS_V1').findall('ml:RuleRef',NS):split(n,2)
        for n in node(d,'PolicyDecision','DEC_001').findall('ml:AssessmentRef',NS):split(n,3,True)
        s=node(d,'DMMMSnapshot','S1');split(s.find('.//d:GlobalEntityDescription',NS),2,True);rehash(s)
        split(d.find('.//ml:MLEvent/ml:ArtifactRef',NS),2)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'m.xml';d.write(str(p),encoding='UTF-8');self.assertEqual(ImpactAnalyzer(load_validated(p)).dataset('DS_V1','DS_V2'),ImpactAnalyzer(load_validated(M)).dataset('DS_V1','DS_V2'))
    def test_future_snapshot(self):
        # Keep snapshot family version order valid; isolate the new binding-time rule.
        self.probe(M,lambda d:setattr(field(node(d,'DMMMSnapshot','S1'),'CreatedAt'),'text','2026-12-02T08:00:00Z'),ml.validate_file,'SEMANTIC','RC1-LC-01:')
    def test_snapshot_equal_time(self):
        self.probe(M,lambda d:setattr(field(node(d,'DMMMSnapshot','S1'),'CreatedAt'),'text','2026-12-01T08:30:00Z'),ml.validate_file,'OK')
    def test_separate_order_domain(self):
        for p in (D,ROOT/'DMMM_Valid_With_ValueCheck.xml'):
            d=E.parse(str(p));order=d.xpath('//d:Entity[d:EntityIdentifier="ORDER"]/d:Attribute[d:AttributeIdentifier="order_id"]/d:DomainIdentifier',namespaces=NS)[0];self.assertEqual(order.text,'ORDER_ID_DOMAIN')
            self.assertEqual(core.validate_file(p)[1],'OK')
    def test_baseline_report(self):
        expected=json.loads((ROOT/'docs/MLDG_MM_v0.6_Example_Impact.json').read_text());self.assertEqual(ImpactAnalyzer(load_validated(M)).dataset('DS_V1','DS_V2'),expected)

if __name__=='__main__':unittest.main(verbosity=2)

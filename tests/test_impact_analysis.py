"""v0.6 impact analysis tests; no persistent XML fixtures."""
import contextlib
import io
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from lxml import etree as E

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from impact_analysis import ImpactAnalyzer, load_validated, main, representation, NS, val
from validate_mldg import snapshot_digest

M=NS['ml']; D=NS['d']; SAMPLE=ROOT/'MLDG_MM_Example.xml'

def node(doc, kind, key, value):
    return next(n for n in doc.getroot().findall('ml:'+kind,NS) if val(n,key)==value)
def setv(n,k,v):n.find('ml:'+k,NS).text=v
def add(n,k,v):E.SubElement(n,'{'+M+'}'+k).text=v
def ids(rows):return {r['id'] for r in rows}
def change(report,logical='LF_SPEND'):return next(c for c in report['changes'] if c.get('logical_field')==logical)

class ImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=load_validated(SAMPLE); cls.an=ImpactAnalyzer(cls.doc)
        cls.report=cls.an.dataset('DS_V1','DS_V2'); cls.spend=change(cls.report); cls.cid=change(cls.report,'LF_ID')

    def mutated(self, mutate):
        doc=deepcopy(self.doc); mutate(doc)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'test.xml'; doc.write(str(p),encoding='UTF-8',xml_declaration=True)
            return ImpactAnalyzer(load_validated(p))

    def test_01_two_changed_fields(self):self.assertEqual({c['logical_field'] for c in self.report['changes']},{'LF_ID','LF_SPEND'})
    def test_02_representation_changes(self):
        self.assertEqual(self.spend['field_differences']['DatatypeName'],{'old':'DECIMAL','new':'STRING'})
        self.assertEqual(self.spend['field_differences']['Precision'],{'old':12,'new':None})
        self.assertEqual(self.spend['field_differences']['Scale'],{'old':2,'new':None})
    def test_03_description_not_type(self):
        self.assertEqual(self.cid['field_differences'],{})
        self.assertIn('entity.GlobalEntityDescription',self.cid['source_definition_changes'][0]['differences'])
    def test_04_old_model_only(self):
        self.assertEqual({x['id'] for x in self.spend['old_impact']['artifacts'] if x['kind']=='TRAINED_MODEL'},{'MODEL_V1'})
    def test_05_new_model_only(self):
        self.assertEqual({x['id'] for x in self.spend['new_impact']['artifacts'] if x['kind']=='TRAINED_MODEL'},{'MODEL_V2'})
    def test_06_expected_type(self):
        u=self.spend['old_impact']['usages'][0];self.assertEqual((u['role'],u['recorded_type_check'],u['proposed_type_check']),('FEATURE','MATCH','MISMATCH'))
    def test_07_cast_and_path(self):
        imp=self.spend['new_impact'];m=next(m for m in imp['mappings'] if m['id']=='MAP_SPEND_PREP');self.assertEqual(m['transformation'],'CAST')
        u=next(u for u in imp['usages'] if u['id']=='USE_SPEND_TRAIN2');self.assertIn('MAPPING:MAP_SPEND_PREP',u['path']);self.assertEqual(u['recorded_type_check'],'MATCH')
    def test_08_complete_exclusion(self):
        imp=self.cid['old_impact'];self.assertNotIn('TRAIN_001',ids(imp['executions']));self.assertNotIn('MODEL_V1',ids(imp['artifacts']))
        self.assertTrue(any(c['execution']=='TRAIN_001' and c['status']=='NO_RECORDED_USAGE_COMPLETE' for c in imp['coverage']))
    def test_09_new_complete_exclusion(self):self.assertNotIn('MODEL_V2',ids(self.cid['new_impact']['artifacts']))
    def test_10_unknown_not_actual(self):
        imp=self.spend['old_impact']; e=next(e for e in imp['executions'] if e['id']=='VALIDATE_001');self.assertEqual(set(e['evidence']),{'UNKNOWN_USAGE'})
    def test_11_coarse_evaluation(self):
        e=next(e for e in self.spend['new_impact']['executions'] if e['id']=='EVAL_002');self.assertIn('COARSE_POTENTIAL',e['evidence']);self.assertNotIn('DOCUMENTED_USAGE',e['evidence'])
        self.assertIn('EVAL_RESULT_002',ids(self.spend['new_impact']['artifacts']))
    def test_12_quality_context(self):
        imp=self.spend['old_impact'];self.assertEqual(ids(imp['quality_rules']),{'QR_COMP_001','QR_DOMAIN_001'});self.assertEqual({a['result'] for a in imp['quality_assessments']},{'PASS'})
    def test_13_new_quality_context(self):self.assertEqual({a['result'] for a in self.spend['new_impact']['quality_assessments']},{'PASS','FAIL'})
    def test_14_no_unrelated_field_quality(self):self.assertEqual(self.cid['old_impact']['quality_rules'],[])
    def test_15_policies(self):self.assertEqual(ids(self.spend['new_impact']['policies']),{'POL_DS_V2','POL_DS_PREP'})
    def test_16_planned_not_executed(self):
        imp=self.spend['new_impact'];d=next(d for d in imp['decisions'] if d['id']=='DEC_002');self.assertEqual((d['decision'],d['execution_status']),('REJECTED','PLANNED'));self.assertNotIn('TRAIN_RAW_003',ids(imp['executions']))
    def test_17_responsibilities(self):self.assertEqual({a['party'] for a in self.spend['old_impact']['assignments']},{'DATA_SCIENCE_TEAM','DATA_STEWARD_01','ML_ENGINEER_01'})
    def test_18_snapshot(self):
        r=self.an.snapshot('S1','S2','ML_PURCHASE_DATA','CUSTOMER','total_spending');self.assertEqual(len(r['changes']),1); c=r['changes'][0]
        self.assertEqual(c['old_impact']['fields'][0]['path'][0],'DMMM:S1/ML_PURCHASE_DATA/CUSTOMER/total_spending');self.assertIn('F_SPEND_PREP',ids(c['new_impact']['fields']))
    def test_19_unknown_source(self):
        with self.assertRaisesRegex(ValueError,'absent'):self.an.snapshot('S1','S2','ML_PURCHASE_DATA','CUSTOMER','missing')
    def test_20_unknown_dataset(self):
        with self.assertRaisesRegex(ValueError,'Unknown'):self.an.dataset('bad','DS_V2')
    def test_21_reverse_version(self):
        with self.assertRaisesRegex(ValueError,'increasing'):self.an.dataset('DS_V2','DS_V1')
    def test_22_cross_family(self):
        with self.assertRaisesRegex(ValueError,'family'):self.an.dataset('DS_V1','DS_PREP_V1')
    def test_23_model_not_dataset(self):
        with self.assertRaisesRegex(ValueError,'DATASET'):self.an.dataset('MODEL_V1','MODEL_V2')
    def test_24_snapshot_reverse(self):
        with self.assertRaisesRegex(ValueError,'increasing'):self.an.snapshot('S2','S1','ML_PURCHASE_DATA','CUSTOMER','total_spending')
    def test_25_add_field(self):
        def mutate(doc):
            f=node(doc,'DatasetField','FieldIdentifier','F_ID_V2');n=deepcopy(f);setv(n,'FieldIdentifier','F_EXTRA');setv(n,'FieldName','extra');setv(n,'LogicalFieldIdentifier','LF_EXTRA');f.addnext(n)
        c=change(self.mutated(mutate).dataset('DS_V1','DS_V2'),'LF_EXTRA');self.assertEqual(c['kind'],'ADDED');self.assertEqual(c['old_impact']['fields'],[]);self.assertEqual(ids(c['new_impact']['fields']),{'F_EXTRA'})
    def test_26_remove_field(self):
        def mutate(doc):
            for kind,key,v in [('DatasetField','FieldIdentifier','F_ID_V1'),('DatasetMapping','MappingIdentifier','MAP_ID_V1')]:
                n=node(doc,kind,key,v);n.getparent().remove(n)
        c=change(self.mutated(mutate).dataset('DS_V1','DS_V2'),'LF_ID');self.assertEqual(c['kind'],'ADDED');self.assertIsNone(c['old_field'])
    def test_27_removed_old_field(self):
        def mutate(doc):
            f=node(doc,'DatasetField','FieldIdentifier','F_ID_V1');n=deepcopy(f);setv(n,'FieldIdentifier','F_OLD_ONLY');setv(n,'FieldName','old_only');setv(n,'LogicalFieldIdentifier','LF_OLD_ONLY');f.addnext(n)
        c=change(self.mutated(mutate).dataset('DS_V1','DS_V2'),'LF_OLD_ONLY');self.assertEqual(c['kind'],'REMOVED');self.assertEqual(c['new_impact']['fields'],[])
    def test_28_no_snapshot_change(self):
        def mutate(doc):
            a=node(doc,'DMMMSnapshot','SnapshotIdentifier','S1').find('d:DMMMMetadata',NS)
            b=node(doc,'DMMMSnapshot','SnapshotIdentifier','S2');old=b.find('d:DMMMMetadata',NS);b.replace(old,deepcopy(a));setv(b,'SHA256',snapshot_digest(b.find('d:DMMMMetadata',NS)))
        r=self.mutated(mutate).snapshot('S1','S2','ML_PURCHASE_DATA','CUSTOMER','total_spending');self.assertEqual(r['changes'],[])
    def test_29_source_removed(self):
        # Remove an unused membership in S2 and its corresponding direct mapping; fields remain valid.
        def mutate(doc):
            s=node(doc,'DMMMSnapshot','SnapshotIdentifier','S2');core=s.find('d:DMMMMetadata',NS)
            n=next(n for n in core.findall('d:DataModelAttribute',NS) if n.findtext('d:AttributeIdentifier',namespaces=NS)=='customer_id');core.remove(n);setv(s,'SHA256',snapshot_digest(core))
            m=node(doc,'DatasetMapping','MappingIdentifier','MAP_ID_V2');m.getparent().remove(m)
        r=self.mutated(mutate).snapshot('S1','S2','ML_PURCHASE_DATA','CUSTOMER','customer_id');c=r['changes'][0];self.assertEqual(c['kind'],'REMOVED');self.assertFalse(c['new_impact']['fields'])
    def test_30_partial_unknown(self):
        def mutate(doc):setv(node(doc,'MLEvent','EventIdentifier','EV_INPUT_001'),'UsageCoverage','PARTIAL')
        c=change(self.mutated(mutate).dataset('DS_V1','DS_V2'),'LF_ID');imp=c['old_impact'];e=next(e for e in imp['executions'] if e['id']=='TRAIN_001');self.assertEqual(set(e['evidence']),{'UNKNOWN_USAGE'});self.assertIn('MODEL_V1',ids(imp['artifacts']))
    def test_31_bool_normalization(self):
        n=deepcopy(self.an.fields['F_ID_V1']);setv(n,'Nullable','0');self.assertEqual(representation(n),representation(self.an.fields['F_ID_V1']))
    def test_32_deterministic_read_only(self):
        before=E.tostring(self.doc);self.assertEqual(self.report,self.an.dataset('DS_V1','DS_V2'));self.assertEqual(before,E.tostring(self.doc))
    def test_33_bad_xsd(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.xml';p.write_text('<ml:MLDGMetadata xmlns:ml="https://example.org/mldg-mm"><ml:Unexpected/></ml:MLDGMetadata>')
            with self.assertRaises(E.DocumentInvalid):load_validated(p)
    def test_34_bad_semantic(self):
        with self.assertRaisesRegex(ValueError,'BR-05'):
            self.mutated(lambda d:setv(node(d,'DMMMSnapshot','SnapshotIdentifier','S1'),'SHA256','0'*64))
    def test_35_doctype(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.xml';p.write_bytes(b'<!DOCTYPE ml:MLDGMetadata []>\n'+E.tostring(self.doc.getroot()))
            with self.assertRaisesRegex(ValueError,'DOCTYPE'):load_validated(p)
    def test_36_cli_json_and_no_overwrite(self):
        with TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            p=Path(tmp)/'report.json';args=['--json',str(p),'dataset','DS_V1','DS_V2'];self.assertEqual(main(args),0);self.assertEqual(json.loads(p.read_text()),self.report);self.assertEqual(main(args),1);self.assertEqual(json.loads(p.read_text()),self.report)
    def test_37_missing_expected(self):
        def mutate(doc):
            n=node(doc,'AttributeUsage','UsageIdentifier','USE_SPEND_001')
            for k in ('ExpectedDatatypeScheme','ExpectedDatatypeName'):n.remove(n.find('ml:'+k,NS))
        u=change(self.mutated(mutate).dataset('DS_V1','DS_V2'))['old_impact']['usages'][0];self.assertEqual(u['proposed_type_check'],'NOT_DECLARED')
    def test_38_no_change_dataset(self):
        def mutate(doc):
            a=node(doc,'DMMMSnapshot','SnapshotIdentifier','S1').find('d:DMMMMetadata',NS);b=node(doc,'DMMMSnapshot','SnapshotIdentifier','S2');b.replace(b.find('d:DMMMMetadata',NS),deepcopy(a));setv(b,'SHA256',snapshot_digest(b.find('d:DMMMMetadata',NS)))
            n=node(doc,'DatasetField','FieldIdentifier','F_SPEND_V2');setv(n,'DatatypeName','DECIMAL');dt=n.find('ml:DatatypeName',NS);dt.addnext(E.Element('{'+M+'}Precision'));dt.getnext().text='12';dt.getnext().addnext(E.Element('{'+M+'}Scale'));dt.getnext().getnext().text='2'
        self.assertEqual(self.mutated(mutate).dataset('DS_V1','DS_V2')['changes'],[])

    def test_39_rename_and_nullable_unit(self):
        def mutate(doc):
            n=node(doc,'DatasetField','FieldIdentifier','F_SPEND_V2');setv(n,'FieldName','spend_text');setv(n,'Nullable','true');setv(n,'Unit','USD')
        c=change(self.mutated(mutate).dataset('DS_V1','DS_V2'));d=c['field_differences'];self.assertEqual(d['FieldName']['new'],'spend_text');self.assertTrue(d['Nullable']['new']);self.assertEqual(d['Unit']['new'],'USD')
    def test_40_source_added(self):
        def mutate(doc):
            s=node(doc,'DMMMSnapshot','SnapshotIdentifier','S1');core=s.find('d:DMMMMetadata',NS)
            n=next(n for n in core.findall('d:DataModelAttribute',NS) if n.findtext('d:AttributeIdentifier',namespaces=NS)=='customer_id');core.remove(n);setv(s,'SHA256',snapshot_digest(core))
            m=node(doc,'DatasetMapping','MappingIdentifier','MAP_ID_V1');m.getparent().remove(m)
        c=self.mutated(mutate).snapshot('S1','S2','ML_PURCHASE_DATA','CUSTOMER','customer_id')['changes'][0];self.assertEqual(c['kind'],'ADDED');self.assertFalse(c['old_impact']['fields']);self.assertIn('F_ID_V2',ids(c['new_impact']['fields']))
    def test_41_direct_mapping_context(self):
        r=self.spend['old_impact']['source_mappings'];self.assertEqual(ids(r),{'MAP_SPEND_V1'});self.assertEqual(r[0]['source']['SnapshotRef'],'S1')
    def test_42_version_gap(self):
        def mutate(doc):setv(node(doc,'MLArtifact','ArtifactIdentifier','DS_V2'),'Version','3')
        self.assertEqual(len(self.mutated(mutate).dataset('DS_V1','DS_V2')['changes']),2)
    def test_43_cli_refuses_source_overwrite(self):
        before=SAMPLE.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(['--json',str(SAMPLE),'dataset','DS_V1','DS_V2']),1)
        self.assertEqual(SAMPLE.read_bytes(),before)

if __name__=='__main__':unittest.main(verbosity=2)

"""v0.1–v0.4 regression + v0.5 tests; temporary XML fixtures only."""
from pathlib import Path
from copy import deepcopy
import json
import argparse
from tempfile import TemporaryDirectory
from lxml import etree as E
from validate_mldg import ROOT, NS, parser, validate_file, snapshot_digest

GOV_BASE=E.parse(str(ROOT/'MLDG_MM_Example.xml'),parser()).getroot()
BASE=deepcopy(GOV_BASE)
for n in list(BASE):
    if E.QName(n).localname in ('ResponsibleParty','ResponsibilityAssignment','GovernancePolicy','PolicyDecision') or n.findtext('ml:ExecutionIdentifier',namespaces=NS)=='TRAIN_RAW_003':BASE.remove(n)
M=NS['ml']
def item(r,name,i=0):return r.findall('ml:'+name,NS)[i]
def setv(n,k,v):n.find('ml:'+k,NS).text=v
def rm(n,k):n.remove(n.find('ml:'+k,NS))
def add(n,k,v):E.SubElement(n,'{'+M+'}'+k).text=v
def clone(r,name,i=0):
    n=item(r,name,i); c=deepcopy(n);r.insert(r.index(n)+1,c);return c

def cases():
    yield 'valid_baseline','OK',lambda r:None
    def normalized(r):setv(item(r,'MLEvent'),'ArtifactRef','  DS_V1 \t ')
    yield 'valid_token_whitespace','OK',normalized
    def offset(r):setv(item(r,'MLEvent',1),'EventTime','2026-12-01T13:00:00+03:00')
    yield 'valid_equivalent_timezone','OK',offset
    def planned(r):
        c=clone(r,'MLExecution');setv(c,'ExecutionIdentifier','TRAIN_002');setv(c,'Status','PLANNED');rm(c,'StartTime');rm(c,'EndTime')
    yield 'valid_planned_without_events','OK',planned
    def running(r):
        c=clone(r,'MLExecution');setv(c,'ExecutionIdentifier','TRAIN_003');setv(c,'Status','RUNNING');rm(c,'EndTime')
    yield 'valid_running','OK',running
    def failed(r):setv(item(r,'MLExecution'),'Status','FAILED')
    yield 'valid_failed_with_actual_output','OK',failed
    def context_only(r):
        for n in list(r)[1:]:r.remove(n)
    yield 'valid_context_only','OK',context_only
    def unknown_time(r):rm(item(r,'MLEvent'),'EventTime');rm(item(r,'MLEvent',1),'EventTime')
    yield 'valid_unknown_event_times','OK',unknown_time
    yield 'invalid_artifact_ref','XSD',lambda r:setv(item(r,'MLEvent'),'ArtifactRef','MISSING')
    yield 'invalid_execution_ref','XSD',lambda r:setv(item(r,'MLEvent'),'ExecutionRef','MISSING')
    yield 'invalid_artifact_context','XSD',lambda r:setv(item(r,'MLArtifact'),'ContextRef','MISSING')
    yield 'invalid_execution_context','XSD',lambda r:setv(item(r,'MLExecution'),'ContextRef','MISSING')
    yield 'invalid_duplicate_event_id','XSD',lambda r:setv(item(r,'MLEvent',1),'EventIdentifier','EV_INPUT_001')
    yield 'invalid_duplicate_context_id','XSD',lambda r:clone(r,'MLContext')
    yield 'invalid_duplicate_artifact_id','XSD',lambda r:clone(r,'MLArtifact')
    yield 'invalid_duplicate_execution_id','XSD',lambda r:clone(r,'MLExecution')
    def family_version(r):c=clone(r,'MLArtifact');setv(c,'ArtifactIdentifier','DS_DUP')
    yield 'invalid_duplicate_family_version','XSD',family_version
    def event_tuple(r):c=clone(r,'MLEvent');setv(c,'EventIdentifier','EV_DUP')
    yield 'invalid_duplicate_event_tuple','XSD',event_tuple
    yield 'invalid_direction','XSD',lambda r:setv(item(r,'MLEvent'),'Direction','READ')
    yield 'invalid_artifact_kind','XSD',lambda r:setv(item(r,'MLArtifact'),'ArtifactKind','TABLE')
    yield 'invalid_zero_version','XSD',lambda r:setv(item(r,'MLArtifact'),'Version','0')
    yield 'invalid_blank_identifier','XSD',lambda r:setv(item(r,'MLContext'),'ContextIdentifier',' \t ')
    yield 'invalid_required_name','XSD',lambda r:rm(item(r,'MLContext'),'Name')
    yield 'invalid_datetime','XSD',lambda r:setv(item(r,'MLExecution'),'StartTime','yesterday')
    yield 'invalid_no_context','XSD',lambda r:r.remove(item(r,'MLContext'))
    yield 'invalid_blank_description','SEMANTIC',lambda r:setv(item(r,'MLExecution'),'Description',' \t ')
    yield 'invalid_blank_uri','SEMANTIC',lambda r:setv(item(r,'MLArtifact'),'URI',' ')
    yield 'invalid_missing_timezone','SEMANTIC',lambda r:setv(item(r,'MLExecution'),'StartTime','2026-12-01T09:00:00')
    yield 'invalid_time_order','SEMANTIC',lambda r:setv(item(r,'MLExecution'),'EndTime','2026-12-01T08:59:59Z')
    yield 'invalid_running_with_end','SEMANTIC',lambda r:setv(item(r,'MLExecution'),'Status','RUNNING')
    yield 'invalid_completed_without_start','SEMANTIC',lambda r:rm(item(r,'MLExecution'),'StartTime')
    def planned_events(r):n=item(r,'MLExecution');setv(n,'Status','PLANNED');rm(n,'StartTime');rm(n,'EndTime')
    yield 'invalid_planned_event','SEMANTIC',planned_events
    def no_input(r):
        r.remove(item(r,'AttributeUsage'));r.remove(item(r,'MLEvent'))
    yield 'invalid_completed_no_input','SEMANTIC',no_input
    def no_output(r):r.remove(item(r,'MLEvent',1));r.remove(item(r,'MLArtifact',1))
    yield 'invalid_completed_no_output','SEMANTIC',no_output
    def cross_context(r):c=clone(r,'MLContext');setv(c,'ContextIdentifier','EXP_OTHER');setv(item(r,'MLArtifact'),'ContextRef','EXP_OTHER')
    yield 'invalid_cross_context','SEMANTIC',cross_context
    def cross_type_id(r):
        setv(item(r,'MLEvent'),'EventIdentifier','DS_V1');setv(item(r,'AttributeUsage'),'InputEventRef','DS_V1')
    yield 'invalid_cross_type_id','SEMANTIC',cross_type_id
    yield 'invalid_external_producer','SEMANTIC',lambda r:setv(item(r,'MLArtifact',1),'ArtifactOrigin','EXTERNAL')
    def no_producer(r):setv(item(r,'MLExecution'),'Status','FAILED');r.remove(item(r,'MLEvent',1))
    yield 'invalid_local_no_producer','SEMANTIC',no_producer
    yield 'invalid_event_outside_time','SEMANTIC',lambda r:setv(item(r,'MLEvent'),'EventTime','2026-12-01T08:59:59Z')
    yield 'invalid_input_before_creation','SEMANTIC',lambda r:setv(item(r,'MLArtifact'),'CreatedAt','2026-12-01T09:01:00Z')
    yield 'invalid_wrong_model_producer','SEMANTIC',lambda r:setv(item(r,'MLExecution'),'ExecutionType','DATA_PREPARATION')
    yield 'invalid_coverage_output','SEMANTIC',lambda r:add(item(r,'MLEvent',1),'UsageCoverage','COMPLETE')
    def family_kind(r):c=clone(r,'MLArtifact');setv(c,'ArtifactIdentifier','DS_V2');setv(c,'Version','2');setv(c,'ArtifactKind','EVALUATION_RESULT')
    yield 'invalid_family_kind_change','SEMANTIC',family_kind
    def same_in_out(r):c=clone(r,'MLEvent');setv(c,'EventIdentifier','EV_BAD');setv(c,'Direction','OUTPUT')
    yield 'invalid_same_input_output','SEMANTIC',same_in_out
    def duplicate_producer(r):
        c=clone(r,'MLExecution');setv(c,'ExecutionIdentifier','TRAIN_002');setv(c,'Status','FAILED');c=clone(r,'MLEvent',1);setv(c,'EventIdentifier','EV_EXTRA');setv(c,'ExecutionRef','TRAIN_002')
    yield 'invalid_multiple_producers','SEMANTIC',duplicate_producer
    def cycle(r):
        # Two failed executions, two LOCAL datasets, no event timestamps; graph alone is cyclic.
        a=item(r,'MLArtifact');setv(a,'ArtifactOrigin','LOCAL');setv(a,'CreatedAt','2026-12-01T09:00:00Z')
        b=item(r,'MLArtifact',1);setv(b,'ArtifactKind','DATASET');setv(b,'CreatedAt','2026-12-01T09:00:00Z')
        e=item(r,'MLExecution');setv(e,'Status','FAILED');setv(e,'ExecutionType','DATA_PREPARATION')
        c=clone(r,'MLExecution');setv(c,'ExecutionIdentifier','PREP_002')
        for n in r.findall('ml:MLEvent',NS):
            rm(n,'EventTime')
            if n.find('ml:UsageCoverage',NS) is not None:rm(n,'UsageCoverage')
        r.remove(item(r,'AttributeUsage'))
        c=clone(r,'MLEvent');setv(c,'EventIdentifier','EV_CYCLE_OUT');setv(c,'ExecutionRef','PREP_002');setv(c,'Direction','OUTPUT')
        c=clone(r,'MLEvent',2);setv(c,'EventIdentifier','EV_CYCLE_IN');setv(c,'ExecutionRef','PREP_002');setv(c,'Direction','INPUT')
    yield 'invalid_dependency_cycle','SEMANTIC',cycle

def v02_cases():
    def core(r,i=0):return item(r,'DMMMSnapshot',i).find('d:DMMMMetadata',NS)
    def source(r,i=0):return item(r,'DatasetMapping',i).find('ml:DMMMSource',NS)
    def bind(r,i=0):return item(r,'MLArtifact',i).find('ml:DatasetBinding',NS)
    def rehash(r,i=0):setv(item(r,'DMMMSnapshot',i),'SHA256',snapshot_digest(core(r,i)))
    def dset(n,path,v):n.find(path,NS).text=v
    def srcfield(r,i=2,field='F_ID_V1'):
        m=item(r,'DatasetMapping',i);c=m.find('ml:DMMMSource',NS);j=m.index(c);m.remove(c);n=E.Element('{'+M+'}SourceFieldRef');n.text=field;m.insert(j,n);return m
    def local_copy(r):
        # A declared preparation run copies DS_V1 into DS_V2.
        a=item(r,'MLArtifact',2);setv(a,'ArtifactOrigin','LOCAL')
        e=clone(r,'MLExecution');setv(e,'ExecutionIdentifier','PREP_002');setv(e,'ExecutionType','DATA_PREPARATION');setv(e,'StartTime','2026-12-02T08:20:00Z');setv(e,'EndTime','2026-12-02T08:30:00Z')
        n=clone(r,'MLEvent');setv(n,'EventIdentifier','EV_PREP_IN');setv(n,'ExecutionRef','PREP_002');setv(n,'EventTime','2026-12-02T08:20:00Z');setv(n,'UsageCoverage','UNKNOWN')
        n=clone(r,'MLEvent',2);setv(n,'EventIdentifier','EV_PREP_OUT');setv(n,'ArtifactRef','DS_V2');setv(n,'ExecutionRef','PREP_002');setv(n,'EventTime','2026-12-02T08:30:00Z')
        m=srcfield(r);add(m,'ExecutionRef','PREP_002')
    yield 'v02_valid_full_two_snapshots','OK',lambda r:None
    yield 'v02_valid_dataset_to_dataset_mapping','OK',local_copy
    yield 'v02_valid_partial_coverage','OK',lambda r:setv(item(r,'MLEvent'),'UsageCoverage','PARTIAL')
    yield 'v02_valid_unknown_coverage','OK',lambda r:setv(item(r,'MLEvent'),'UsageCoverage','UNKNOWN')
    yield 'v02_valid_expected_type_difference','OK',lambda r:setv(item(r,'AttributeUsage'),'ExpectedDatatypeName','STRING')
    def core_whitespace(r):
        dset(core(r),'d:DataModelAttribute/d:AttributeIdentifier','  total_spending \t ');rehash(r)
    yield 'v02_valid_normalized_core_reference','OK',core_whitespace
    def multi_source(r):
        local_copy(r);m=srcfield(r,3,'F_SPEND_V1');add(m,'ExecutionRef','PREP_002');c=clone(r,'DatasetMapping',3);setv(c,'MappingIdentifier','MAP_EXTRA');setv(c,'SourceFieldRef','F_ID_V1')
    yield 'v02_valid_multiple_sources','OK',multi_source
    yield 'v02_unknown_snapshot','XSD',lambda r:setv(bind(r),'SnapshotRef','S404')
    yield 'v02_duplicate_snapshot','XSD',lambda r:setv(item(r,'DMMMSnapshot',1),'SnapshotIdentifier','S1')
    yield 'v02_duplicate_snapshot_series_version','XSD',lambda r:setv(item(r,'DMMMSnapshot',1),'Version','1')
    yield 'v02_invalid_hash_lexical','XSD',lambda r:setv(item(r,'DMMMSnapshot'),'SHA256','bad')
    yield 'v02_missing_imported_root','XSD',lambda r:item(r,'DMMMSnapshot').remove(core(r))
    def bad_core_domain(r):dset(core(r),'d:Entity/d:Attribute/d:DomainIdentifier','NO_DOMAIN');rehash(r)
    yield 'v02_invalid_inner_core_domain','XSD',bad_core_domain
    yield 'v02_unknown_field_artifact','XSD',lambda r:setv(item(r,'DatasetField'),'DatasetArtifactRef','NONE')
    yield 'v02_duplicate_field_id','XSD',lambda r:setv(item(r,'DatasetField',1),'FieldIdentifier','F_ID_V1')
    yield 'v02_duplicate_field_name','XSD',lambda r:setv(item(r,'DatasetField',1),'FieldName','customer_id')
    yield 'v02_duplicate_logical_field','XSD',lambda r:setv(item(r,'DatasetField',1),'LogicalFieldIdentifier','LF_ID')
    yield 'v02_invalid_datatype','XSD',lambda r:setv(item(r,'DatasetField'),'DatatypeName','VARCHAR')
    yield 'v02_unknown_mapping_target','XSD',lambda r:setv(item(r,'DatasetMapping'),'TargetFieldRef','NONE')
    yield 'v02_unknown_mapping_snapshot','XSD',lambda r:setv(source(r),'SnapshotRef','S404')
    yield 'v02_unknown_source_field','XSD',lambda r:srcfield(r,2,'F404')
    def both_sources(r):m=item(r,'DatasetMapping');n=E.Element('{'+M+'}SourceFieldRef');n.text='F_ID_V1';m.insert(3,n)
    yield 'v02_both_source_choices','XSD',both_sources
    yield 'v02_no_source_choice','XSD',lambda r:item(r,'DatasetMapping').remove(source(r))
    yield 'v02_unknown_mapping_execution','XSD',lambda r:add(item(r,'DatasetMapping'),'ExecutionRef','E404')
    yield 'v02_unknown_usage_field','XSD',lambda r:setv(item(r,'AttributeUsage'),'FieldRef','F404')
    yield 'v02_unknown_usage_execution','XSD',lambda r:setv(item(r,'AttributeUsage'),'ExecutionRef','E404')
    yield 'v02_unknown_usage_event','XSD',lambda r:setv(item(r,'AttributeUsage'),'InputEventRef','EV404')
    def duplicate_usage(r):c=clone(r,'AttributeUsage');setv(c,'UsageIdentifier','USE_DUP')
    yield 'v02_duplicate_usage_tuple','XSD',duplicate_usage
    yield 'v02_snapshot_hash_mismatch','SEMANTIC',lambda r:dset(core(r),'d:Entity/d:GlobalEntityDescription','Changed without rehash')
    yield 'v02_unsupported_schema_version','SEMANTIC',lambda r:setv(item(r,'DMMMSnapshot'),'SchemaVersion','0.5')
    def invalid_core_attribute(r):dset(core(r),'d:DataModelAttribute/d:AttributeIdentifier','nonexistent');rehash(r)
    yield 'v02_invalid_inner_core_attribute','SEMANTIC',invalid_core_attribute
    def invalid_core_cardinality(r):dset(core(r),'d:Relationship/d:DependentCardinalityMinimum','101');rehash(r)
    yield 'v02_invalid_inner_core_cardinality','SEMANTIC',invalid_core_cardinality
    def invalid_value_check(r):
        d=core(r).find('d:Domain',NS)
        for k,v in [('ValueCheckingEntityIdentifier','CUSTOMER'),('ValueCheckingAttributeIdentifier','absent')]:E.SubElement(d,'{'+NS['d']+'}'+k).text=v
        rehash(r)
    yield 'v02_invalid_inner_value_check','SEMANTIC',invalid_value_check
    yield 'v02_missing_dataset_binding','SEMANTIC',lambda r:rm(item(r,'MLArtifact'),'DatasetBinding')
    def model_binding(r):item(r,'MLArtifact',1).append(deepcopy(bind(r)))
    yield 'v02_model_cannot_bind_dataset','SEMANTIC',model_binding
    yield 'v02_missing_selected_model','SEMANTIC',lambda r:setv(bind(r),'DataModelRef','NO_MODEL')
    def no_fields(r):
        for name,indices in [('DatasetField',[1,0]),('DatasetMapping',[1,0]),('AttributeUsage',[0])]:
            for i in indices:r.remove(item(r,name,i))
    yield 'v02_dataset_without_fields','SEMANTIC',no_fields
    yield 'v02_field_on_model','SEMANTIC',lambda r:setv(item(r,'DatasetField'),'DatasetArtifactRef','MODEL_V1')
    yield 'v02_missing_decimal_scale','SEMANTIC',lambda r:rm(item(r,'DatasetField',1),'Scale')
    yield 'v02_scale_exceeds_precision','SEMANTIC',lambda r:setv(item(r,'DatasetField',1),'Scale','13')
    yield 'v02_precision_on_string','SEMANTIC',lambda r:setv(item(r,'DatasetField',1),'DatatypeName','STRING')
    def length_decimal(r):f=item(r,'DatasetField',1);n=E.Element('{'+M+'}Length');n.text='5';f.insert(f.index(f.find('ml:Scale',NS))+1,n)
    yield 'v02_length_on_decimal','SEMANTIC',length_decimal
    yield 'v02_wrong_source_snapshot','SEMANTIC',lambda r:setv(source(r),'SnapshotRef','S2')
    yield 'v02_missing_source_membership','SEMANTIC',lambda r:setv(source(r),'AttributeIdentifier','order_id')
    yield 'v02_wrong_source_model','SEMANTIC',lambda r:setv(source(r),'DataModelIdentifier','OTHER')
    def scope_missing(r):
        d=core(r,1);d.remove(d.find('d:DataModelAttribute',NS));rehash(r,1)
    yield 'v02_source_exists_only_in_other_snapshot','SEMANTIC',scope_missing
    yield 'v02_cast_without_description','SEMANTIC',lambda r:rm(item(r,'DatasetMapping',3),'TransformationDescription')
    yield 'v02_duplicate_mapping','SEMANTIC',lambda r:setv(clone(r,'DatasetMapping'),'MappingIdentifier','MAP_DUP')
    yield 'v02_mapping_without_execution','SEMANTIC',lambda r:srcfield(r)
    def wrong_execution(r):m=srcfield(r);add(m,'ExecutionRef','TRAIN_001')
    yield 'v02_mapping_wrong_output','SEMANTIC',wrong_execution
    yield 'v02_self_mapping','SEMANTIC',lambda r:srcfield(r,2,'F_ID_V2')
    def wrong_context(r):
        local_copy(r);c=clone(r,'MLContext');setv(c,'ContextIdentifier','EXP_OTHER');setv(item(r,'MLArtifact',2),'ContextRef','EXP_OTHER');setv(item(r,'MLArtifact',2),'LogicalArtifactIdentifier','OTHER_DATASET_FAMILY')
    # Cross-context event is rejected by the inherited BR-04 earlier than mapping.
    yield 'v02_cross_context_transformation','SEMANTIC',wrong_context
    yield 'v02_missing_usage_coverage','SEMANTIC',lambda r:rm(item(r,'MLEvent'),'UsageCoverage')
    yield 'v02_usage_on_output','SEMANTIC',lambda r:setv(item(r,'AttributeUsage'),'InputEventRef','EV_OUTPUT_001')
    yield 'v02_usage_wrong_dataset','SEMANTIC',lambda r:setv(item(r,'AttributeUsage'),'FieldRef','F_SPEND_V2')
    def wrong_usage_execution(r):c=clone(r,'MLExecution');setv(c,'ExecutionIdentifier','TRAIN_002');setv(c,'Status','FAILED');setv(item(r,'AttributeUsage'),'ExecutionRef','TRAIN_002')
    yield 'v02_usage_wrong_execution','SEMANTIC',wrong_usage_execution
    yield 'v02_expected_type_pair_incomplete','SEMANTIC',lambda r:rm(item(r,'AttributeUsage'),'ExpectedDatatypeScheme')
    yield 'v02_cross_entity_id','SEMANTIC',lambda r:setv(item(r,'DatasetMapping'),'MappingIdentifier','DS_V1')

def v03_base():
    r=deepcopy(BASE)
    for kind,count in [('MLExecution',4),('MLEvent',9),('QualityMetric',0),('QualityRule',0),('QualityAssessment',0)]:
        for n in r.findall('ml:'+kind,NS)[count:]:r.remove(n)
    return r


def v02_base():
    """Recover the v0.2 example from the additive v0.3 example for exact regression scope."""
    r=v03_base()
    counts={'MLContext':1,'DMMMSnapshot':2,'MLArtifact':3,'MLExecution':1,'MLEvent':2,'DatasetField':4,'DatasetMapping':4,'AttributeUsage':1}
    for kind,count in counts.items():
        for n in r.findall('ml:'+kind,NS)[count:]:r.remove(n)
    return r


def v03_cases():
    id_fields={'MLArtifact':'ArtifactIdentifier','MLExecution':'ExecutionIdentifier','MLEvent':'EventIdentifier','DMMMSnapshot':'SnapshotIdentifier','DatasetField':'FieldIdentifier','DatasetMapping':'MappingIdentifier','AttributeUsage':'UsageIdentifier'}
    def find(r,k,i):
        return next(n for n in r.findall('ml:'+k,NS) if n.findtext('ml:'+id_fields[k],namespaces=NS)==i)
    def change(r,k,i,f,v):setv(find(r,k,i),f,v)
    def remove(r,k,i):r.remove(find(r,k,i))
    def before(n,k,v,ref):
        e=E.Element('{'+M+'}'+k);e.text=v;n.insert(n.index(n.find('ml:'+ref,NS)),e)
    def new_acquisition(r):
        a=find(r,'MLArtifact','DS_V2');setv(a,'ArtifactOrigin','LOCAL')
        e=clone(r,'MLExecution');setv(e,'ExecutionIdentifier','ACQ_002');setv(e,'ExecutionType','DATA_ACQUISITION');setv(e,'StartTime','2026-12-02T08:20:00Z');setv(e,'EndTime','2026-12-02T08:30:00Z')
        n=clone(r,'MLEvent',1);setv(n,'EventIdentifier','EV_ACQ_OUTPUT');setv(n,'ArtifactRef','DS_V2');setv(n,'ExecutionRef','ACQ_002');setv(n,'EventTime','2026-12-02T08:30:00Z');setv(n,'Port','acquired_data')
    def all_unknown_times(r):
        for n in r.findall('ml:MLEvent',NS):rm(n,'EventTime')
    def version_gaps(r):
        change(r,'MLArtifact','DS_V2','Version','4');change(r,'MLArtifact','MODEL_V2','Version','3');change(r,'DMMMSnapshot','S2','Version','8')
    def retired_history(r):
        change(r,'MLArtifact','DS_V1','LifecycleStatus','RETIRED');change(r,'DMMMSnapshot','S1','RegistrationStatus','RETIRED')
    def incomplete(r,cov):
        change(r,'MLEvent','EV_PREP_INPUT','UsageCoverage',cov);remove(r,'AttributeUsage','USE_ID_PREP')
    def forward_family(r):
        change(r,'MLArtifact','DS_PREP_V1','LogicalArtifactIdentifier','CUSTOMER_DATASET');change(r,'MLArtifact','DS_PREP_V1','Version','3')
    def direct_length(r,a,b):
        before(find(r,'DatasetField','F_ID_V2'),'Length',a,'Nullable');before(find(r,'DatasetField','F_ID_PREP'),'Length',b,'Nullable')
    def direct_unit(r,a,b):
        before(find(r,'DatasetField','F_ID_V2'),'Unit',a,'Nullable');before(find(r,'DatasetField','F_ID_PREP'),'Unit',b,'Nullable')
    yield 'v03_valid_multistage_pipeline','OK',lambda r:None,None
    yield 'v03_valid_unknown_event_times','OK',all_unknown_times,None
    def equal_artifact_times(r):
        change(r,'MLArtifact','DS_V2','CreatedAt','2026-12-01T08:30:00Z')
        change(r,'DMMMSnapshot','S2','CreatedAt','2026-12-01T08:10:00Z')
    yield 'v03_valid_equal_artifact_version_times','OK',equal_artifact_times,None
    yield 'v03_valid_equal_snapshot_version_times','OK',lambda r:change(r,'DMMMSnapshot','S2','CreatedAt','2026-12-01T08:10:00Z'),None
    yield 'v03_valid_version_gaps','OK',version_gaps,None
    yield 'v03_valid_retired_historical_use','OK',retired_history,None
    yield 'v03_valid_partial_mapping_coverage','OK',lambda r:incomplete(r,'PARTIAL'),None
    yield 'v03_valid_unknown_mapping_coverage','OK',lambda r:incomplete(r,'UNKNOWN'),None
    yield 'v03_valid_forward_family_derivation','OK',forward_family,None
    yield 'v03_valid_direct_equal_length','OK',lambda r:direct_length(r,'032','32'),None
    yield 'v03_valid_acquisition_output','OK',new_acquisition,None
    yield 'v03_valid_expected_type_difference','OK',lambda r:change(r,'AttributeUsage','USE_SPEND_TRAIN2','ExpectedDatatypeName','STRING'),None
    yield 'v03_artifact_version_time_reversed','SEMANTIC',lambda r:change(r,'MLArtifact','DS_V2','CreatedAt','2026-12-01T08:29:59Z'),'V03-LC-01'
    yield 'v03_snapshot_version_time_reversed','SEMANTIC',lambda r:change(r,'DMMMSnapshot','S2','CreatedAt','2026-12-01T08:09:59Z'),'V03-LC-02'
    def late_created(r):
        change(r,'MLArtifact','DS_V1','CreatedAt','2026-12-01T10:00:01Z');rm(find(r,'MLEvent','EV_INPUT_001'),'EventTime')
    yield 'v03_unknown_input_after_end','SEMANTIC',late_created,'V03-LC-03'
    def late_producer(r):
        change(r,'MLArtifact','DS_PREP_V1','CreatedAt','2026-12-02T08:40:00Z')
        change(r,'MLExecution','TRAIN_002','StartTime','2026-12-02T08:41:00Z');change(r,'MLExecution','TRAIN_002','EndTime','2026-12-02T08:45:00Z')
        change(r,'MLArtifact','MODEL_V2','CreatedAt','2026-12-02T08:45:00Z');change(r,'MLEvent','EV_TRAIN2_OUTPUT','EventTime','2026-12-02T08:45:00Z');rm(find(r,'MLEvent','EV_TRAIN2_INPUT'),'EventTime')
    yield 'v03_unknown_input_before_production','SEMANTIC',late_producer,'V03-LC-03'
    yield 'v03_evaluation_result_wrong_producer','SEMANTIC',lambda r:change(r,'MLExecution','EVAL_002','ExecutionType','MONITORING'),'V03-LC-04'
    def acquisition_without_output(r):
        e=clone(r,'MLExecution');setv(e,'ExecutionIdentifier','ACQ_EMPTY');setv(e,'ExecutionType','DATA_ACQUISITION')
    yield 'v03_acquisition_missing_output','SEMANTIC',acquisition_without_output,'V03-LC-05'
    def prep_without_input(r):
        for k,i in [('AttributeUsage','USE_ID_PREP'),('AttributeUsage','USE_SPEND_PREP'),('DatasetMapping','MAP_ID_PREP'),('DatasetMapping','MAP_SPEND_PREP'),('MLEvent','EV_PREP_INPUT')]:remove(r,k,i)
    yield 'v03_preparation_missing_input','SEMANTIC',prep_without_input,'V03-LC-05'
    def prep_without_output(r):
        e=clone(r,'MLExecution');setv(e,'ExecutionIdentifier','PREP_EMPTY');setv(e,'ExecutionType','DATA_PREPARATION')
        n=clone(r,'MLEvent');setv(n,'EventIdentifier','EV_PREP_EMPTY_IN');setv(n,'ExecutionRef','PREP_EMPTY');setv(n,'UsageCoverage','UNKNOWN')
    yield 'v03_preparation_missing_output','SEMANTIC',prep_without_output,'V03-LC-05'
    yield 'v03_evaluation_missing_dataset','SEMANTIC',lambda r:remove(r,'MLEvent','EV_EVAL_DATA'),'V03-LC-05'
    yield 'v03_evaluation_missing_model','SEMANTIC',lambda r:remove(r,'MLEvent','EV_EVAL_MODEL'),'V03-LC-05'
    def eval_without_result(r):
        remove(r,'MLEvent','EV_EVAL_OUTPUT');remove(r,'MLArtifact','EVAL_RESULT_002')
    yield 'v03_evaluation_missing_result','SEMANTIC',eval_without_result,'V03-LC-05'
    yield 'v03_training_missing_feature','SEMANTIC',lambda r:remove(r,'AttributeUsage','USE_SPEND_TRAIN2'),'V03-LC-06'
    yield 'v03_training_label_only','SEMANTIC',lambda r:change(r,'AttributeUsage','USE_SPEND_TRAIN2','UsageRole','LABEL'),'V03-LC-06'
    def backward_family(r):
        forward_family(r);change(r,'MLArtifact','DS_V2','Version','3');change(r,'MLArtifact','DS_PREP_V1','Version','2')
        change(r,'MLArtifact','DS_V2','CreatedAt','2026-12-02T08:50:00Z');change(r,'MLEvent','EV_PREP_INPUT','EventTime','2026-12-02T08:50:00Z')
    yield 'v03_backward_family_derivation','SEMANTIC',backward_family,'V03-LC-07'
    yield 'v03_direct_datatype_change','SEMANTIC',lambda r:change(r,'DatasetMapping','MAP_SPEND_PREP','TransformationKind','DIRECT'),'V03-LC-08'
    yield 'v03_direct_length_change','SEMANTIC',lambda r:direct_length(r,'32','64'),'V03-LC-08'
    yield 'v03_direct_unit_change','SEMANTIC',lambda r:direct_unit(r,'A','B'),'V03-LC-08'
    yield 'v03_complete_missing_mapped_source','SEMANTIC',lambda r:remove(r,'AttributeUsage','USE_ID_PREP'),'V03-LC-09'

def v04_cases():
    keys={'QualityMetric':'MetricIdentifier','QualityRule':'RuleIdentifier','QualityAssessment':'AssessmentIdentifier','MLExecution':'ExecutionIdentifier','MLEvent':'EventIdentifier'}
    def find(r,k,i):
        return next(n for n in r.findall('ml:'+k,NS) if n.findtext('ml:'+keys[k],namespaces=NS)==i)
    def metric(r):return find(r,'QualityMetric','MET_COMPLETENESS')
    def rule(r):return find(r,'QualityRule','QR_COMP_001')
    def qa(r):return find(r,'QualityAssessment','QA_COMP_001')
    def change(r,k,i,f,v):setv(find(r,k,i),f,v)
    def numbers(r,n,d,v,result,threshold=None,op=None):
        a=qa(r);setv(a,'Numerator',str(n));setv(a,'Denominator',str(d));setv(a,'Result',result)
        if v is None:rm(a,'MeasuredValue')
        else:setv(a,'MeasuredValue',str(v))
        if threshold is not None:setv(rule(r),'Threshold',str(threshold))
        if op is not None:setv(rule(r),'Operator',op)
    def duplicate(r,k,ident):
        a=find(r,k,ident);r.insert(r.index(a)+1,deepcopy(a))
    def repeat(r,same=False):
        a=qa(r);b=deepcopy(a);r.insert(r.index(a)+1,b);setv(b,'AssessmentIdentifier','QA_REPEAT');setv(b,'AssessedAt','2026-12-01T11:44:00+03:00' if same else '2026-12-01T08:45:00Z')
    def invalid_input(r):
        # Keep execution and event valid, but reference a different completed validation run.
        setv(qa(r),'ExecutionRef','VALIDATE_002')
    def incomplete_validation(r):
        e=find(r,'MLExecution','VALIDATE_001');setv(e,'Status','RUNNING');rm(e,'EndTime')
    def blank_evidence(r):add(qa(r),'EvidenceRef','  ')
    yield 'v04_valid_all_quality_records','OK',lambda r:None,None
    yield 'v04_valid_quality_optional_old_document','OK',lambda r:[r.remove(n) for k in ('QualityMetric','QualityRule','QualityAssessment') for n in r.findall('ml:'+k,NS)],None
    yield 'v04_valid_zero_denominator','OK',lambda r:numbers(r,0,0,None,'NOT_EVALUABLE'),None
    yield 'v04_valid_zero_numerator','OK',lambda r:numbers(r,0,1000,'0','FAIL'),None
    yield 'v04_valid_boundary_ge','OK',lambda r:numbers(r,99,100,'0.99','PASS'),None
    yield 'v04_valid_rounding_below_threshold','OK',lambda r:numbers(r,9899999,10000000,'0.990000','FAIL'),None
    yield 'v04_valid_half_up','OK',lambda r:numbers(r,1,2000000,'0.000001','FAIL'),None
    yield 'v04_valid_le','OK',lambda r:numbers(r,2,3,'0.666667','PASS','0.7','LE'),None
    yield 'v04_valid_eq','OK',lambda r:numbers(r,1,2,'0.5','PASS','0.5','EQ'),None
    yield 'v04_valid_eq_rounded_not_equal','OK',lambda r:numbers(r,1,3,'0.333333','FAIL','0.333333','EQ'),None
    yield 'v04_valid_large_exact_counts','OK',lambda r:numbers(r,10**40-1,10**40,'1','FAIL','1','GE'),None
    yield 'v04_valid_repeated_assessment','OK',repeat,None
    yield 'v04_valid_evidence_uri','OK',lambda r:add(qa(r),'EvidenceRef','urn:mldg:demo:evidence:001'),None
    yield 'v04_valid_assessed_at_offset','OK',lambda r:setv(qa(r),'AssessedAt','2026-12-01T11:44:00+03:00'),None
    yield 'v04_duplicate_metric','XSD',lambda r:duplicate(r,'QualityMetric','MET_COMPLETENESS'),None
    yield 'v04_duplicate_rule','XSD',lambda r:duplicate(r,'QualityRule','QR_COMP_001'),None
    yield 'v04_duplicate_assessment','XSD',lambda r:duplicate(r,'QualityAssessment','QA_COMP_001'),None
    yield 'v04_duplicate_rule_time','XSD',lambda r:(repeat(r),setv(find(r,'QualityAssessment','QA_REPEAT'),'AssessedAt','2026-12-01T08:44:00Z')),None
    yield 'v04_duplicate_rule_time_utc_offset','XSD',lambda r:repeat(r,True),None
    yield 'v04_unknown_metric_ref','XSD',lambda r:setv(rule(r),'MetricRef','MISSING'),None
    yield 'v04_unknown_dataset_ref','XSD',lambda r:setv(rule(r),'DatasetRef','MISSING'),None
    yield 'v04_unknown_field_ref','XSD',lambda r:setv(rule(r),'FieldRef','MISSING'),None
    yield 'v04_unknown_rule_ref','XSD',lambda r:setv(qa(r),'RuleRef','MISSING'),None
    yield 'v04_unknown_execution_ref','XSD',lambda r:setv(qa(r),'ExecutionRef','MISSING'),None
    yield 'v04_unknown_characteristic','XSD',lambda r:setv(metric(r),'QualityCharacteristic','ACCURACY'),None
    yield 'v04_unknown_method','XSD',lambda r:setv(metric(r),'MeasurementMethod','UNKNOWN'),None
    yield 'v04_unknown_unit','XSD',lambda r:setv(metric(r),'Unit','PERCENT'),None
    yield 'v04_unknown_operator','XSD',lambda r:setv(rule(r),'Operator','GT'),None
    yield 'v04_unknown_result','XSD',lambda r:setv(qa(r),'Result','OK'),None
    yield 'v04_threshold_above_one','XSD',lambda r:setv(rule(r),'Threshold','1.5'),None
    yield 'v04_threshold_negative','XSD',lambda r:setv(rule(r),'Threshold','-0.01'),None
    yield 'v04_negative_count','XSD',lambda r:setv(qa(r),'Numerator','-1'),None
    yield 'v04_measured_out_of_range','XSD',lambda r:setv(qa(r),'MeasuredValue','1.01'),None
    yield 'v04_measured_precision','XSD',lambda r:setv(qa(r),'MeasuredValue','0.1234567'),None
    yield 'v04_missing_denominator','XSD',lambda r:rm(qa(r),'Denominator'),None
    yield 'v04_method_version_zero','XSD',lambda r:setv(metric(r),'MethodVersion','0'),None
    yield 'v04_cross_type_id','SEMANTIC',lambda r:setv(qa(r),'AssessmentIdentifier','DS_V1'),'ID'
    yield 'v04_method_mismatch','SEMANTIC',lambda r:setv(metric(r),'MeasurementMethod','DOMAIN_MATCH_RATIO_V1'),'BR-09'
    yield 'v04_unsupported_method_version','SEMANTIC',lambda r:setv(metric(r),'MethodVersion','2'),'BR-09'
    yield 'v04_blank_metric_description','SEMANTIC',lambda r:setv(metric(r),'Description','  '),'BR-09'
    yield 'v04_blank_rule_description','SEMANTIC',lambda r:setv(rule(r),'Description','  '),'BR-10'
    yield 'v04_model_target','SEMANTIC',lambda r:setv(rule(r),'DatasetRef','MODEL_V1'),'BR-10'
    yield 'v04_missing_field','SEMANTIC',lambda r:rm(rule(r),'FieldRef'),'BR-10'
    yield 'v04_wrong_field_version','SEMANTIC',lambda r:setv(rule(r),'FieldRef','F_SPEND_V2'),'BR-10'
    yield 'v04_wrong_execution_type','SEMANTIC',lambda r:setv(qa(r),'ExecutionRef','TRAIN_001'),'BR-11'
    yield 'v04_incomplete_validation','SEMANTIC',incomplete_validation,'BR-11'
    yield 'v04_missing_dataset_input','SEMANTIC',invalid_input,'BR-11'
    yield 'v04_assessed_before_start','SEMANTIC',lambda r:setv(qa(r),'AssessedAt','2026-12-01T08:34:59Z'),'BR-11'
    yield 'v04_assessed_after_end','SEMANTIC',lambda r:setv(qa(r),'AssessedAt','2026-12-01T08:45:01Z'),'BR-11'
    yield 'v04_assessed_before_input','SEMANTIC',lambda r:change(r,'MLEvent','EV_VALID_001','EventTime','2026-12-01T08:44:01Z'),'BR-11'
    yield 'v04_timezone_missing','SEMANTIC',lambda r:setv(qa(r),'AssessedAt','2026-12-01T08:44:00'),'TIME'
    yield 'v04_blank_evidence','SEMANTIC',blank_evidence,'BR-11'
    yield 'v04_numerator_exceeds_denominator','SEMANTIC',lambda r:setv(qa(r),'Numerator','1001'),'BR-11'
    yield 'v04_zero_denominator_pass','SEMANTIC',lambda r:numbers(r,0,0,None,'PASS'),'BR-11'
    yield 'v04_zero_denominator_measured','SEMANTIC',lambda r:numbers(r,0,0,'0','NOT_EVALUABLE'),'BR-11'
    yield 'v04_zero_denominator_positive_numerator','SEMANTIC',lambda r:numbers(r,1,0,None,'NOT_EVALUABLE'),'BR-11'
    yield 'v04_missing_measured','SEMANTIC',lambda r:rm(qa(r),'MeasuredValue'),'BR-11'
    yield 'v04_wrong_measured','SEMANTIC',lambda r:setv(qa(r),'MeasuredValue','0.98'),'BR-11'
    yield 'v04_false_pass','SEMANTIC',lambda r:numbers(r,980,1000,'0.98','PASS'),'BR-11'
    yield 'v04_false_fail','SEMANTIC',lambda r:setv(qa(r),'Result','FAIL'),'BR-11'
    yield 'v04_nonzero_not_evaluable','SEMANTIC',lambda r:setv(qa(r),'Result','NOT_EVALUABLE'),'BR-11'
    yield 'v04_rounded_false_pass','SEMANTIC',lambda r:numbers(r,9899999,10000000,'0.99','PASS'),'BR-11'
    yield 'v04_eq_false_pass','SEMANTIC',lambda r:numbers(r,1,3,'0.333333','PASS','0.333333','EQ'),'BR-11'
    yield 'v04_le_false_pass','SEMANTIC',lambda r:numbers(r,3,4,'0.75','PASS','0.7','LE'),'BR-11'

def regression_base():
    r=v02_base()
    # Preserve v0.1 test assumptions (two artifacts, one execution), while validating the current v0.2 schema.
    for name,indices in [('DMMMSnapshot',[1]),('MLArtifact',[2]),('DatasetField',[3,2]),('DatasetMapping',[3,2])]:
        for i in indices:r.remove(item(r,name,i))
    return r

def governance_record(r,kind,fields):
    n=E.Element('{'+M+'}'+kind)
    for k,v in fields:add(n,k,v)
    order=['MLContext','DMMMSnapshot','MLArtifact','MLExecution','MLEvent','DatasetField','DatasetMapping','AttributeUsage','QualityMetric','QualityRule','QualityAssessment','ResponsibleParty','ResponsibilityAssignment','GovernancePolicy','PolicyDecision']
    pos=next((i for i,c in enumerate(r) if order.index(E.QName(c).localname)>order.index(kind)),len(r))
    r.insert(pos,n);return n

def regression_governance(r):
    """Supply only newly required roles to historical fixtures; no policies invented."""
    from validate_mldg import token
    governance_record(r,'ResponsibleParty',[('PartyIdentifier','REGRESSION_PARTY_V05'),('PartyKind','TEAM'),('Name','Synthetic regression party')])
    seen=set()
    for kind,key,target,role,condition in [
        ('MLArtifact','ArtifactIdentifier','ArtifactRef','OWNER',lambda n:n.findtext('ml:ArtifactKind',namespaces=NS)=='DATASET'),
        ('MLExecution','ExecutionIdentifier','ExecutionRef','OPERATOR',lambda n:n.findtext('ml:ExecutionType',namespaces=NS)=='MODEL_TRAINING' and n.findtext('ml:Status',namespaces=NS)!='PLANNED')]:
        for n in r.findall('ml:'+kind,NS):
            ident=n.findtext('ml:'+key,namespaces=NS)
            if not ident or not token(ident) or not condition(n) or (target,token(ident)) in seen:continue
            seen.add((target,token(ident)))
            governance_record(r,'ResponsibilityAssignment',[('AssignmentIdentifier',f'REGRESSION_ASG_{len(seen)}'),('PartyRef','REGRESSION_PARTY_V05'),(target,ident),('Role',role),('ValidFrom','0001-01-01T00:00:00Z')])

def v05_cases():
    keys={'ResponsibleParty':'PartyIdentifier','ResponsibilityAssignment':'AssignmentIdentifier','GovernancePolicy':'PolicyIdentifier','PolicyDecision':'DecisionIdentifier','MLExecution':'ExecutionIdentifier','QualityAssessment':'AssessmentIdentifier','QualityRule':'RuleIdentifier','MLArtifact':'ArtifactIdentifier'}
    def find(r,k,i):return next(n for n in r.findall('ml:'+k,NS) if n.findtext('ml:'+keys[k],namespaces=NS)==i)
    def ch(r,k,i,f,v):setv(find(r,k,i),f,v)
    def delete(r,k,i):r.remove(find(r,k,i))
    def dup(r,k,i,new=None):
        n=find(r,k,i);c=deepcopy(n);r.insert(r.index(n)+1,c)
        if new:setv(c,keys[k],new)
        return c
    def before(n,k,v,ref):
        e=E.Element('{'+M+'}'+k);e.text=v;n.insert(n.index(n.find('ml:'+ref,NS)),e)
    def policy(r,i='POL_DS_V1'):return find(r,'GovernancePolicy',i)
    def decision(r,i='DEC_001'):return find(r,'PolicyDecision',i)
    def assignment(r,i='ASG_01'):return find(r,'ResponsibilityAssignment',i)
    def new_assessment(r,result='PASS',t='2026-12-01T08:45:00Z',later_run=False):
        a=dup(r,'QualityAssessment','QA_COMP_001','QA_NEW');setv(a,'AssessedAt',t)
        if result=='FAIL':setv(a,'Numerator','980');setv(a,'MeasuredValue','0.98');setv(a,'Result','FAIL')
        if later_run:
            # separate validation ending after the first decision, before training
            x=dup(r,'MLExecution','VALIDATE_001','VALIDATE_NEW');setv(x,'StartTime','2026-12-01T08:46:00Z');setv(x,'EndTime','2026-12-01T08:55:00Z')
            e=deepcopy(next(n for n in r.findall('ml:MLEvent',NS) if n.findtext('ml:EventIdentifier',namespaces=NS)=='EV_VALID_001'));r.insert(r.index(r.findall('ml:MLEvent',NS)[-1])+1,e)
            setv(e,'EventIdentifier','EV_VALID_NEW');setv(e,'ExecutionRef','VALIDATE_NEW');setv(e,'EventTime','2026-12-01T08:46:00Z');setv(a,'ExecutionRef','VALIDATE_NEW');setv(a,'AssessedAt','2026-12-01T08:49:00Z')
        return a
    def later_decision(r,outcome='REJECTED',update=False):
        d=dup(r,'PolicyDecision','DEC_001','DEC_NEW');setv(d,'DecidedAt','2026-12-01T08:56:00Z');setv(d,'Decision',outcome)
        if update:d.findall('ml:AssessmentRef',NS)[0].text='QA_NEW'
        return d
    def new_policy(r,overlap=True):
        p=dup(r,'GovernancePolicy','POL_DS_V1','POL_NEW');setv(p,'Version','2');setv(p,'EffectiveFrom','2026-12-01T08:55:00Z')
        if not overlap:before(policy(r),'EffectiveTo','2026-12-01T08:55:00Z','Description')
        return p
    def no_policy(r):delete(r,'PolicyDecision','DEC_001');delete(r,'ResponsibilityAssignment','ASG_11');delete(r,'GovernancePolicy','POL_DS_V1')
    def boundary_assignment(r):
        a=assignment(r);add(a,'ValidTo','2026-12-01T08:30:00Z');b=dup(r,'ResponsibilityAssignment','ASG_01','ASG_NEW');setv(b,'ValidFrom','2026-12-01T08:30:00Z');rm(b,'ValidTo')
    def rejected_missing(r):
        d=decision(r,'DEC_002');[d.remove(n) for n in d.findall('ml:AssessmentRef',NS)]
    def renew(r):new_assessment(r,later_run=True);later_decision(r,'APPROVED',True)
    def valid_expired(r):before(policy(r),'EffectiveTo','2026-12-01T08:55:00Z','Description')
    def expired_approver(r):add(assignment(r,'ASG_11'),'ValidTo','2026-12-01T08:51:00Z')
    def new_assignment(r):return dup(r,'ResponsibilityAssignment','ASG_01','ASG_NEW')
    def add_target(r):before(assignment(r),'SnapshotRef','S1','ArtifactRef')
    def repeated_rule(r):before(policy(r),'RuleRef','QR_COMP_001','DecisionMode')
    def repeated_evidence(r):before(decision(r),'AssessmentRef','QA_COMP_001','Decision')
    def same_instant(r):d=dup(r,'PolicyDecision','DEC_001','DEC_NEW');setv(d,'DecidedAt','2026-12-01T11:50:00+03:00')
    def missing_evidence(r):rm(decision(r),'AssessmentRef')
    def wrong_policy_version(r):p=dup(r,'GovernancePolicy','POL_DS_V1','POL_NEW')
    def wrong_decision_input(r):
        # otherwise correct planned target; point to completed training using a different dataset
        ch(r,'PolicyDecision','DEC_002','ExecutionRef','TRAIN_002')
    def fail_before(r):
        a=find(r,'QualityAssessment','QA_COMP_001');setv(a,'Numerator','980');setv(a,'MeasuredValue','0.98');setv(a,'Result','FAIL')
    def unevaluable(r):
        a=find(r,'QualityAssessment','QA_COMP_001');setv(a,'Numerator','0');setv(a,'Denominator','0');rm(a,'MeasuredValue');setv(a,'Result','NOT_EVALUABLE')
    def reject_actual(r):ch(r,'PolicyDecision','DEC_001','Decision','REJECTED')
    def not_yet_completed(r):ch(r,'PolicyDecision','DEC_001','DecidedAt','2026-12-01T08:44:30Z')
    def cross_context(r):
        c=clone(r,'MLContext');setv(c,'ContextIdentifier','CTX_OTHER');ch(r,'MLExecution','TRAIN_RAW_003','ContextRef','CTX_OTHER')
    def no_policy_boundary(r):new_policy(r,False); # new policy active, no approval: reject
    yield 'v05_valid_all_governance','OK',lambda r:None,None
    yield 'v05_valid_rejected_without_evidence','OK',rejected_missing,None
    yield 'v05_valid_no_effective_policy','OK',no_policy,None
    yield 'v05_valid_expired_policy_history','OK',valid_expired,None
    yield 'v05_valid_expired_approver_history','OK',expired_approver,None
    yield 'v05_valid_adjacent_assignments','OK',boundary_assignment,None
    yield 'v05_valid_renewed_approval','OK',renew,None
    yield 'v05_valid_multiple_owners','OK',lambda r:setv(new_assignment(r),'PartyRef','ML_ENGINEER_01'),None
    yield 'v05_valid_rejected_human_decision','OK',lambda r:ch(r,'PolicyDecision','DEC_002','Reason','Human declined training.'),None
    yield 'v05_valid_decision_timezone','OK',lambda r:ch(r,'PolicyDecision','DEC_001','DecidedAt','2026-12-01T11:50:00+03:00'),None
    for k,i in [('ResponsibleParty','DATA_SCIENCE_TEAM'),('ResponsibilityAssignment','ASG_01'),('GovernancePolicy','POL_DS_V1'),('PolicyDecision','DEC_001')]:
        yield 'v05_duplicate_'+k,'XSD',lambda r,k=k,i=i:dup(r,k,i),None
    for k,i,f in [('ResponsibilityAssignment','ASG_01','PartyRef'),('ResponsibilityAssignment','ASG_01','ArtifactRef'),('ResponsibilityAssignment','ASG_06','SnapshotRef'),('ResponsibilityAssignment','ASG_08','ExecutionRef'),('ResponsibilityAssignment','ASG_11','PolicyRef'),('GovernancePolicy','POL_DS_V1','DatasetRef'),('GovernancePolicy','POL_DS_V1','RuleRef'),('PolicyDecision','DEC_001','PolicyRef'),('PolicyDecision','DEC_001','ExecutionRef'),('PolicyDecision','DEC_001','DatasetRef'),('PolicyDecision','DEC_001','DecidedByRef'),('PolicyDecision','DEC_001','AssessmentRef')]:
        yield 'v05_unknown_'+k+'_'+f,'XSD',lambda r,k=k,i=i,f=f:ch(r,k,i,f,'NO_RECORD'),None
    yield 'v05_double_target','XSD',add_target,None
    yield 'v05_no_target','XSD',lambda r:rm(assignment(r),'ArtifactRef'),None
    yield 'v05_no_rule','XSD',lambda r:[policy(r).remove(n) for n in policy(r).findall('ml:RuleRef',NS)],None
    yield 'v05_duplicate_policy_family_version','XSD',wrong_policy_version,None
    for k,i,f,v in [('ResponsibleParty','DATA_SCIENCE_TEAM','PartyKind','ROBOT'),('ResponsibilityAssignment','ASG_01','Role','ADMIN'),('GovernancePolicy','POL_DS_V1','DecisionMode','ANY_RULE'),('GovernancePolicy','POL_DS_V1','ApplicableExecutionType','DATA_PREPARATION'),('PolicyDecision','DEC_001','Decision','MAYBE'),('GovernancePolicy','POL_DS_V1','Version','0')]:
        yield 'v05_invalid_'+f,'XSD',lambda r,k=k,i=i,f=f,v=v:ch(r,k,i,f,v),None
    yield 'v05_cross_entity_id','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','DecisionIdentifier','DS_V1'),'ID'
    yield 'v05_party_blank_description','SEMANTIC',lambda r:add(find(r,'ResponsibleParty','DATA_SCIENCE_TEAM'),'Description','  '),'BR-12'
    yield 'v05_wrong_role_target','SEMANTIC',lambda r:ch(r,'ResponsibilityAssignment','ASG_01','Role','APPROVER'),'BR-13'
    yield 'v05_assignment_invalid_interval','SEMANTIC',lambda r:add(assignment(r),'ValidTo','2026-12-01T08:00:00Z'),'BR-13'
    yield 'v05_assignment_overlap','SEMANTIC',new_assignment,'BR-13'
    yield 'v05_missing_dataset_owner','SEMANTIC',lambda r:delete(r,'ResponsibilityAssignment','ASG_01'),'BR-13'
    yield 'v05_owner_expired_at_creation','SEMANTIC',lambda r:add(assignment(r),'ValidTo','2026-12-01T08:30:00Z'),'BR-13'
    yield 'v05_operator_missing','SEMANTIC',lambda r:delete(r,'ResponsibilityAssignment','ASG_08'),'BR-13'
    yield 'v05_operator_starts_late','SEMANTIC',lambda r:ch(r,'ResponsibilityAssignment','ASG_08','ValidFrom','2026-12-01T09:00:01Z'),'BR-13'
    yield 'v05_policy_not_dataset','SEMANTIC',lambda r:ch(r,'GovernancePolicy','POL_DS_V1','DatasetRef','MODEL_V1'),'BR-14'
    yield 'v05_wrong_rule_dataset','SEMANTIC',lambda r:ch(r,'GovernancePolicy','POL_DS_V1','RuleRef','QR_COMP_002'),'BR-14'
    yield 'v05_duplicate_rule_ref','SEMANTIC',repeated_rule,'BR-14'
    yield 'v05_policy_overlap','SEMANTIC',new_policy,'BR-14'
    yield 'v05_policy_invalid_interval','SEMANTIC',lambda r:before(policy(r),'EffectiveTo','2026-12-01T08:00:00Z','Description'),'BR-14'
    yield 'v05_policy_blank_description','SEMANTIC',lambda r:ch(r,'GovernancePolicy','POL_DS_V1','Description','  '),'BR-14'
    yield 'v05_decision_wrong_dataset','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','DatasetRef','DS_V2'),'BR-15'
    yield 'v05_decision_wrong_execution_type','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','ExecutionRef','VALIDATE_001'),'BR-15'
    yield 'v05_decision_wrong_actual_input','SEMANTIC',wrong_decision_input,'BR-15'
    yield 'v05_decision_cross_context','SEMANTIC',cross_context,'BR-15'
    yield 'v05_decision_before_dataset','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','DecidedAt','2026-12-01T08:29:00Z'),'BR-15'
    yield 'v05_decision_not_effective','SEMANTIC',lambda r:ch(r,'GovernancePolicy','POL_DS_V1','EffectiveFrom','2026-12-01T08:51:00Z'),'BR-15'
    yield 'v05_decision_expiry_boundary','SEMANTIC',lambda r:before(policy(r),'EffectiveTo','2026-12-01T08:50:00Z','Description'),'BR-15'
    yield 'v05_unauthorized_party','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','DecidedByRef','DATA_SCIENCE_TEAM'),'BR-15'
    yield 'v05_approver_expiry_boundary','SEMANTIC',lambda r:add(assignment(r,'ASG_11'),'ValidTo','2026-12-01T08:50:00Z'),'BR-15'
    yield 'v05_decision_at_training_start','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','DecidedAt','2026-12-01T09:00:00Z'),'BR-15'
    yield 'v05_decision_without_timezone','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','DecidedAt','2026-12-01T08:50:00'),'TIME'
    yield 'v05_duplicate_utc_decision','SEMANTIC',same_instant,'BR-15'
    yield 'v05_duplicate_evidence','SEMANTIC',repeated_evidence,'BR-15'
    yield 'v05_wrong_evidence','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','AssessmentRef','QA_COMP_002'),'BR-15'
    yield 'v05_missing_approval_evidence','SEMANTIC',missing_evidence,'BR-15'
    yield 'v05_approval_with_fail','SEMANTIC',fail_before,'BR-15'
    yield 'v05_approval_with_not_evaluable','SEMANTIC',unevaluable,'BR-15'
    yield 'v05_evidence_not_completed_yet','SEMANTIC',not_yet_completed,'BR-15'
    yield 'v05_blank_reason','SEMANTIC',lambda r:ch(r,'PolicyDecision','DEC_001','Reason','  '),'BR-15'
    yield 'v05_missing_decision_at_start','SEMANTIC',lambda r:delete(r,'PolicyDecision','DEC_001'),'BR-15'
    yield 'v05_training_after_rejection','SEMANTIC',reject_actual,'BR-15'
    yield 'v05_later_rejection','SEMANTIC',later_decision,'BR-15'
    yield 'v05_stale_evidence_at_decision','SEMANTIC',new_assessment,'BR-15'
    yield 'v05_stale_evidence_at_start','SEMANTIC',lambda r:new_assessment(r,later_run=True),'BR-15'
    yield 'v05_new_failed_evidence_at_start','SEMANTIC',lambda r:new_assessment(r,'FAIL',later_run=True),'BR-15'
    yield 'v05_new_policy_requires_new_approval','SEMANTIC',no_policy_boundary,'BR-15'


# Expected rule families for pre-v0.3 tests, fixed from reviewed v0.6 baseline.
LEGACY_RULES = {'invalid_blank_description': 'BR-02',
 'invalid_blank_uri': 'BR-01',
 'invalid_missing_timezone': 'TIME',
 'invalid_time_order': 'BR-02',
 'invalid_running_with_end': 'BR-02',
 'invalid_completed_without_start': 'BR-02',
 'invalid_planned_event': 'BR-03',
 'invalid_completed_no_input': 'BR-02',
 'invalid_completed_no_output': 'BR-02',
 'invalid_cross_context': 'BR-04',
 'invalid_cross_type_id': 'ID',
 'invalid_external_producer': 'BR-01',
 'invalid_local_no_producer': 'BR-01',
 'invalid_event_outside_time': 'BR-03',
 'invalid_input_before_creation': 'BR-03',
 'invalid_wrong_model_producer': 'BR-01',
 'invalid_coverage_output': 'BR-03',
 'invalid_family_kind_change': 'BR-01',
 'invalid_same_input_output': 'BR-03',
 'invalid_multiple_producers': 'BR-01',
 'invalid_dependency_cycle': 'BR-03',
 'v02_snapshot_hash_mismatch': 'BR-05',
 'v02_unsupported_schema_version': 'BR-05',
 'v02_invalid_inner_core_attribute': 'BR-05',
 'v02_invalid_inner_core_cardinality': 'BR-05',
 'v02_invalid_inner_value_check': 'BR-05',
 'v02_missing_dataset_binding': 'BR-01',
 'v02_model_cannot_bind_dataset': 'BR-01',
 'v02_missing_selected_model': 'BR-01',
 'v02_dataset_without_fields': 'BR-01',
 'v02_field_on_model': 'BR-06',
 'v02_missing_decimal_scale': 'BR-06',
 'v02_scale_exceeds_precision': 'BR-06',
 'v02_precision_on_string': 'BR-06',
 'v02_length_on_decimal': 'BR-06',
 'v02_wrong_source_snapshot': 'BR-07',
 'v02_missing_source_membership': 'BR-07',
 'v02_wrong_source_model': 'BR-07',
 'v02_source_exists_only_in_other_snapshot': 'BR-07',
 'v02_cast_without_description': 'BR-07',
 'v02_duplicate_mapping': 'BR-07',
 'v02_mapping_without_execution': 'BR-07',
 'v02_mapping_wrong_output': 'BR-07',
 'v02_self_mapping': 'BR-07',
 'v02_cross_context_transformation': 'BR-04',
 'v02_missing_usage_coverage': 'BR-03',
 'v02_usage_on_output': 'BR-08',
 'v02_usage_wrong_dataset': 'BR-08',
 'v02_usage_wrong_execution': 'BR-08',
 'v02_expected_type_pair_incomplete': 'BR-08',
 'v02_cross_entity_id': 'ID'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--keep-failures',action='store_true',help='Save only unexpected failures under tests/failures');args=p.parse_args()
    schema=E.XMLSchema(E.parse(str(ROOT/'MLDG_MM.xsd'),parser()));results=[]
    with TemporaryDirectory(prefix='mldg-tests-') as tmp:
        folder=Path(tmp);rbase=regression_base()
        for group,base,collection in [('v0.1 regression',rbase,cases()),('v0.2 regression',v02_base(),v02_cases()),('v0.3 regression',v03_base(),v03_cases()),('v0.4 regression',BASE,v04_cases()),('v0.5',GOV_BASE,v05_cases())]:
            for case in collection:
                name,expected,mutate=case[:3]; rule=case[3] if len(case)>3 else LEGACY_RULES.get(name)
                if expected == 'SEMANTIC' and rule is None:
                    raise AssertionError(f'Missing expected rule for {name}')
                r=deepcopy(base);mutate(r)
                if group!='v0.5':regression_governance(r)
                path=folder/(name+'.xml');E.ElementTree(r).write(str(path),encoding='UTF-8',xml_declaration=True,pretty_print=True)
                ok,layer,msg=validate_file(path,schema);passed=(layer==expected and ok==(expected=='OK') and (rule is None or msg.startswith(rule+':')))
                if not passed and args.keep_failures:
                    target=ROOT/'tests'/'failures';target.mkdir(exist_ok=True);(target/path.name).write_bytes(path.read_bytes())
                results.append(dict(group=group,test=name,expected=expected,actual=layer,passed=passed,message=msg,expected_rule=rule))
        path=folder/'invalid_doctype.xml';path.write_bytes(b'<!DOCTYPE ml:MLDGMetadata []>\n'+E.tostring(BASE));ok,layer,msg=validate_file(path,schema);results.append(dict(group='v0.1 regression',test='invalid_doctype',expected='XML',actual=layer,passed=not ok and layer=='XML',message=msg))
    lines=[f"{'PASS' if r['passed'] else 'FAIL'} | {r['group']} | {r['test']} | expected={r['expected']} actual={r['actual']} | {r['message']}" for r in results]
    for group in ('v0.1 regression','v0.2 regression','v0.3 regression','v0.4 regression','v0.5'):
        group_results=[r for r in results if r['group']==group];lines.append(f"{group}: {sum(r['passed'] for r in group_results)}/{len(group_results)} passed")
    total=sum(r['passed'] for r in results);lines.append(f'{total}/{len(results)} tests passed')
    print('\n'.join(lines));(ROOT/'tests'/'mldg_test_results.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8');(ROOT/'tests'/'mldg_test_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8');return 0 if total==len(results) else 1
if __name__=='__main__':raise SystemExit(main())

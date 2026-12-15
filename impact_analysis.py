"""MLDG-MM v0.6: read-only, version-aware potential impact analysis."""
import argparse
import json
import sys
from collections import defaultdict, deque
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tests'))
from validate_mldg import (NS, parser, token, val, semantic_checks,
                           dependency_checks, lifecycle_checks, quality_checks,
                           governance_checks)

REP = ('DatatypeScheme', 'DatatypeName', 'Precision', 'Scale', 'Length', 'Nullable', 'Unit')
KINDS = {'MLArtifact':'Artifact', 'MLExecution':'Execution', 'MLEvent':'Event',
         'DMMMSnapshot':'Snapshot', 'DatasetField':'Field', 'DatasetMapping':'Mapping',
         'AttributeUsage':'Usage', 'QualityMetric':'Metric', 'QualityRule':'Rule',
         'QualityAssessment':'Assessment', 'GovernancePolicy':'Policy', 'PolicyDecision':'Decision',
         'ResponsibleParty':'Party', 'ResponsibilityAssignment':'Assignment'}


def load_validated(path):
    """Validate the same parsed tree that is analyzed; never resolve external entities."""
    doc = etree.parse(str(path), parser())
    if doc.docinfo.doctype:
        raise ValueError('DOCTYPE not allowed')
    schema = etree.XMLSchema(etree.parse(str(ROOT / 'MLDG_MM.xsd'), parser()))
    schema.assertValid(doc)
    for check in (semantic_checks, dependency_checks, lifecycle_checks, quality_checks, governance_checks):
        check(doc)
    return doc


def representation(field):
    if field is None:
        return None
    result = {k: val(field, k) for k in REP}
    for k in ('Precision', 'Scale', 'Length'):
        if result[k] is not None:
            result[k] = int(result[k])
    result['Nullable'] = result['Nullable'] in ('true', '1')
    return result


def dval(node, key):
    if node is None:
        return None
    text = node.findtext('d:' + key, namespaces=NS)
    return None if text is None else token(text)


def refs(node, key):
    return [token(n.text) for n in node.findall('ml:' + key, NS)]


def diff(a, b):
    return {k: {'old': a.get(k), 'new': b.get(k)} for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)}


class ImpactAnalyzer:
    def __init__(self, doc):
        self.index = {kind: {val(n, prefix+'Identifier'): n for n in doc.getroot().findall('ml:'+kind, NS)}
                      for kind, prefix in KINDS.items()}
        self.art = self.index['MLArtifact']; self.ex = self.index['MLExecution']
        self.fields = self.index['DatasetField']; self.snap = self.index['DMMMSnapshot']
        self.by_dataset = defaultdict(dict); self.mapping_from = defaultdict(list)
        self.mapping_to = defaultdict(list); self.source_fields = defaultdict(list)
        self.usage = defaultdict(list); self.inputs = defaultdict(list); self.outputs = defaultdict(list)
        for fid, f in self.fields.items():
            self.by_dataset[val(f,'DatasetArtifactRef')][val(f,'LogicalFieldIdentifier')] = fid
        for mid, m in sorted(self.index['DatasetMapping'].items()):
            target = val(m,'TargetFieldRef'); source = val(m,'SourceFieldRef')
            self.mapping_to[target].append((mid,m))
            if source is not None:
                self.mapping_from[source].append((mid,m))
            else:
                ds = m.find('ml:DMMMSource', NS)
                key = tuple(val(ds,k) for k in ('SnapshotRef','DataModelIdentifier','EntityIdentifier','AttributeIdentifier'))
                self.source_fields[key].append((mid,target))
        for uid,u in sorted(self.index['AttributeUsage'].items()):
            self.usage[val(u,'FieldRef')].append((uid,u))
        for eid,e in sorted(self.index['MLEvent'].items()):
            (self.inputs if val(e,'Direction')=='INPUT' else self.outputs)[val(e,'ArtifactRef') if val(e,'Direction')=='INPUT' else val(e,'ExecutionRef')].append((eid,e))

    def source_definition(self, sid, model, entity, attr):
        """Relevant DMMM definitions, not the entire snapshot or its hash."""
        root = self.snap[sid].find('d:DMMMMetadata', NS)
        def find(parent, kind, **keys):
            return next((n for n in parent.findall('d:'+kind, NS) if all(dval(n,k)==v for k,v in keys.items())), None)
        member = find(root,'DataModelAttribute',DataModelIdentifier=model,EntityIdentifier=entity,AttributeIdentifier=attr)
        if member is None:
            return None
        ent = find(root,'Entity',EntityIdentifier=entity)
        a = find(ent,'Attribute',AttributeIdentifier=attr)
        domain = find(root,'Domain',DomainIdentifier=dval(a,'DomainIdentifier'))
        dtype = find(root,'AttributeType',AttributeTypeIdentifier=dval(domain,'AttributeTypeIdentifier'))
        model_node = find(root,'DataModel',DataModelIdentifier=model)
        me = find(root,'DataModelEntity',DataModelIdentifier=model,EntityIdentifier=entity)
        parts = [('entity',ent,('GlobalEntityDescription',)), ('attribute',a,('GlobalAttributeDescription','DomainIdentifier')),
                 ('domain',domain,('DomainDescription','AttributeTypeIdentifier','ValueCheckingEntityIdentifier','ValueCheckingAttributeIdentifier')),
                 ('type',dtype,('AttributeTypeDescription',)), ('model',model_node,('DataModelDescription',)),
                 ('model_entity',me,('DataModelEntityDescription',)), ('model_attribute',member,('DataModelAttributeDescription',))]
        return {f'{prefix}.{key}': dval(n,key) for prefix,n,keys in parts for key in keys}

    def source_signatures(self, fid):
        result = {}
        for _,m in self.mapping_to[fid]:
            s = m.find('ml:DMMMSource',NS)
            if s is not None:
                sid,model,ent,attr = (val(s,k) for k in ('SnapshotRef','DataModelIdentifier','EntityIdentifier','AttributeIdentifier'))
                result[(model,ent,attr)] = self.source_definition(sid,model,ent,attr)
        return result

    def trace(self, seeds, counterpart=None):
        """Exact field mappings/usages and coarse artifact propagation kept distinct.
        One deterministic witness per field, usage, event and coarse edge; not all paths.
        """
        field_paths = {}; mapping_rows = {}; usages = {}; coverage = {}; execution_rows = {}; artifact_rows = {}
        coarse_seen = set(); coarse_queue = deque(); queue = deque(seeds)
        def execution(eid, basis, path):
            row = execution_rows.setdefault(eid, {'id':eid,'type':val(self.ex[eid],'ExecutionType'),'status':val(self.ex[eid],'Status'),'evidence':{}})
            row['evidence'].setdefault(basis,path)
        def artifact(aid,basis,path):
            row = artifact_rows.setdefault(aid, {'id':aid,'kind':val(self.art[aid],'ArtifactKind'),'evidence':{}})
            row['evidence'].setdefault(basis,path)
        def output(eid,path, mapped_targets=()):
            for ev_id,ev in self.outputs[eid]:
                aid=val(ev,'ArtifactRef'); p=path+[f'OUTPUT:{ev_id}',f'ARTIFACT:{aid}']
                artifact(aid,'POTENTIAL_OUTPUT',p)
                if aid not in mapped_targets:
                    coarse_queue.append((aid,p))
        while queue:
            fid,path=queue.popleft()
            if fid in field_paths: continue
            field_paths[fid]=path; f=self.fields[fid]; aid=val(f,'DatasetArtifactRef')
            artifact(aid,'FIELD_MEMBERSHIP',path+[f'ARTIFACT:{aid}'])
            mapped_by_exec=defaultdict(set)
            for _,m in self.mapping_from[fid]:
                mapped_by_exec[val(m,'ExecutionRef')].add(val(self.fields[val(m,'TargetFieldRef')],'DatasetArtifactRef'))
            for mid,m in self.mapping_from[fid]:
                target=val(m,'TargetFieldRef'); eid=val(m,'ExecutionRef')
                p=path+[f'MAPPING:{mid}',f'FIELD:{target}']
                mapping_rows[mid]={'id':mid,'source_field':fid,'target_field':target,'execution':eid,'transformation':val(m,'TransformationKind'),'description':val(m,'TransformationDescription'),'path':p}
                queue.append((target,p))
                execution(eid,'DOCUMENTED_MAPPING',path+[f'MAPPING:{mid}',f'EXECUTION:{eid}'])
                output(eid,path+[f'MAPPING:{mid}',f'EXECUTION:{eid}'], mapped_by_exec[eid])
            used_events=set()
            for uid,u in self.usage[fid]:
                eid=val(u,'ExecutionRef'); ev=val(u,'InputEventRef'); used_events.add(ev)
                p=path+[f'USAGE:{uid}',f'INPUT:{ev}',f'EXECUTION:{eid}']
                expected=(val(u,'ExpectedDatatypeScheme'),val(u,'ExpectedDatatypeName'))
                actual=(val(f,'DatatypeScheme'),val(f,'DatatypeName'))
                proposed=counterpart.get(fid) if counterpart else None
                proposed_type=None if proposed is None else (val(self.fields[proposed],'DatatypeScheme'),val(self.fields[proposed],'DatatypeName'))
                def compatibility(t):
                    return 'NOT_DECLARED' if expected[0] is None else ('MATCH' if t==expected else 'MISMATCH')
                usages[uid]={'id':uid,'field':fid,'execution':eid,'input_event':ev,'role':val(u,'UsageRole'),'coverage':val(self.index['MLEvent'][ev],'UsageCoverage'), 'expected_type':list(expected),'recorded_type':list(actual),'recorded_type_check':compatibility(actual),'proposed_field':proposed,'proposed_type':None if proposed_type is None else list(proposed_type),'proposed_type_check':None if proposed_type is None else compatibility(proposed_type),'path':p}
                execution(eid,'DOCUMENTED_USAGE',p); output(eid,p,mapped_by_exec[eid])
            for ev,e in self.inputs[aid]:
                eid=val(e,'ExecutionRef'); cov=val(e,'UsageCoverage')
                status='DOCUMENTED_USAGE' if ev in used_events else ('NO_RECORDED_USAGE_COMPLETE' if cov=='COMPLETE' else 'UNKNOWN_USAGE')
                p=path+[f'INPUT:{ev}',f'EXECUTION:{eid}']
                coverage[(fid,ev)]={'field':fid,'event':ev,'execution':eid,'coverage':cov,'status':status,'path':p}
                if status=='UNKNOWN_USAGE':
                    execution(eid,'UNKNOWN_USAGE',p); output(eid,p,mapped_by_exec[eid])
        # No column-level assertion is manufactured from a dataset/artifact-level edge.
        while coarse_queue:
            aid,path=coarse_queue.popleft()
            if aid in coarse_seen: continue
            coarse_seen.add(aid)
            for ev,e in self.inputs[aid]:
                eid=val(e,'ExecutionRef'); p=path+[f'INPUT:{ev}',f'EXECUTION:{eid}']
                execution(eid,'COARSE_POTENTIAL',p); output(eid,p)
        # Direct source mappings are evidence of origin, not new downstream edges.
        source_mappings=[]
        for fid in sorted(field_paths):
            for mid,m in self.mapping_to[fid]:
                ds=m.find('ml:DMMMSource',NS)
                if ds is not None:
                    source_mappings.append({'id':mid,'target_field':fid,'source':{k:val(ds,k) for k in ('SnapshotRef','DataModelIdentifier','EntityIdentifier','AttributeIdentifier')},'transformation':val(m,'TransformationKind'),'description':val(m,'TransformationDescription')})
        # Contextual quality/governance links are not causal proof.
        related_rules=[]
        for rid,r in sorted(self.index['QualityRule'].items()):
            fid=val(r,'FieldRef'); ds=val(r,'DatasetRef')
            if fid in field_paths or (fid is None and ds in artifact_rows) or (ds in coarse_seen and ds not in {val(self.fields[f],'DatasetArtifactRef') for f in field_paths}):
                related_rules.append({'id':rid,'dataset':ds,'field':fid,'metric':val(r,'MetricRef'),'operator':val(r,'Operator'),'threshold':val(r,'Threshold'),'scope':'FIELD' if fid in field_paths else 'DATASET_REVIEW'})
        rule_ids={r['id'] for r in related_rules}
        assessments=[{'id':aid,'rule':val(a,'RuleRef'),'execution':val(a,'ExecutionRef'),'result':val(a,'Result'),'measured_value':val(a,'MeasuredValue'),'assessed_at':val(a,'AssessedAt')} for aid,a in sorted(self.index['QualityAssessment'].items()) if val(a,'RuleRef') in rule_ids]
        policies=[{'id':pid,'dataset':val(p,'DatasetRef'),'rules':refs(p,'RuleRef'),'related_rules':sorted(rule_ids.intersection(refs(p,'RuleRef'))),'effective_from':val(p,'EffectiveFrom'),'effective_to':val(p,'EffectiveTo')} for pid,p in sorted(self.index['GovernancePolicy'].items()) if val(p,'DatasetRef') in artifact_rows or rule_ids.intersection(refs(p,'RuleRef'))]
        pids={p['id'] for p in policies}
        decisions=[{'id':did,'policy':val(d,'PolicyRef'),'execution':val(d,'ExecutionRef'),'dataset':val(d,'DatasetRef'),'decision':val(d,'Decision'),'decided_by':val(d,'DecidedByRef'),'decided_at':val(d,'DecidedAt'),'assessments':refs(d,'AssessmentRef'),'execution_status':val(self.ex[val(d,'ExecutionRef')],'Status')} for did,d in sorted(self.index['PolicyDecision'].items()) if val(d,'PolicyRef') in pids]
        sids={val(self.art[val(self.fields[f],'DatasetArtifactRef')].find('ml:DatasetBinding',NS),'SnapshotRef') for f in field_paths}
        targets={'ArtifactRef':set(artifact_rows),'ExecutionRef':set(execution_rows)|{d['execution'] for d in decisions}|{a['execution'] for a in assessments},'SnapshotRef':sids,'PolicyRef':pids}
        assignments=[]
        for aid,a in sorted(self.index['ResponsibilityAssignment'].items()):
            for kind,ids in targets.items():
                target=val(a,kind)
                if target in ids:
                    party=val(a,'PartyRef')
                    assignments.append({'id':aid,'party':party,'party_name':val(self.index['ResponsibleParty'][party],'Name'),'target_kind':kind,'target':target,'role':val(a,'Role'),'valid_from':val(a,'ValidFrom'),'valid_to':val(a,'ValidTo')})
        return {'fields':[{'id':f,'dataset':val(self.fields[f],'DatasetArtifactRef'),'path':p} for f,p in sorted(field_paths.items())], 'mappings':list(mapping_rows.values()), 'source_mappings':source_mappings, 'usages':list(usages.values()), 'coverage':list(coverage.values()), 'executions':list(execution_rows.values()), 'artifacts':list(artifact_rows.values()), 'quality_rules':related_rules,'quality_assessments':assessments,'policies':policies,'decisions':decisions,'assignments':assignments}

    def check_pair(self, old, new, indexes, family):
        if old not in indexes or new not in indexes:
            raise ValueError('Unknown old/new identifier')
        a,b=indexes[old],indexes[new]
        if val(a,family)!=val(b,family) or int(val(a,'Version'))>=int(val(b,'Version')):
            raise ValueError('Expected same logical family and strictly increasing versions')

    def dataset(self, old, new):
        self.check_pair(old,new,self.art,'LogicalArtifactIdentifier')
        if any(val(self.art[x],'ArtifactKind')!='DATASET' for x in (old,new)):
            raise ValueError('Both artifacts must be DATASET')
        a,b=self.by_dataset[old],self.by_dataset[new]; changes=[]
        for logical in sorted(a.keys()|b.keys()):
            of,nf=a.get(logical),b.get(logical)
            changeset={}; source_changes=[]
            if of and nf:
                changeset=diff(representation(self.fields[of]),representation(self.fields[nf]))
                changeset.update(diff({'FieldName':val(self.fields[of],'FieldName')},{'FieldName':val(self.fields[nf],'FieldName')}))
                os,ns=self.source_signatures(of),self.source_signatures(nf)
                for key in sorted(os.keys()|ns.keys()):
                    if os.get(key)!=ns.get(key):
                        source_changes.append({'source':list(key),'differences':diff(os.get(key) or {},ns.get(key) or {}),'old_present':key in os,'new_present':key in ns})
                if not changeset and not source_changes: continue
            change={'logical_field':logical,'kind':'ADDED' if of is None else ('REMOVED' if nf is None else 'MODIFIED'),'old_field':of,'new_field':nf,'old_representation':representation(self.fields.get(of)),'new_representation':representation(self.fields.get(nf)),'field_differences':changeset,'source_definition_changes':source_changes}
            change['review_flags'] = ([change['kind']+'_FIELD'] if change['kind'] != 'MODIFIED' else []) + (['REPRESENTATION_CHANGED'] if set(changeset).intersection(REP) else []) + (['FIELD_NAME_CHANGED'] if 'FieldName' in changeset else []) + (['DMMM_DEFINITION_OR_SOURCE_CHANGED'] if source_changes else [])
            change['old_impact']=self.trace([(of,[f'FIELD:{of}'])] if of else [], {of:nf} if of and nf else {})
            change['new_impact']=self.trace([(nf,[f'FIELD:{nf}'])] if nf else [])
            changes.append(change)
        return self.report('DATASET',old,new,changes)

    def snapshot(self, old,new,model,entity,attr):
        self.check_pair(old,new,self.snap,'LogicalSnapshotSeriesIdentifier')
        a,b=(self.source_definition(s,model,entity,attr) for s in (old,new))
        if a is None and b is None: raise ValueError('DMMM source absent in both snapshots')
        changes=[]
        if a!=b:
            change={'source':[model,entity,attr],'kind':'ADDED' if a is None else ('REMOVED' if b is None else 'MODIFIED'),'source_definition_changes':diff(a or {},b or {}),'review_flags':['DMMM_SOURCE_ADDED' if a is None else ('DMMM_SOURCE_REMOVED' if b is None else 'POSSIBLE_SEMANTIC_CHANGE')]}
            for side,sid in [('old',old),('new',new)]:
                seeds=[(f,[f'DMMM:{sid}/{model}/{entity}/{attr}',f'MAPPING:{m}',f'FIELD:{f}']) for m,f in self.source_fields[(sid,model,entity,attr)]]
                change[side+'_impact']=self.trace(seeds)
            changes.append(change)
        return self.report('SNAPSHOT',old,new,changes)

    @staticmethod
    def report(mode,old,new,changes):
        return {'analysis_version':'0.6','mode':mode,'old':old,'new':new,'changes':changes,'limitations':[
            'Potential impact only: historical artifacts and decisions are not modified or invalidated.',
            'Documented usage/mapping is a metadata claim, not verified runtime evidence; absent usage under COMPLETE means no recorded use only.',
            'PARTIAL/UNKNOWN and coarse output/input paths are uncertain; one witness per item/evidence, not all paths. When a mapped output field is known, that field path is preferred to coarse propagation through the whole output dataset; unrecorded additional contributions may be missed.',
            'Expected type comparison checks scheme/name only; a match is not proof of compatibility. Precision, scale, length, nullability and unit changes require separate review. CAST/DERIVED is a declaration, not proof of successful conversion.',
            'Source descriptions may indicate semantic change, not proof of changed meaning; no automatic rename inference. Dataset mode compares direct DMMM source definitions, not arbitrary transformation logic.',
            'Quality/policy/assignment links are historical review context; no notifications, re-approval, or automatic model retraining. Assignment intervals are reported, not asserted currently active.',
            'An added field does not imply old usage; unmapped fields and absent records may conceal dependencies. Analysis is limited to this validated XML document.']}


def render(report):
    lines=[f"MLDG-MM v0.6 | {report['mode']} | {report['old']} -> {report['new']}",f"Changes: {len(report['changes'])}"]
    for c in report['changes']:
        lines.append(f"\n{c['kind']} {c.get('logical_field') or '/'.join(c['source'])}")
        lines.append('Review: '+', '.join(c['review_flags']))
        lines.append(json.dumps(c.get('field_differences',{}),ensure_ascii=False,sort_keys=True))
        lines.append('DMMM changes: '+json.dumps(c['source_definition_changes'],ensure_ascii=False,sort_keys=True))
        for side in ('old','new'):
            impact=c[side+'_impact']; lines.append(f'  {side.upper()} VERSION:')
            for f in impact['fields']:lines.append('    FIELD '+f['id']+' | '+' -> '.join(f['path']))
            for u in impact['usages']:lines.append(f"    USAGE {u['id']} {u['role']} {u['execution']} | recorded={u['recorded_type_check']} proposed={u['proposed_type_check']}")
            for cov in impact['coverage']:
                if cov['status']!='DOCUMENTED_USAGE':lines.append(f"    {cov['status']} {cov['field']} -> {cov['execution']} ({cov['coverage']})")
            for e in impact['executions']:lines.append(f"    EXECUTION {e['id']} [{', '.join(e['evidence'])}]")
            for a in impact['artifacts']:lines.append(f"    ARTIFACT {a['id']} ({a['kind']}) [{', '.join(a['evidence'])}]")
            for m in impact['source_mappings']:lines.append(f"    DMMM MAPPING {m['id']} {m['transformation']}: {'/'.join(m['source'].values())} -> {m['target_field']}")
            for m in impact['mappings']:lines.append(f"    MAPPING {m['id']} {m['transformation']}: {m['source_field']} -> {m['target_field']}")
            for name in ('quality_rules','quality_assessments','policies','decisions','assignments'):
                lines.append(f"    {name}: "+', '.join(x['id']+('='+x.get('decision',x.get('result','')) if name in ('quality_assessments','decisions') else ('='+x['party']+'/'+x['role'] if name=='assignments' else '')) for x in impact[name]))
    lines.extend(['\nLIMITATIONS:']+['- '+x for x in report['limitations']]); return '\n'.join(lines)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--xml',type=Path,default=ROOT/'MLDG_MM_Example.xml'); p.add_argument('--json',type=Path,help='Optional new JSON report path (must not exist)')
    modes=p.add_subparsers(dest='mode',required=True)
    ds=modes.add_parser('dataset'); ds.add_argument('old'); ds.add_argument('new')
    sn=modes.add_parser('snapshot'); sn.add_argument('old'); sn.add_argument('new'); sn.add_argument('model'); sn.add_argument('entity'); sn.add_argument('attribute')
    args=p.parse_args(argv)
    try:
        analyzer=ImpactAnalyzer(load_validated(args.xml))
        report=analyzer.dataset(args.old,args.new) if args.mode=='dataset' else analyzer.snapshot(args.old,args.new,args.model,args.entity,args.attribute)
        if args.json:
            with args.json.open('x',encoding='utf-8') as out:json.dump(report,out,indent=2,ensure_ascii=False);out.write('\n')
        print(render(report));return 0
    except (ValueError,OSError,etree.LxmlError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())

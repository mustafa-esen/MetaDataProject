"""MLDG-MM v0.5: XSD 1.0 and local semantic rules (BR-01–15)."""
from pathlib import Path
from collections import defaultdict, deque
from datetime import date
from fractions import Fraction
import hashlib
import argparse
import re
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
NS = {'ml': 'https://example.org/mldg-mm', 'd': 'https://example.org/dmmm'}


def parser():
    return etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)


def token(s):
    return re.sub(r'[\x20\t\r\n]+', ' ', s).strip(' ')


def val(node, name):
    s = node.findtext('ml:' + name, namespaces=NS)
    return None if s is None else token(s)


def require(condition, rule, message):
    if not condition:
        raise ValueError(f'{rule}: {message}')


def instant(s):
    """Exact fractional seconds, normalized to UTC. Local CE year 1–9999 profile."""
    if s is None:
        return None
    m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d+)?(Z|[+-]\d{2}:\d{2})', s)
    require(m is not None, 'TIME', 'Timezone required; supported years 0001–9999')
    y, mo, d, h, mi, sec = map(int, m.groups()[:6])
    f = Fraction(m[7] or '0')
    zone = m[8]
    offset = 0 if zone == 'Z' else (1 if zone[0] == '+' else -1) * (int(zone[1:3])*60+int(zone[4:6]))
    return Fraction(date(y, mo, d).toordinal()*86400 + h*3600 + mi*60 + sec - offset*60) + f


def semantic_checks(doc):
    root = doc.getroot()
    kinds = [('MLContext','Context'), ('MLArtifact','Artifact'), ('MLExecution','Execution'), ('MLEvent','Event')]
    indexes = [{val(n, k+'Identifier'): n for n in root.findall('ml:'+t, NS)} for t,k in kinds]
    contexts, artifacts, executions, events = indexes
    all_ids = [i for ix in indexes for i in ix]
    require(len(all_ids)==len(set(all_ids)), 'ID', 'Domain IDs must be unique across entity types')
    for n in contexts.values():
        require(bool(val(n,'Description')), 'BR-04', 'Context description cannot be blank')
        instant(val(n,'CreatedAt'))
    family = {}
    for a, n in artifacts.items():
        f = val(n,'LogicalArtifactIdentifier'); signature=(val(n,'ArtifactKind'),val(n,'ContextRef'))
        require(f not in family or family[f]==signature,'BR-01', f'{a}: artifact family kind/context must remain stable')
        family[f]=signature
        instant(val(n,'CreatedAt'))
        require(val(n,'URI') is None or bool(val(n,'URI')), 'BR-01', f'{a}: empty URI')
    times={}
    for e,n in executions.items():
        require(bool(val(n,'Description')), 'BR-02', f'{e}: blank description')
        start,end=instant(val(n,'StartTime')),instant(val(n,'EndTime'))
        status=val(n,'Status'); times[e]=(start,end)
        require((status=='PLANNED' and start is None and end is None) or (status=='RUNNING' and start is not None and end is None) or (status in ('COMPLETED','FAILED') and start is not None and end is not None and start<=end),'BR-02',f'{e}: invalid status/time combination')
    by_exec=defaultdict(list); producers=defaultdict(list); consumers=defaultdict(list); pairs={}
    for event,n in events.items():
        a,e,d=val(n,'ArtifactRef'),val(n,'ExecutionRef'),val(n,'Direction')
        an,en=artifacts[a],executions[e]
        require(val(an,'ContextRef')==val(en,'ContextRef'),'BR-04',f'{event}: cross-context event')
        require(val(en,'Status')!='PLANNED','BR-03',f'{event}: planned execution cannot have actual events')
        require((a,e) not in pairs or pairs[a,e]==d,'BR-03',f'{event}: same artifact is input and output of execution')
        pairs[a,e]=d
        t=instant(val(n,'EventTime')); start,end=times[e]; created=instant(val(an,'CreatedAt'))
        if t is not None:
            require(start is not None and t>=start and (end is None or t<=end),'BR-03',f'{event}: event time outside execution interval')
        if d=='INPUT':
            if t is not None: require(created<=t,'BR-03',f'{event}: input predates artifact creation')
            consumers[a].append((e,t))
        else:
            require(start is not None and created>=start and (end is None or created<=end),'BR-01',f'{a}: creation outside producer interval')
            if t is not None: require(created<=t,'BR-01',f'{event}: output event predates artifact creation')
            producers[a].append((e,t))
        require(val(n,'UsageCoverage') is None or (d=='INPUT' and val(an,'ArtifactKind')=='DATASET'),'BR-03',f'{event}: UsageCoverage only on dataset INPUT')
        by_exec[e].append((a,d))
    graph=defaultdict(set)
    for a,n in artifacts.items():
        ps=producers[a]
        require(len(ps)==(0 if val(n,'ArtifactOrigin')=='EXTERNAL' else 1),'BR-01',f'{a}: EXTERNAL requires no producer; LOCAL requires exactly one in this self-contained document')
        if ps:
            e,t=ps[0]
            if val(n,'ArtifactKind')=='TRAINED_MODEL':require(val(executions[e],'ExecutionType')=='MODEL_TRAINING','BR-01',f'{a}: trained model producer must be training')
            for consumer,u in consumers[a]:
                if t is not None and u is not None:require(t<=u,'BR-03',f'{a}: consumption predates production')
                graph[e].add(consumer)
    for e,n in executions.items():
        if val(n,'Status')=='COMPLETED' and val(n,'ExecutionType')=='MODEL_TRAINING':
            edges=by_exec[e]
            require(any(d=='INPUT' and val(artifacts[a],'ArtifactKind')=='DATASET' for a,d in edges) and any(d=='OUTPUT' and val(artifacts[a],'ArtifactKind')=='TRAINED_MODEL' for a,d in edges),'BR-02',f'{e}: completed training requires dataset INPUT and trained model OUTPUT')
    # Kahn topological check; unknown event times do not excuse a dependency cycle.
    indegree={e:0 for e in executions}
    for targets in graph.values():
        for t in targets:indegree[t]+=1
    queue=deque(e for e,d in indegree.items() if d==0); visited=0
    while queue:
        e=queue.popleft();visited+=1
        for t in graph[e]:
            indegree[t]-=1
            if indegree[t]==0:queue.append(t)
    require(visited==len(executions),'BR-03','Execution dependency cycle')


def core_snapshot_checks(node):
    """Scope-local adapter for original DMMM semantic checks; xs:token normalization."""
    def dval(n, k):
        v=n.findtext('d:'+k,namespaces=NS)
        return None if v is None else token(v)
    entities={dval(e,'EntityIdentifier'):{dval(a,'AttributeIdentifier') for a in e.findall('d:Attribute',NS)} for e in node.findall('d:Entity',NS)}
    for m in node.findall('d:DataModelAttribute',NS):
        ent,attr=dval(m,'EntityIdentifier'),dval(m,'AttributeIdentifier')
        require(attr in entities.get(ent,set()),'BR-05',f'DMMM model attribute missing: {ent}.{attr}')
    for d in node.findall('d:Domain',NS):
        ent,attr=dval(d,'ValueCheckingEntityIdentifier'),dval(d,'ValueCheckingAttributeIdentifier')
        require((ent is None)==(attr is None),'BR-05','DMMM value-check pair incomplete')
        require(ent is None or attr in entities.get(ent,set()),'BR-05','DMMM value-check attribute missing')
    for r in node.findall('d:Relationship',NS):
        lo,hi=dval(r,'DependentCardinalityMinimum'),dval(r,'DependentCardinalityMaximum')
        require(hi is None or int(lo)<=int(hi),'BR-05','DMMM dependent cardinality min exceeds max')
    models={dval(m,'DataModelIdentifier') for m in node.findall('d:DataModel',NS)}
    members={tuple(dval(m,k) for k in ('DataModelIdentifier','EntityIdentifier','AttributeIdentifier')) for m in node.findall('d:DataModelAttribute',NS)}
    return models,members


def snapshot_digest(node):
    return hashlib.sha256(etree.tostring(node,method='c14n',exclusive=True,with_comments=False)).hexdigest()


def dependency_checks(doc):
    root=doc.getroot()
    def index(t,k):return {val(n,k+'Identifier'):n for n in root.findall('ml:'+t,NS)}
    snapshots=index('DMMMSnapshot','Snapshot'); fields=index('DatasetField','Field'); mappings=index('DatasetMapping','Mapping'); usages=index('AttributeUsage','Usage')
    artifacts=index('MLArtifact','Artifact'); executions=index('MLExecution','Execution'); events=index('MLEvent','Event')
    ids=[i for ix in [index('MLContext','Context'),artifacts,executions,events,snapshots,fields,mappings,usages] for i in ix]
    require(len(ids)==len(set(ids)),'ID','Domain IDs must be unique across entity types')
    metadata={}
    for sid,s in snapshots.items():
        instant(val(s,'CreatedAt'))
        require(val(s,'SchemaVersion')=='0.4.1','BR-05',f'{sid}: unsupported DMMM schema version')
        node=s.find('d:DMMMMetadata',NS)
        require(snapshot_digest(node)==val(s,'SHA256'),'BR-05',f'{sid}: snapshot hash mismatch')
        metadata[sid]=core_snapshot_checks(node)
    fields_by_art=defaultdict(set); binding={}
    for fid,f in fields.items():
        a=val(f,'DatasetArtifactRef'); fields_by_art[a].add(fid)
        require(val(artifacts[a],'ArtifactKind')=='DATASET','BR-06',f'{fid}: field must belong to DATASET')
        dt=val(f,'DatatypeName'); p,s,l=(val(f,k) for k in ('Precision','Scale','Length'))
        require((dt=='DECIMAL' and p is not None and s is not None and int(p)>=int(s)) or (dt!='DECIMAL' and p is None and s is None),'BR-06',f'{fid}: invalid precision/scale')
        require(l is None or dt=='STRING','BR-06',f'{fid}: Length only for STRING')
    for aid,a in artifacts.items():
        b=a.find('ml:DatasetBinding',NS)
        if val(a,'ArtifactKind')=='DATASET':
            require(b is not None and fields_by_art[aid],'BR-01',f'{aid}: DATASET requires binding and at least one field')
            sid,mid=val(b,'SnapshotRef'),val(b,'DataModelRef'); binding[aid]=(sid,mid)
            require(mid in metadata[sid][0],'BR-01',f'{aid}: model not in selected snapshot')
        else:
            require(b is None and not fields_by_art[aid],'BR-01',f'{aid}: non-DATASET cannot have binding or fields')
    edges={(val(e,'ArtifactRef'),val(e,'ExecutionRef'),val(e,'Direction')) for e in events.values()}
    for eid,e in events.items():
        if val(e,'Direction')=='INPUT' and val(artifacts[val(e,'ArtifactRef')],'ArtifactKind')=='DATASET':
            require(val(e,'UsageCoverage') is not None,'BR-03',f'{eid}: dataset INPUT requires UsageCoverage')
    graph=defaultdict(set); seen=set()
    for mid,m in mappings.items():
        t=val(m,'TargetFieldRef'); ta=val(fields[t],'DatasetArtifactRef'); ex=val(m,'ExecutionRef')
        kind=val(m,'TransformationKind'); desc=val(m,'TransformationDescription')
        require((kind=='DIRECT' and (desc is None or bool(desc))) or (kind!='DIRECT' and bool(desc)),'BR-07',f'{mid}: transformation description required or blank')
        ds=m.find('ml:DMMMSource',NS)
        if ds is not None:
            sid,dm,ent,attr=(val(ds,k) for k in ('SnapshotRef','DataModelIdentifier','EntityIdentifier','AttributeIdentifier'))
            require(binding[ta]==(sid,dm),'BR-07',f'{mid}: DMMM source snapshot/model differs from target binding')
            require((dm,ent,attr) in metadata[sid][1],'BR-07',f'{mid}: source DataModelAttribute not in selected snapshot')
            source=('DMMM',sid,dm,ent,attr)
            if ex is not None:
                require((ta,ex,'OUTPUT') in edges,'BR-07',f'{mid}: referenced execution must produce target dataset')
        else:
            f=val(m,'SourceFieldRef'); sa=val(fields[f],'DatasetArtifactRef'); source=('FIELD',f)
            require(f!=t and sa!=ta,'BR-07',f'{mid}: source and target must be different dataset versions')
            require(val(artifacts[sa],'ContextRef')==val(artifacts[ta],'ContextRef'),'BR-07',f'{mid}: cross-context mapping')
            require(ex is not None and (sa,ex,'INPUT') in edges and (ta,ex,'OUTPUT') in edges,'BR-07',f'{mid}: dataset mapping requires matching input and output events')
            graph[f].add(t)
        key=(source,t,ex);require(key not in seen,'BR-07',f'{mid}: duplicate mapping');seen.add(key)
    indegree={f:0 for f in fields}
    for ts in graph.values():
        for t in ts:indegree[t]+=1
    queue=deque(f for f,d in indegree.items() if d==0);count=0
    while queue:
        f=queue.popleft();count+=1
        for t in graph[f]:
            indegree[t]-=1
            if indegree[t]==0:queue.append(t)
    require(count==len(fields),'BR-07','Field dependency cycle')
    for uid,u in usages.items():
        f=fields[val(u,'FieldRef')];e=events[val(u,'InputEventRef')];ex=val(u,'ExecutionRef')
        require(val(e,'Direction')=='INPUT' and val(e,'ExecutionRef')==ex and val(e,'ArtifactRef')==val(f,'DatasetArtifactRef'),'BR-08',f'{uid}: field/execution/input event mismatch')
        require((val(u,'ExpectedDatatypeScheme') is None)==(val(u,'ExpectedDatatypeName') is None),'BR-08',f'{uid}: expected type pair incomplete')


def lifecycle_checks(doc):
    """v0.3 local lifecycle/provenance rules; do not infer missing timestamps."""
    root = doc.getroot()
    def index(kind, key):
        return {val(n, key+'Identifier'): n for n in root.findall('ml:'+kind, NS)}
    artifacts = index('MLArtifact', 'Artifact')
    executions = index('MLExecution', 'Execution')
    events = index('MLEvent', 'Event')
    fields = index('DatasetField', 'Field')
    snapshots = index('DMMMSnapshot', 'Snapshot')
    usages = index('AttributeUsage', 'Usage')
    mappings = index('DatasetMapping', 'Mapping')

    def check_versions(records, family_key, rule):
        families = defaultdict(list)
        for ident, n in records.items():
            families[val(n, family_key)].append((int(val(n, 'Version')), instant(val(n, 'CreatedAt')), ident))
        for members in families.values():
            members.sort()
            for older, newer in zip(members, members[1:]):
                require(older[1] <= newer[1], rule, f'{newer[2]}: higher version predates {older[2]}')
    check_versions(artifacts, 'LogicalArtifactIdentifier', 'V03-LC-01')
    check_versions(snapshots, 'LogicalSnapshotSeriesIdentifier', 'V03-LC-02')

    inputs, outputs = defaultdict(list), defaultdict(list)
    producer, input_events = {}, {}
    usage_by_event = defaultdict(list)
    for u in usages.values():
        usage_by_event[val(u, 'InputEventRef')].append(u)
    for eid, ev in events.items():
        aid, ex = val(ev, 'ArtifactRef'), val(ev, 'ExecutionRef')
        if val(ev, 'Direction') == 'INPUT':
            inputs[ex].append(aid)
            input_events[aid, ex] = (eid, ev)
        else:
            outputs[ex].append(aid)
            producer[aid] = ev
    # An unknown instant is not a fabricated time. Reject only impossible intervals.
    for (aid, ex), (eid, ev) in input_events.items():
        end = instant(val(executions[ex], 'EndTime'))
        created = instant(val(artifacts[aid], 'CreatedAt'))
        produced = instant(val(producer[aid], 'EventTime')) if aid in producer else None
        earliest = max(created, produced) if produced is not None else created
        latest = instant(val(ev, 'EventTime'))
        if latest is None:
            latest = end
        require(latest is None or earliest <= latest, 'V03-LC-03', f'{eid}: input cannot occur within known execution interval')

    for aid, ev in producer.items():
        if val(artifacts[aid], 'ArtifactKind') == 'EVALUATION_RESULT':
            require(val(executions[val(ev,'ExecutionRef')], 'ExecutionType') == 'MODEL_EVALUATION', 'V03-LC-04', f'{aid}: evaluation result producer must be evaluation')
    for ex, n in executions.items():
        if val(n, 'Status') != 'COMPLETED':
            continue
        in_kinds = {val(artifacts[a], 'ArtifactKind') for a in inputs[ex]}
        out_kinds = {val(artifacts[a], 'ArtifactKind') for a in outputs[ex]}
        kind = val(n, 'ExecutionType')
        if kind == 'DATA_ACQUISITION':
            require('DATASET' in out_kinds, 'V03-LC-05', f'{ex}: completed acquisition requires dataset output')
        elif kind == 'DATA_PREPARATION':
            require('DATASET' in in_kinds and 'DATASET' in out_kinds, 'V03-LC-05', f'{ex}: completed preparation requires dataset input and output')
        elif kind == 'MODEL_EVALUATION':
            require({'DATASET','TRAINED_MODEL'} <= in_kinds and 'EVALUATION_RESULT' in out_kinds, 'V03-LC-05', f'{ex}: completed evaluation requires dataset and model inputs and result output')
        elif kind == 'MODEL_TRAINING':
            require(any(val(u,'ExecutionRef') == ex and val(u,'UsageRole') == 'FEATURE' for u in usages.values()), 'V03-LC-06', f'{ex}: completed training requires recorded FEATURE usage')

    def representation(f):
        def number(k):
            v = val(f,k)
            return int(v) if v is not None else None
        return (val(f,'DatatypeScheme'), val(f,'DatatypeName'), number('Precision'), number('Scale'), number('Length'))
    for mid, m in mappings.items():
        source = val(m, 'SourceFieldRef')
        if source is None:
            continue  # DMMM general type is not a concrete dataset representation.
        target, ex = val(m, 'TargetFieldRef'), val(m, 'ExecutionRef')
        sf, tf = fields[source], fields[target]
        sa, ta = artifacts[val(sf,'DatasetArtifactRef')], artifacts[val(tf,'DatasetArtifactRef')]
        if val(sa,'LogicalArtifactIdentifier') == val(ta,'LogicalArtifactIdentifier'):
            require(int(val(sa,'Version')) < int(val(ta,'Version')), 'V03-LC-07', f'{mid}: same-family derivation must advance version')
        if val(m,'TransformationKind') == 'DIRECT':
            su, tu = val(sf,'Unit'), val(tf,'Unit')
            require(representation(sf) == representation(tf) and (su is None or tu is None or su == tu), 'V03-LC-08', f'{mid}: DIRECT changes known technical representation; use CAST or DERIVED')
        eid, ev = input_events[val(sf,'DatasetArtifactRef'), ex]
        if val(ev,'UsageCoverage') == 'COMPLETE':
            require(any(val(u,'FieldRef') == source for u in usage_by_event[eid]), 'V03-LC-09', f'{mid}: mapped source absent from COMPLETE input usage declaration')



def quality_checks(doc):
    """Local ISO/IEC 5259-inspired ratio metadata profile; no source data read."""
    root = doc.getroot()
    def index(kind, key):
        return {val(n, key+'Identifier'): n for n in root.findall('ml:'+kind, NS)}
    metrics = index('QualityMetric', 'Metric')
    rules = index('QualityRule', 'Rule')
    assessments = index('QualityAssessment', 'Assessment')
    artifacts = index('MLArtifact', 'Artifact')
    executions = index('MLExecution', 'Execution')
    fields = index('DatasetField', 'Field')
    events = index('MLEvent', 'Event')
    ids = [i for ix in (metrics, rules, assessments, artifacts, executions, fields, events,
                        index('MLContext','Context'), index('DMMMSnapshot','Snapshot'),
                        index('DatasetMapping','Mapping'), index('AttributeUsage','Usage')) for i in ix]
    require(len(ids)==len(set(ids)), 'ID', 'Domain IDs must be unique across entity types')
    methods = {'COMPLETENESS':'NON_MISSING_RATIO_V1', 'DOMAIN_CONFORMANCE':'DOMAIN_MATCH_RATIO_V1'}
    for mid, metric in metrics.items():
        require(bool(val(metric,'Description')), 'BR-09', f'{mid}: blank metric description')
        require(methods[val(metric,'QualityCharacteristic')]==val(metric,'MeasurementMethod')
                and int(val(metric,'MethodVersion'))==1, 'BR-09', f'{mid}: unsupported characteristic/method/version combination')
    for rid, rule in rules.items():
        dataset, field = val(rule,'DatasetRef'), val(rule,'FieldRef')
        require(bool(val(rule,'Description')), 'BR-10', f'{rid}: blank rule description')
        require(val(artifacts[dataset],'ArtifactKind')=='DATASET', 'BR-10', f'{rid}: target must be a dataset')
        require(field is not None and val(fields[field],'DatasetArtifactRef')==dataset,
                'BR-10', f'{rid}: field-level metric requires a field belonging to target dataset version')
    inputs = {(val(e,'ArtifactRef'),val(e,'ExecutionRef')): e for e in events.values() if val(e,'Direction')=='INPUT'}
    producers = {val(e,'ArtifactRef'):e for e in events.values() if val(e,'Direction')=='OUTPUT'}
    seen = set()
    for aid, assessment in assessments.items():
        rid, ex = val(assessment,'RuleRef'), val(assessment,'ExecutionRef')
        rule, execution = rules[rid], executions[ex]
        dataset = val(rule,'DatasetRef')
        require(val(execution,'ExecutionType')=='DATA_VALIDATION' and val(execution,'Status')=='COMPLETED',
                'BR-11', f'{aid}: assessment requires completed DATA_VALIDATION execution')
        require((dataset,ex) in inputs, 'BR-11', f'{aid}: target dataset must be an INPUT of validation execution')
        t = instant(val(assessment,'AssessedAt'))
        require(instant(val(execution,'StartTime'))<=t<=instant(val(execution,'EndTime')), 'BR-11', f'{aid}: assessed time outside execution interval')
        # Known lower bounds: an assessment cannot precede the dataset or its declared use.
        input_time = instant(val(inputs[dataset,ex],'EventTime'))
        output_time = instant(val(producers[dataset],'EventTime')) if dataset in producers else None
        require(all(x is None or x<=t for x in (input_time,output_time,instant(val(artifacts[dataset],'CreatedAt')))),
                'BR-11', f'{aid}: assessment precedes known dataset availability/use')
        require((rid,t) not in seen, 'BR-11', f'{aid}: duplicate rule/UTC assessment instant')
        seen.add((rid,t))
        require(val(assessment,'EvidenceRef') is None or bool(val(assessment,'EvidenceRef')), 'BR-11', f'{aid}: blank evidence URI')
        n,d = int(val(assessment,'Numerator')),int(val(assessment,'Denominator'))
        measured, result = val(assessment,'MeasuredValue'), val(assessment,'Result')
        require(0<=n<=d,'BR-11',f'{aid}: numerator must not exceed denominator')
        if d==0:
            require(measured is None and result=='NOT_EVALUABLE','BR-11',f'{aid}: zero denominator requires NOT_EVALUABLE and no MeasuredValue')
            continue
        exact = Fraction(n,d)
        # Exact integer ROUND_HALF_UP to six fractional digits (nonnegative ratio).
        rounded = Fraction((2*n*1_000_000+d)//(2*d),1_000_000)
        require(measured is not None and Fraction(measured)==rounded,'BR-11',f'{aid}: MeasuredValue must equal ratio rounded HALF_UP to 6 places')
        threshold = Fraction(val(rule,'Threshold'))
        passed = {'GE':exact>=threshold,'LE':exact<=threshold,'EQ':exact==threshold}[val(rule,'Operator')]
        require(result==('PASS' if passed else 'FAIL'),'BR-11',f'{aid}: Result does not match exact ratio and operator/threshold')

def governance_checks(doc):
    """Local governance profile: recorded responsibilities and pre-training decisions."""
    root = doc.getroot()
    def index(kind, key):
        return {val(n,key+'Identifier'):n for n in root.findall('ml:'+kind,NS)}
    parties = index('ResponsibleParty','Party')
    assignments = index('ResponsibilityAssignment','Assignment')
    policies = index('GovernancePolicy','Policy')
    decisions = index('PolicyDecision','Decision')
    artifacts = index('MLArtifact','Artifact')
    executions = index('MLExecution','Execution')
    rules = index('QualityRule','Rule')
    assessments = index('QualityAssessment','Assessment')
    events = index('MLEvent','Event')
    ids = [i for ix in (parties, assignments, policies, decisions, artifacts, executions, rules,
                       assessments, events, index('MLContext','Context'), index('DMMMSnapshot','Snapshot'),
                       index('DatasetField','Field'), index('DatasetMapping','Mapping'),
                       index('AttributeUsage','Usage'), index('QualityMetric','Metric')) for i in ix]
    require(len(ids)==len(set(ids)), 'ID', 'Domain IDs must be unique across entity types')
    def refs(n, name):
        return [token(x.text or '') for x in n.findall('ml:'+name,NS)]
    def interval(n, start, end, code, ident):
        a,b=instant(val(n,start)),instant(val(n,end))
        require(b is None or a<b,code,f'{ident}: invalid half-open interval')
        return a,b
    def active(ab,t):
        a,b=ab
        return a<=t and (b is None or t<b)
    def overlaps(ab,cd):
        a,b=ab; c,d=cd
        return (b is None or c<b) and (d is None or a<d)
    for pid,p in parties.items():
        require(val(p,'Description') is None or bool(val(p,'Description')), 'BR-12', f'{pid}: blank party description')
    # Each record has exactly one target by XSD choice. Validate local role matrix.
    allowed={'OWNER':{'SnapshotRef','ArtifactRef'},'STEWARD':{'SnapshotRef','ArtifactRef'},
             'OPERATOR':{'ExecutionRef'},'APPROVER':{'PolicyRef'}}
    roles=defaultdict(list)
    for aid,a in assignments.items():
        party,role=val(a,'PartyRef'),val(a,'Role')
        kind=next(k for k in ('SnapshotRef','ArtifactRef','ExecutionRef','PolicyRef') if val(a,k) is not None)
        target=val(a,kind)
        require(kind in allowed[role],'BR-13',f'{aid}: role {role} incompatible with {kind}')
        ab=interval(a,'ValidFrom','ValidTo','BR-13',aid)
        bucket=roles[kind,target,role]
        require(not any(p==party and overlaps(ab,other) for p,other in bucket),'BR-13',f'{aid}: overlapping assignment for same party/target/role')
        bucket.append((party,ab))
    def has_role(kind,target,role,t,party=None):
        return any((party is None or p==party) and active(ab,t) for p,ab in roles[kind,target,role])
    for aid,a in artifacts.items():
        if val(a,'ArtifactKind')=='DATASET':
            t=instant(val(a,'CreatedAt'))
            require(any(has_role('ArtifactRef',aid,role,t) for role in ('OWNER','STEWARD')),
                    'BR-13',f'{aid}: no effective dataset OWNER or STEWARD at creation')
    for eid,e in executions.items():
        if val(e,'ExecutionType')=='MODEL_TRAINING' and val(e,'Status')!='PLANNED':
            t=instant(val(e,'StartTime'))
            require(has_role('ExecutionRef',eid,'OPERATOR',t),'BR-13',f'{eid}: no effective OPERATOR at training start')
    policy_intervals={}; policy_rules={}; policy_by_target=defaultdict(list)
    for pid,p in policies.items():
        ds,etype=val(p,'DatasetRef'),val(p,'ApplicableExecutionType')
        require(val(artifacts[ds],'ArtifactKind')=='DATASET','BR-14',f'{pid}: policy target must be dataset')
        require(bool(val(p,'Description')),'BR-14',f'{pid}: blank policy description')
        rr=refs(p,'RuleRef');require(len(rr)==len(set(rr)),'BR-14',f'{pid}: duplicate RuleRef')
        require(all(val(rules[r],'DatasetRef')==ds for r in rr),'BR-14',f'{pid}: quality rule targets a different dataset')
        ab=interval(p,'EffectiveFrom','EffectiveTo','BR-14',pid)
        bucket=policy_by_target[ds,etype]
        require(not any(overlaps(ab,other) for _,other in bucket),'BR-14',f'{pid}: overlapping policies for same dataset/execution type')
        bucket.append((pid,ab));policy_intervals[pid]=ab;policy_rules[pid]=set(rr)
    by_rule=defaultdict(list)
    for aid,a in assessments.items():
        ex=executions[val(a,'ExecutionRef')]
        by_rule[val(a,'RuleRef')].append((instant(val(a,'AssessedAt')),instant(val(ex,'EndTime')),aid))
    def latest(pid,t):
        result={}
        for rid in policy_rules[pid]:
            candidates=[(at,aid) for at,end,aid in by_rule[rid] if at<=t and end<=t]
            if candidates:result[rid]=max(candidates)[1]
        return result
    inputs=defaultdict(set)
    for e in events.values():
        if val(e,'Direction')=='INPUT' and val(artifacts[val(e,'ArtifactRef')],'ArtifactKind')=='DATASET':
            inputs[val(e,'ExecutionRef')].add(val(e,'ArtifactRef'))
    by_target=defaultdict(list);seen=set()
    for did,d in decisions.items():
        pid,eid,ds,party=(val(d,k) for k in ('PolicyRef','ExecutionRef','DatasetRef','DecidedByRef'))
        p,e=policies[pid],executions[eid];t=instant(val(d,'DecidedAt'))
        require(bool(val(d,'Reason')),'BR-15',f'{did}: blank decision reason')
        require(ds==val(p,'DatasetRef') and val(e,'ExecutionType')==val(p,'ApplicableExecutionType'),
                'BR-15',f'{did}: policy/dataset/execution type mismatch')
        require(val(artifacts[ds],'ContextRef')==val(e,'ContextRef'),'BR-15',f'{did}: cross-context decision')
        require(instant(val(artifacts[ds],'CreatedAt'))<=t,'BR-15',f'{did}: decision predates dataset creation')
        require(active(policy_intervals[pid],t),'BR-15',f'{did}: policy not effective at decision time')
        require(has_role('PolicyRef',pid,'APPROVER',t,party),'BR-15',f'{did}: no effective APPROVER at decision time')
        start=instant(val(e,'StartTime'))
        if start is not None:
            require(t<start,'BR-15',f'{did}: decision must precede training start')
            require(ds in inputs[eid],'BR-15',f'{did}: decision dataset not an actual training input')
        key=(pid,eid,ds)
        require((*key,t) not in seen,'BR-15',f'{did}: duplicate decision UTC instant');seen.add((*key,t))
        evidence=refs(d,'AssessmentRef'); current=latest(pid,t)
        require(len(evidence)==len(set(evidence)),'BR-15',f'{did}: duplicate AssessmentRef')
        require(set(evidence)<=set(current.values()),'BR-15',f'{did}: evidence not latest eligible assessment for policy rule')
        if val(d,'Decision')=='APPROVED':
            require(set(current)==policy_rules[pid] and set(evidence)==set(current.values()) and
                    all(val(assessments[x],'Result')=='PASS' for x in evidence),
                    'BR-15',f'{did}: approval requires latest PASS evidence for every rule')
        by_target[key].append((t,did,set(evidence)))
    for eid,e in executions.items():
        if val(e,'ExecutionType')!='MODEL_TRAINING' or val(e,'Status')=='PLANNED':continue
        start=instant(val(e,'StartTime'))
        for ds in inputs[eid]:
            for pid,ab in policy_by_target[ds,'MODEL_TRAINING']:
                if not active(ab,start):continue
                eligible=[(t,did,ev) for t,did,ev in by_target[pid,eid,ds] if t<start]
                require(bool(eligible),'BR-15',f'{eid}: missing pre-start decision for active policy {pid}')
                _,did,evidence=max(eligible,key=lambda x:x[0]); current=latest(pid,start)
                require(val(decisions[did],'Decision')=='APPROVED','BR-15',f'{eid}: latest decision is not APPROVED')
                require(set(current)==policy_rules[pid] and evidence==set(current.values()) and
                        all(val(assessments[x],'Result')=='PASS' for x in evidence),
                        'BR-15',f'{eid}: approval evidence is stale at training start; re-approval required')


def validate_file(path, schema=None):
    if schema is None:
        schema=etree.XMLSchema(etree.parse(str(ROOT/'MLDG_MM.xsd'),parser()))
    try:
        doc=etree.parse(str(path),parser())
        if doc.docinfo.doctype:return False,'XML','DOCTYPE not allowed'
    except (etree.XMLSyntaxError,OSError) as exc:
        return False,'XML',str(exc)
    if not schema.validate(doc):return False,'XSD',str(schema.error_log.last_error)
    try:
        semantic_checks(doc)
        dependency_checks(doc)
        lifecycle_checks(doc)
        quality_checks(doc)
        governance_checks(doc)
    except (ValueError, etree.C14NError) as exc:return False,'SEMANTIC',str(exc)
    return True,'OK','XSD and v0.5 semantic checks passed'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('xml',nargs='?',type=Path,default=ROOT/'MLDG_MM_Example.xml');args=p.parse_args()
    ok,layer,msg=validate_file(args.xml);print(f'{layer}: {msg}');return 0 if ok else 1

if __name__=='__main__':raise SystemExit(main())

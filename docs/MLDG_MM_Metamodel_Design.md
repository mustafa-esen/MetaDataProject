# MLDG-MM — Aşama 4: Metamodel Design

**Sürüm:** 1.0 — 14.12.2026  
**Durum:** Teknik tasarım sözleşmesi; nihai domain XSD/XML ve validator henüz geliştirilmedi.  
**Girdiler:** `Standards_Analysis.md`, `DMMM_Standards_Alignment.md`, `MLDG_MM_Entity_Selection.md`, `DMMM_Core.xsd` v0.4.1, `DMMM_Valid.xml`, `DMMM_Valid_With_ValueCheck.xml`, `validate.py`.

## 1. Amaç ve teslim mimarisi

Hocanın belirttiği `DMMM.xsd`, `MyMetamodel.xsd`, `MyData.xml` yapısı projede sırasıyla `DMMM_Core.xsd`, `MLDG_MM.xsd`, `MLDG_MM_Example.xml` olarak karşılanır. İlk dosya genel Tozer alt modelini, ikinci dosya kendi domain metamodelini, üçüncü dosya iki modelin örnek metadata kayıtlarını içerir. `MyData.xml` XSD'ye uygun instance belgesidir; gerçek müşteri satırları ve model ağırlıkları değildir. M0/M1 adlandırması dersin soyutlama hiyerarşisine göre ayrıca yorumlanır. Hocanın kısa yanıtı teslim biçimini teyit eder, bütün tasarımın onayı olarak yorumlanmaz.

DMMM'nin 8 entity'si ve MLDG-MM'nin E01–E15 entity'leri korunur (23 kavramsal entity). XML root, simpleType, referans tipi, enum ve ilişki yardımcı öğeleri entity sayısına dahil değildir. Impact Analysis hesaplanan çıktı; tam registry, pipeline çalıştırma, gerçek erişim kontrolü kapsam dışı. Standartların normatif metinlerine eksiksiz erişim ve bazı TSE baskı teyitleri açık olduğundan ISO uyumu/sertifikasyonu iddia edilmez. Bu sözleşmede nitelikler, cardinality, enum ve yerel iş kuralları proje kararlarıdır.

## 2. Mimari kararlar ve önceki aşamaya göre netleştirmeler

| Karar | Seçim ve gerekçe |
|---|---|
| ADR-07 — Inline snapshot | Aşama 3'teki dış dosya manifesti adayını ilk teslim için değiştir: her DMMMSnapshot tam bir `dmmm:DMMMMetadata` öğesini içerir. Üç ana teslim dosyası yeterli olur, harici XML çözümleme zorunlu değildir. DocumentLocation kaldırılır; SHA256, içerikteki canonical DMMM subtree üzerinden hesaplanır. Dış manifest sonraki genişletme. |
| ADR-08 — Anahtar kapsamı | Domain kimlikleri paket genelinde benzersiz (XSD entity başına key, türler arası tekrar PY). DMMM kimlikleri yalnız kendi snapshot'ında benzersiz. Aynı CUSTOMER farklı snapshot'larda geçerli. |
| ADR-09 — Tarihsel kayıt | Artifact sürümü ve DMMM snapshot kimliği immutable kayıt olarak ele alınır. Execution durum güncellemesi ve tamamlanması mümkündür; tamamlanmış geçmiş gözlemler değiştirilmez. Tek XML doğrulaması önceki dosyaların değiştirilmediğini ispatlayamaz; Git/önceki güvenilir hash karşılaştırması gerekir. |
| ADR-10 — Tip sistemi | İlk alan temsilleri için kontrollü yerel tip sistemi `MLDG_BASIC_V1`: STRING, INTEGER, DECIMAL, FLOAT, BOOLEAN, DATE, DATETIME. DMMM NUMBER/TEXT genel kategori olarak kalır. Tiplerin karşılaştırılması (scheme,name,precision,scale,length,nullable,unit) ile yapılır. Bu enum ISO datatype registry değildir. |
| ADR-11 — Kalite hesap sözleşmesi | RATIO [0,1]; ölçüm altı ondalık basamak ROUND_HALF_UP; PASS/FAIL karşılaştırması yuvarlanmamış pay/payda ile yapılır. Yüzde gösterimi yalnız sunum için. |
| ADR-12 — Politika karar sırası | Etkinlik aralıkları [başlangıç,bitiş), UTC'ye dönüştürülmüş zaman. Aynı policy/execution/dataset için aynı karar zamanı yasak; başlangıç öncesindeki son yetkili karar esas alınır. Kanıt değerlendirmesinin güncelliği ve yetki tekrar kontrol edilir. |
| ADR-13 — Köken kapsamı | Bir input/output bağlantısından kesin nedensellik çıkarılmaz; explicit DatasetMapping ve AttributeUsage üzerinden potansiyel etkiler. Tam olmayan kullanım kaydı bilinmiyor olarak işaretlenir. |

## 3. Veri tipi sözlüğü ve gösterim

Aşağıdaki tablolarda `1` zorunlu tek, `?` 0..1, `*` 0..*, `+` 1..* anlamındadır. `ID` = import edilen `dmmm:IdentifierType` (xs:token, minLength 1); `REF` aynı tip + hedef keyref; `Text` = xs:token minLength 1 (satır içi normalleştirilmiş, boş olamaz); `Description` = boş olmayan xs:string, whitespace-only kontrolü PY (satır/paragraf korunur); `Time` = xs:dateTime + PY timezone zorunluluğu; `Version` = xs:positiveInteger (yerel artan tamsayı sürüm); `URI` = xs:anyURI + PY boş olmama, URI'nin kendisi içeriği garanti etmez; `Ratio` = xs:decimal [0,1]; `MeasuredRatio` = Ratio + fractionDigits 6; `Count` = xs:nonNegativeInteger; `Positive` = xs:positiveInteger; `Bool` = xs:boolean; `Hash` = xs:token length 64 ve `[0-9a-f]{64}`; `Enum(...)` = xs:token restriction/enumeration. Kimlik karşılaştırması XML whitespace karakterleri TAB, LF, CR ve space ile xs:token normalizasyonu; Python `re.sub(r'[\x20\t\r\n]+', ' ', value).strip(' ')`. Unicode farklılıkları/case otomatik birleştirilmez. DMMM'deki eski validator bu normalizasyon için bakım gerektirir. Tüm aşağıdaki anahtarlar normalize edilmiş kimliklerle değerlendirilir.

| Enum adı | İzin verilen değerler |
|---|---|
| ArtifactKind | DATASET, TRAINED_MODEL, EVALUATION_RESULT |
| ArtifactOrigin | EXTERNAL, LOCAL (yerel üretim kuralını açık kılmak için ek nitelik) |
| LifecycleStatus | ACTIVE, RETIRED |
| ExecutionType | DATA_ACQUISITION, DATA_PREPARATION, DATA_VALIDATION, MODEL_TRAINING, MODEL_EVALUATION, MONITORING |
| ExecutionStatus | PLANNED, RUNNING, COMPLETED, FAILED |
| ContextKind | PROJECT, EXPERIMENT |
| Direction | INPUT, OUTPUT |
| RegistrationStatus | REGISTERED, RETIRED (yerel, ISO resmî kayıt statüsü değil) |
| DatatypeScheme | MLDG_BASIC_V1 |
| DatatypeName | STRING, INTEGER, DECIMAL, FLOAT, BOOLEAN, DATE, DATETIME |
| TransformationKind | DIRECT, CAST, DERIVED |
| UsageRole | FEATURE, LABEL, FILTER, OTHER |
| UsageCoverage | COMPLETE, PARTIAL, UNKNOWN (dataset INPUT event için, yerel kayıt kapsamı) |
| QualityCharacteristic | COMPLETENESS, DOMAIN_CONFORMANCE (ikincisi yerel kontrol) |
| MeasurementMethod | NON_MISSING_RATIO_V1, DOMAIN_MATCH_RATIO_V1 |
| MeasurementUnit | RATIO |
| Operator | GE, LE, EQ |
| AssessmentResult | PASS, FAIL, NOT_EVALUABLE |
| PartyKind | PERSON, TEAM, ORGANIZATION |
| Role | OWNER, STEWARD, OPERATOR, APPROVER |
| DecisionMode | ALL_RULES_PASS |
| Decision | APPROVED, REJECTED |

Yapısal `xs:choice` kaynak/hedef türü ayrımı için kullanılır. `SourceKind` ve `TargetKind` ayrıca saklanmaz: seçilen XML element adı ayrımı belirler; çelişen discriminator riskini kaldırır. UML'de bu alanlar türetilmiş nitelik olabilir. ArtifactOrigin ve UsageCoverage, Aşama 3'te açık olan yerel üretim ve kayıt tamlığı koşullarını ifade eden iki yeni niteliktir, yeni entity değildir.

## 4. Kesin entity veri sözlüğü

Her tablonun sırası XML `xs:sequence` için esas alınır. Koşullu zorunluluklar PY ile uygulanır; choice gibi yapısal kısıtlar XSD'de. `REF*` tekrar eden öğedir. Her entity bir üst düzey global complexType ve root altında tekrar edilebilir kayıt olarak serileştirilir. Aşağıdaki kurallar Aşama 5 implementasyon sözleşmesidir.

### E01 — MLArtifact

**Tanım:** Bir veri kümesinin, modelin veya değerlendirme çıktısının belirli sürümü. MLMD Artifact, PROV Entity, 11179-33 dayanakları. DATA MODEL'den farklıdır.

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| ArtifactIdentifier | ID | 1 | PK |
| LogicalArtifactIdentifier | ID | 1 | Mantıksal aile |
| Version | Version | 1 | Aile sürümü |
| ArtifactKind | Enum | 1 | Varlık türü |
| ArtifactOrigin | Enum | 1 | Dış kaynak / yerel üretim |
| Name | Text | 1 | Ad |
| URI | URI | ? | Kaynak konumu |
| CreatedAt | Time | 1 | Oluşturma zamanı |
| LifecycleStatus | Enum | 1 | Aktif / kullanım dışı |
| ContextRef | REF | 1 | MLContext |
| DatasetBinding | DatasetBindingType | ? | SnapshotRef + DataModelRef, ikisi de zorunlu alt alan |

**İlişkiler:** Artifact başına 1 context, 0..* event; DATASET ise v0.2 sonrası tam 1 DatasetBinding ve 1..* DatasetField; diğer türlerde ikisi de yok. DatasetBinding içindeki DataModelRef snapshot kapsamındadır. **Kurallar BR-01:** (LogicalArtifactIdentifier, Version) unique; aile türü ve context sabit; EXTERNAL üretici olay taşımaz, LOCAL her artifact en çok bir üretici OUTPUT olayı, tamamlanmış paket için tam bir üretici (başarısız çalışan işlem kısmi gerçek output oluşturabilir, başarı anlamı çıkarılmaz). TRAINED_MODEL LOCAL ise üretici MODEL_TRAINING. Artifact üretim zamanı ile event/execution zamanları tutarlı. Emekli artifact geçmişte kullanılmış olabilir; yeni kullanım yasağı için retirement zamanı ayrıca gerekirdi, ilk sürümde durum etiketi geçmiş kullanımı yasaklamaz. XSD: key/unique/enum; PY: tür, family, zaman ve origin koşulları.

### E02 — MLExecution

**Tanım:** ML yaşam döngüsü faaliyetinin tek çalıştırması; MLMD Execution, PROV Activity, ISO/IEC 8183 yaklaşımı.

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| ExecutionIdentifier | ID | 1 | PK |
| ContextRef | REF | 1 | MLContext |
| ExecutionType | Enum | 1 | İşlem türü |
| Status | ExecutionStatus | 1 | Çalıştırma durumu |
| StartTime | Time | ? | Gerçek başlangıç |
| EndTime | Time | ? | Gerçek bitiş |
| Description | Description | 1 | Amaç |

**İlişkiler:** 1 context; 0..* event, usage, assessment, assignment, decision. **BR-02:** PLANNED: Start/End yok, gerçek event/usage/assessment yok; RUNNING: start var end yok; COMPLETED/FAILED: iki zaman var, start<=end. Tamamlanmış eğitimde en az bir dataset INPUT, bir trained model OUTPUT ve v0.2 sonrası bir FEATURE usage. Başarısız eğitimde kısmi olay kaydı olabilir; yeni çalıştırma yeni ID. XSD tip/refs; PY koşullar.

### E03 — MLEvent

**Tanım:** Gerçekleşmiş artifact kullanım/üretim ilişkisi; MLMD Event ve PROV Usage/Generation.

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| EventIdentifier | ID | 1 | PK |
| ArtifactRef | REF | 1 | MLArtifact |
| ExecutionRef | REF | 1 | MLExecution |
| Direction | Enum | 1 | INPUT/OUTPUT |
| EventTime | Time | ? | Gerçekleşme zamanı, biliniyorsa |
| Port | Text | ? | İşlem bağlantı adı |
| UsageCoverage | Enum | ? | DATASET INPUT için v0.2 sonrası zorunlu |

**İlişkiler:** Her event tam 1 artifact ve 1 execution; 0..* usage. **BR-03:** (ArtifactRef,ExecutionRef,Direction) unique (ilk kapsamda aynı bağlantı tek event, çoklu port daha sonra); aynı artifact aynı execution'da hem input hem output olamaz; context'ler aynı; PLANNED ile event yasak; bilinen EventTime execution aralığında; artifact CreatedAt <= bilinen INPUT zamanı; bilinen üretim OUTPUT zamanı <= bilinen sonraki INPUT zamanı. Yerel üretici execution'dan tüketici execution'a potansiyel bağımlılık grafiği döngüsüz; zaman belirsizse kesin sıra uydurulmaz. UsageCoverage yalnız DATASET INPUT'ta bulunur. XSD: key/unique/refs; PY: yön, zaman, üretici, coverage.

### E04 — MLContext

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| ContextIdentifier | ID | 1 | PK |
| Name | Text | 1 | Proje/deney adı |
| ContextKind | Enum | 1 | PROJECT/EXPERIMENT |
| Description | Description | 1 | Bağlam açıklaması |
| CreatedAt | Time | ? | Oluşturma |

**Tanım ve ilişkiler:** MLMD Context'e dayalı deney/proje grubu; 0..* artifact ve execution, her biri tam 1 context'e ait. **BR-04:** İlk sürümde context'ler arası event ve mapping yasak, context hiyerarşisi ve çoklu üyelik yok. DATA MODEL iş görünümü ile karıştırılmaz. XSD keyref; PY eşit context.

### E05 — DMMMSnapshot

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| SnapshotIdentifier | ID | 1 | PK |
| LogicalSnapshotSeriesIdentifier | ID | 1 | Metadata ailesi |
| Version | Version | 1 | Metadata sürümü |
| CreatedAt | Time | 1 | Snapshot zamanı |
| SchemaVersion | Text | 1 | Core XSD sürümü, başlangıç 0.4.1 |
| SHA256 | Hash | 1 | DMMM subtree digest |
| RegistrationStatus | Enum | 1 | Yerel durum |
| dmmm:DMMMMetadata | imported global element | 1 | Sekiz DMMM entity'sinin kayıtları |

**Tanım/ilişkiler:** ISO/IEC 11179 yönetim yaklaşımı ve yerel ADR-07. Tam 1 DMMMMetadata; 0..* DatasetBinding ve DMMMSource, 0..* sorumluluk ataması. **BR-05:** (seri, Version) unique; snapshot'ın gerçek XSD sürümü desteklenen core sürümü ile eşleşmeli; iç root bağımsız DMMM key/keyref kapsamı; mevcut DMMM semantik kuralları yalnız o subtree üzerinde uygulanır. C14N ve hash algoritması §7. Aynı ID ile farklı tarihsel içerik değişikliği eski güvenilir kayıtla karşılaştırılır; tek belge bunu kanıtlayamaz. XSD imported root/unique; PY hash, version, DMMM semantics.

### E06 — DatasetField

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| FieldIdentifier | ID | 1 | PK, sürüme özgü |
| DatasetArtifactRef | REF | 1 | DATASET artifact |
| FieldName | Text | 1 | Fiziksel alan adı |
| LogicalFieldIdentifier | ID | 1 | Aile içi sürümler arası eşleşme |
| DatatypeScheme | Enum | 1 | MLDG_BASIC_V1 |
| DatatypeName | Enum | 1 | Somut tip |
| Precision | Positive | ? | DECIMAL için zorunlu |
| Scale | Count | ? | DECIMAL için zorunlu |
| Length | Positive | ? | STRING için maksimum uzunluk |
| Unit | Text | ? | Ölçü birimi, örn. TRY |
| Nullable | Bool | 1 | Null izni |

**Tanım/ilişkiler:** 11179-31 anlam/temsil ayrımı ve OpenLineage dayanağı. Tam 1 DATASET, 0..* kaynak/hedef mapping, usage, quality rule. **BR-06:** (DatasetArtifactRef, FieldName) ve (DatasetArtifactRef, LogicalFieldIdentifier) unique; DECIMAL precision>=scale, diğer tiplerde precision/scale yok; length yalnız STRING; dataset type ve context uyumu. Farklı fiziksel sürüm yeni FieldIdentifier. Nullable bir kural tanımıdır; verinin gerçekten null içermediğini ispatlamaz. XSD unique/enum; PY tip koşulları.

### E07 — DatasetMapping

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| MappingIdentifier | ID | 1 | PK |
| TargetFieldRef | REF | 1 | Hedef DatasetField |
| DMMMSource veya SourceFieldRef | choice | 1 | Tam bir kaynak türü |
| TransformationKind | Enum | 1 | DIRECT/CAST/DERIVED |
| TransformationDescription | Description | ? | CAST/DERIVED için zorunlu |
| ExecutionRef | REF | ? | Dataset kaynaklı dönüşümde zorunlu |

DMMMSourceType: sırasıyla SnapshotRef (REF), DataModelIdentifier (ID), EntityIdentifier (ID), AttributeIdentifier (ID), her biri 1. SourceFieldRef doğrudan DatasetField REF. SourceKind seçimin adından türetilir. **Tanım/ilişkiler:** Bir hedef ve tam bir kaynak; bir hedefin 0..* mapping kaydı olabilir. Çok kaynaklı türetme ayrı mapping kayıtları ile ifade edilir. **BR-07:** DMMMSource hedef dataset'in SnapshotRef ve DataModelRef'iyle aynı olmalı; snapshot içinde `(DataModelIdentifier,EntityIdentifier,AttributeIdentifier)` DataModelAttribute üyeliği, gerçek global `(EntityIdentifier,AttributeIdentifier)` ve domain bağlantısı var olmalı. Dataset kaynaklı mapping'de kaynak ve hedef farklı alan/immutable dataset sürümleri, aynı context, execution kaynak dataset INPUT ve hedef dataset OUTPUT içerir; DIRECT olsa da dataset→dataset kopyasında execution zorunlu. Self-loop ve alan grafiğinde döngü yasak. Aynı kaynak-hedef-execution mapping tekrarı PY reddeder. Bilinmeyen mapping kaynağı eksik metadata demektir; kesin lineage iddiası yok. XSD choice ve yerel refs; PY snapshot lookup, olay/graph.

### E08 — AttributeUsage

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| UsageIdentifier | ID | 1 | PK |
| FieldRef | REF | 1 | DatasetField |
| ExecutionRef | REF | 1 | MLExecution |
| InputEventRef | REF | 1 | MLEvent |
| UsageRole | Enum | 1 | Kullanım amacı |
| ExpectedDatatypeScheme | Enum | ? | Beklenen tip sistemi |
| ExpectedDatatypeName | Enum | ? | Beklenen tip |

**Tanım/ilişkiler:** Gerçek alan kullanımı, MLMD Event/PROV ve yerel MLDG uzantısı. Tam 1 field, execution ve input event. **BR-08:** Event INPUT, aynı execution ve field'ın dataset artifact'ına ait; PLANNED değil; (InputEventRef,FieldRef,UsageRole) unique; expected scheme/name birlikte veya ikisi yok; TYPE farklılığı hata olarak otomatik reddedilmez (dönüşüm mümkün, analiz uyarısı). COMPLETE event'te kayıtsız alan o event kapsamında doğrudan kullanılmadı kabul edilir; PARTIAL/UNKNOWN ise bilinmez. COMPLETE doğruluğu pipeline kanıtıyla teyit edilmelidir. XSD unique/refs; PY uyum.

### E09 — QualityMetric

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| MetricIdentifier | ID | 1 | PK |
| Name | Text | 1 | Ölçüt adı |
| QualityCharacteristic | Enum | 1 | Kalite özelliği |
| MeasurementMethod | Enum | 1 | Kontrollü hesap yöntemi |
| Unit | Enum | 1 | RATIO |
| MethodVersion | Version | 1 | Başlangıç 1 |
| Description | Description | 1 | Eksik/değer uygunluğu sayım politikası |

**Tanım/ilişkiler:** ISO/IEC 5259-2'den yararlanılan yeniden kullanılabilir metot, 0..* rule. **BR-09:** COMPLETENESS ↔ NON_MISSING_RATIO_V1, DOMAIN_CONFORMANCE ↔ DOMAIN_MATCH_RATIO_V1; ilk sürümde MethodVersion=1. Ölçüm formülü §8. Domain uygunluğu yerel ölçüttür. XSD enum; PY kombinasyon.

### E10 — QualityRule

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| RuleIdentifier | ID | 1 | PK |
| MetricRef | REF | 1 | QualityMetric |
| DatasetRef | REF | 1 | Hedef DATASET |
| FieldRef | REF | ? | Alan hedefi |
| Operator | Enum | 1 | GE, LE, EQ |
| Threshold | Ratio | 1 | Yerel kabul eşiği |
| Description | Description | 1 | Kural kapsamı |

**Tanım/ilişkiler:** ISO/IEC 5259-2/-3/-4 dayanaklı ölçüt + koşul. 1 metric, 1 dataset, 0..1 field; 0..* assessment ve policy. **BR-10:** İlk iki metot alan bazlı olduğundan FieldRef gerekli; aynı dataset'e ait olmalı. Dataset düzeyi kural genişletme için alan opsiyonel kaldı. Hedef dataset sürümü değişirse yeni rule kaydı; eşik değişirse yeni kimlik. XSD ratio/keyref; PY hedef uyumu.

### E11 — QualityAssessment

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| AssessmentIdentifier | ID | 1 | PK |
| RuleRef | REF | 1 | QualityRule |
| ExecutionRef | REF | 1 | DATA_VALIDATION işlemi |
| AssessedAt | Time | 1 | Ölçüm zamanı |
| Numerator | Count | 1 | Uygun/dolu kayıt sayısı |
| Denominator | Count | 1 | Beklenen/değerlendirilen sayı |
| MeasuredValue | MeasuredRatio | ? | Sıfır paydada yok |
| Result | Enum | 1 | PASS/FAIL/NOT_EVALUABLE |
| EvidenceRef | URI | ? | Örnek ölçüm kanıtı adresi |

**Tanım/ilişkiler:** Bir rule ve 1 execution; 0..* decision kanıtı. **BR-11:** DATA_VALIDATION tamamlanmış, rule hedef dataset INPUT olarak kayıtlı, AssessedAt start/end içinde; 0<=pay<=payda; sıfır payda NOT_EVALUABLE, MeasuredValue yok; aksi durumda ölçüm/sonuç §8 hesabına uygun. Aynı rule tekrar ölçülebilir; (RuleRef,AssessedAt) unique (eşit zaman belirsizliğini kaldırır). XSD tip/refs; PY hesap ve zaman. FAIL geçerli metadata olabilir.

### E12 — ResponsibleParty

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| PartyIdentifier | ID | 1 | PK |
| PartyKind | Enum | 1 | PERSON/TEAM/ORGANIZATION |
| Name | Text | 1 | Sorumlu taraf adı |
| Description | Description | ? | Açıklama |

**Tanım/ilişkiler:** PROV Agent, ISO/IEC 38505 ve Tozer Appendix D'den yararlanılan yerel taraf kaydı. 0..* assignment ve decision. **BR-12:** DMMM DataModelOwner Tozer anlamıyla ayrı kalır, mevcut örnekte takım kodu kullanılması kaynakla birebir aynı değil. PARTY kimliğinin owner koduyla eşleşmesi otomatik yetki anlamına gelmez; explicit assignment gerekir. Örnekler sentetik.

### E13 — ResponsibilityAssignment

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| AssignmentIdentifier | ID | 1 | PK |
| PartyRef | REF | 1 | ResponsibleParty |
| SnapshotRef veya ArtifactRef veya ExecutionRef veya PolicyRef | choice REF | 1 | Tam bir hedef |
| Role | Enum | 1 | OWNER/STEWARD/OPERATOR/APPROVER |
| ValidFrom | Time | 1 | Dahil |
| ValidTo | Time | ? | Hariç |

**Tanım/ilişkiler:** Taraf-hedef rol kaydı, Tozer Appendix D ve PROV. **BR-13:** TargetKind seçilen elementten türetilir; ValidTo varsa ValidFrom<ValidTo. İlk rol/hedef matrisi: OWNER/STEWARD → snapshot veya artifact; OPERATOR → execution; APPROVER → policy. Aynı taraf/hedef/rol için örtüşen atamalar yasak; bir hedefin birden çok tarafı olabilir. v0.5 sonrası tamamlanmış eğitim için başlangıçta etkin OPERATOR, her DATASET için CreatedAt anında etkin OWNER/STEWARD atamasından en az biri aranır (yerel kapsam, MDR-06/GOV-01). XSD choice/refs; PY role ve zaman.

### E14 — GovernancePolicy

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| PolicyIdentifier | ID | 1 | PK |
| LogicalPolicyIdentifier | ID | 1 | Politika ailesi |
| Name | Text | 1 | Ad |
| Version | Version | 1 | Sürüm |
| DatasetRef | REF | 1 | Hedef dataset sürümü |
| ApplicableExecutionType | Enum | 1 | İlk kapsam MODEL_TRAINING |
| RuleRef | REF | + | Kalite kuralları |
| DecisionMode | Enum | 1 | ALL_RULES_PASS |
| EffectiveFrom | Time | 1 | Dahil |
| EffectiveTo | Time | ? | Hariç |
| Description | Description | 1 | Politika gerekçesi |

**Tanım/ilişkiler:** ISO/IEC 38505 ve 5259-5'ten yararlanılan yerel kalite yönetişim politikası. 1 dataset, 1..* rule; 0..* assignment/decision. **BR-14:** (LogicalPolicyIdentifier,Version) unique; RuleRef listesinde tekrar yok; rule'ların DatasetRef'i aynı; EffectiveTo varsa başlangıçtan sonra; aynı dataset+işlem türünde etkin aralıklar çakışmaz (eski/yeni policy sürümü dahil). İlk sürüm sadece MODEL_TRAINING. LogicalPolicyIdentifier Aşama 3'teki Version alanına sürüm ailesi ekleyen netleştirmedir. XSD unique/refs; PY zaman ve hedef tutarlılığı.

### E15 — PolicyDecision

| Alan | Tip | Çokluk | Açıklama |
|---|---|---|---|
| DecisionIdentifier | ID | 1 | PK |
| PolicyRef | REF | 1 | GovernancePolicy |
| ExecutionRef | REF | 1 | Hedef execution |
| DatasetRef | REF | 1 | Hedef DATASET |
| DecidedByRef | REF | 1 | ResponsibleParty |
| DecidedAt | Time | 1 | Karar anı |
| AssessmentRef | REF | * | Kanıtlar |
| Decision | Enum | 1 | APPROVED/REJECTED |
| Reason | Description | 1 | Gerekçe |

**Tanım/ilişkiler:** Politika uygulamasının tarihsel kararı. 1 policy, execution, dataset, party; 0..* assessment. **BR-15:** §9 karar algoritması; aynı (PolicyRef,ExecutionRef,DatasetRef,DecidedAt) UTC instant tekrar yasak; decision/assessment refs tekrarsız; doğru hedef, zaman, APPROVER ve kanıtlar. REJECTED eksik kanıtla olabilir, gerekçe zorunlu. APPROVED ancak tüm kuralların son uygun PASS kayıtları ile; onaydan sonra yeni başarısız kanıt gelirse başlama izni tekrar değerlendirilmeli. XSD enum/refs; PY yetki ve karar.

## 5. İlişkiler ve kardinaliteler

Her satırda A'nın B sayısı ve B'nin A sayısı açıkça gösterilir. Koşullu minimumlar PY'de. `DMMMMetadata` XML kabıdır, entity değildir. `DMMMSource`, `DatasetBinding` ve choice yardımcı tiplerdir.

| A | B | A başına B | B başına A | Açıklama |
|---|---|---|---|---|
| MLContext | MLArtifact | 0..* | 1 | ContextRef |
| MLContext | MLExecution | 0..* | 1 | ContextRef |
| MLArtifact | MLEvent | 0..* | 1 | ArtifactRef |
| MLExecution | MLEvent | 0..* | 1 | ExecutionRef |
| DMMMSnapshot | MLArtifact | 0..* | DATASET 1, diğer 0 | DatasetBinding |
| DMMM DATA MODEL (snapshot) | MLArtifact | 0..* | DATASET 1, diğer 0 | DataModelRef |
| MLArtifact | DatasetField | DATASET 1..*, diğer 0 | 1 | v0.2 sonrası |
| DatasetField | DatasetMapping (hedef) | 0..* | 1 | TargetFieldRef |
| DatasetField | DatasetMapping (kaynak) | 0..* | 0..1 | SourceFieldRef; XOR DMMMSource |
| DMMM DATA MODEL ATTRIBUTE (snapshot) | DatasetMapping (kaynak) | 0..* | 0..1 | XOR SourceFieldRef |
| MLExecution | DatasetMapping | 0..* | 0..1 | Dataset kaynaklıysa 1 |
| DatasetField | AttributeUsage | 0..* | 1 | FieldRef |
| MLExecution | AttributeUsage | 0..* | 1 | ExecutionRef |
| MLEvent | AttributeUsage | 0..* | 1 | INPUT |
| QualityMetric | QualityRule | 0..* | 1 | MetricRef |
| MLArtifact (DATASET) | QualityRule | 0..* | 1 | DatasetRef |
| DatasetField | QualityRule | 0..* | 0..1 (v1 metotlarında 1) | FieldRef |
| QualityRule | QualityAssessment | 0..* | 1 | RuleRef |
| MLExecution | QualityAssessment | 0..* | 1 | DATA_VALIDATION |
| ResponsibleParty | ResponsibilityAssignment | 0..* | 1 | PartyRef |
| Snapshot / Artifact / Execution / Policy | ResponsibilityAssignment | 0..* | toplamda 1 | XOR hedef |
| MLArtifact (DATASET) | GovernancePolicy | 0..* | 1 | DatasetRef |
| GovernancePolicy | QualityRule | 1..* | 0..* | RuleRef tekrar |
| GovernancePolicy | PolicyDecision | 0..* | 1 | PolicyRef |
| MLExecution | PolicyDecision | 0..* | 1 | ExecutionRef |
| MLArtifact | PolicyDecision | 0..* | 1 | DatasetRef |
| ResponsibleParty | PolicyDecision | 0..* | 1 | DecidedByRef |
| PolicyDecision | QualityAssessment | 0..* | 0..* | APPROVED için tüm rule kanıtları |

## 6. XML serileştirme ve anahtar sözleşmesi

Şemalar XSD 1.0, `elementFormDefault="qualified"`, dmmm namespace `https://example.org/dmmm`, ml namespace `https://example.org/mldg-mm`. Bu URI'ler yerel namespace adlarıdır, web servisi değildir. Domain şeması `DMMM_Core.xsd` ile aynı klasörde tutulacak. Önerilen root `ml:MLDGMetadata`, sıra: MLContext, DMMMSnapshot, MLArtifact, MLExecution, MLEvent, DatasetField, DatasetMapping, AttributeUsage, QualityMetric, QualityRule, QualityAssessment, ResponsibleParty, ResponsibilityAssignment, GovernancePolicy, PolicyDecision. Her tür 0..* (MLContext 1..*); senaryo kabul kriterleri tüm seçili entity türlerini içeren örnek ister; cardinality'ler bütün olası domain belgeleri için her modülün dolu olmasını zorlamaz. v0.1 yalnız E01–E04; v0.2 snapshot ve alanlar eklenir; sonraki sürümler önceki veri tiplerini korur ama yeni semantik koşullar nedeniyle eski fixture güncellemesi gerekebilir.

Örnek XSD parçası (nihai XSD değildir):

```xml
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
           xmlns:dmmm="https://example.org/dmmm"
           xmlns:ml="https://example.org/mldg-mm"
           targetNamespace="https://example.org/mldg-mm"
           elementFormDefault="qualified" version="0.2">
  <xs:import namespace="https://example.org/dmmm" schemaLocation="DMMM_Core.xsd"/>
  <!-- DMMMSnapshotType içerisinde tam bir imported root: -->
  <!-- <xs:element ref="dmmm:DMMMMetadata"/> -->
  <!-- Root altında tüm domain kayıtları ve key/keyref tanımları -->
</xs:schema>
```

`xs:import` yalnız şema bileşenlerini yeniden kullanır, otomatik veritabanı join'i veya XML yükleme sağlamaz. Inline snapshot, hem DMMM global elementini hem IdentifierType'ı fiilen kullanır. Aşağıdaki örnek yapı kısaltılmıştır, valid XML fixture değildir:

```xml
<ml:MLDGMetadata xmlns:ml="https://example.org/mldg-mm"
                 xmlns:dmmm="https://example.org/dmmm"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="https://example.org/mldg-mm MLDG_MM.xsd">
  <!-- Context -->
  <ml:DMMMSnapshot>
    <ml:SnapshotIdentifier>S1</ml:SnapshotIdentifier>
    <!-- diğer snapshot metadata alanları ve SHA256 -->
    <dmmm:DMMMMetadata>
      <!-- DMMM_Core.xsd'ye uygun gerçek metadata kayıtları -->
    </dmmm:DMMMMetadata>
  </ml:DMMMSnapshot>
  <!-- MLArtifact, MLExecution, MLEvent ve diğer kayıtlar -->
</ml:MLDGMetadata>
```

### 6.1. Key/unique listesi

Her entity için root seviyesinde `xs:key`: selector `ml:<EntityName>`, field `ml:<IdentifierName>`. Örnek:

```xml
<xs:key name="ArtifactKey">
  <xs:selector xpath="ml:MLArtifact"/>
  <xs:field xpath="ml:ArtifactIdentifier"/>
</xs:key>
<xs:keyref name="EventToArtifact" refer="ml:ArtifactKey">
  <xs:selector xpath="ml:MLEvent"/>
  <xs:field xpath="ml:ArtifactRef"/>
</xs:keyref>
```

| Key | Entity | Field |
|---|---|---|
| ContextKey | MLContext | ContextIdentifier |
| SnapshotKey | DMMMSnapshot | SnapshotIdentifier |
| ArtifactKey | MLArtifact | ArtifactIdentifier |
| ExecutionKey | MLExecution | ExecutionIdentifier |
| EventKey | MLEvent | EventIdentifier |
| FieldKey | DatasetField | FieldIdentifier |
| MappingKey | DatasetMapping | MappingIdentifier |
| UsageKey | AttributeUsage | UsageIdentifier |
| MetricKey | QualityMetric | MetricIdentifier |
| RuleKey | QualityRule | RuleIdentifier |
| AssessmentKey | QualityAssessment | AssessmentIdentifier |
| PartyKey | ResponsibleParty | PartyIdentifier |
| AssignmentKey | ResponsibilityAssignment | AssignmentIdentifier |
| PolicyKey | GovernancePolicy | PolicyIdentifier |
| DecisionKey | PolicyDecision | DecisionIdentifier |

Ek `xs:unique` (alanlar zorunlu ise `xs:key` de teknik olarak mümkün): ArtifactFamilyVersion, SnapshotSeriesVersion, FieldNameWithinDataset, LogicalFieldWithinDataset, EventTuple, UsageTuple, PolicyFamilyVersion, AssessmentRuleTime. Field listeleri sırasıyla (LogicalArtifactIdentifier,Version), (LogicalSnapshotSeriesIdentifier,Version), (DatasetArtifactRef,FieldName), (DatasetArtifactRef,LogicalFieldIdentifier), (ArtifactRef,ExecutionRef,Direction), (InputEventRef,FieldRef,UsageRole), (LogicalPolicyIdentifier,Version), (RuleRef,AssessedAt). Assessment zamanının aynı UTC anı olarak normalizasyonu PY'de de yapılır. Repeated RuleRef/AssessmentRef öğelerinde uniqueness PY ile; türler arası ID tekrarları PY ile. PolicyDecision zaman tuple'ı PY UTC instant denetimi.

### 6.2. Keyref listesi

Selector tüm root altındaki ML entity veya tekrar eden referans öğesidir. Tekli alanlar için field `ml:Alan`; choice'ta ilgili opsiyonel alan bulunmadığında keyref uygulanmaz; choice yapısı tam bir hedefi zorlar. Repeat için selector `ml:GovernancePolicy/ml:RuleRef` gibi, field `.` (metin içeriği). Her referans ayrı keyref olarak oluşturulur.

| Selector (ml prefix varsayılan gösterim) | Field | Refer |
|---|---|---|
| MLArtifact | ContextRef | ContextKey |
| MLArtifact/DatasetBinding | SnapshotRef | SnapshotKey |
| MLExecution | ContextRef | ContextKey |
| MLEvent | ArtifactRef | ArtifactKey |
| MLEvent | ExecutionRef | ExecutionKey |
| DatasetField | DatasetArtifactRef | ArtifactKey |
| DatasetMapping | TargetFieldRef | FieldKey |
| DatasetMapping | SourceFieldRef | FieldKey |
| DatasetMapping/DMMMSource | SnapshotRef | SnapshotKey |
| DatasetMapping | ExecutionRef | ExecutionKey |
| AttributeUsage | FieldRef | FieldKey |
| AttributeUsage | ExecutionRef | ExecutionKey |
| AttributeUsage | InputEventRef | EventKey |
| QualityRule | MetricRef | MetricKey |
| QualityRule | DatasetRef | ArtifactKey |
| QualityRule | FieldRef | FieldKey |
| QualityAssessment | RuleRef | RuleKey |
| QualityAssessment | ExecutionRef | ExecutionKey |
| ResponsibilityAssignment | PartyRef | PartyKey |
| ResponsibilityAssignment | SnapshotRef | SnapshotKey |
| ResponsibilityAssignment | ArtifactRef | ArtifactKey |
| ResponsibilityAssignment | ExecutionRef | ExecutionKey |
| ResponsibilityAssignment | PolicyRef | PolicyKey |
| GovernancePolicy | DatasetRef | ArtifactKey |
| GovernancePolicy/RuleRef | . | RuleKey |
| PolicyDecision | PolicyRef | PolicyKey |
| PolicyDecision | ExecutionRef | ExecutionKey |
| PolicyDecision | DatasetRef | ArtifactKey |
| PolicyDecision | DecidedByRef | PartyKey |
| PolicyDecision/AssessmentRef | . | AssessmentKey |

DMMM `DataModelRef` ve `DMMMSource` üçlü anahtarının seçilen snapshot'a ait olması PY'de çözülür. Snapshot'ın içindeki mevcut DMMM key/keyref'leri korunur. Root genelinde tüm DMMM kayıtlarına tek key uygulamak, S1 ve S2'de aynı CUSTOMER kimliğini hatalı biçimde çakıştırır. Nested ATTRIBUTE için üst ENTITY kimliği XSD 1.0 kısıtlı XPath ile doğrudan bir alan olarak seçilemez. Bu nedenle PY ayrıca gerçek global attribute üyeliğini doğrular. XSD keyref doğru türde kaydın varlığını denetler; DATASET vs TRAINED_MODEL gibi iş anlamını değil.

## 7. Snapshot ve hash sözleşmesi

1. Her snapshot içine `dmmm:DMMMMetadata` ekle; bağımsız çekirdek XSD ile doğrula. v0.4.1 için mevcut semantic_checks yalnız bu root üzerinde çalıştırılmalı (tüm ana root'ta çağırılırsa snapshot kimlikleri karışabilir).
2. XML güvenli parse: DTD/entity çözümleme ve ağ kapalı (`resolve_entities=False, load_dtd=False, no_network=True`); DOCTYPE reddi, XInclude çalıştırma yok, şema yerel güvenilir dosyadan yüklenir. `xsi:schemaLocation` dışarıdan şema indirmek için kullanılmaz.
3. Canonicalization: W3C Exclusive XML Canonicalization 1.0, comments yok, UTF-8 canonical bytes. `hashlib.sha256(etree.tostring(node, method='c14n', exclusive=True, with_comments=False)).hexdigest()`. `node` yalnız imported DMMMMetadata subtree; SHA256 alanı dışında. DMMM subtree oluşturulup nihai format verildikten sonra hash hesaplanır; daha sonra iç girintiler, namespace prefix, değer veya `xsi:schemaLocation` değişiklikleri digest'i değiştirebilir. Parser whitespace'i korur. Üst XML biçimlendirmesi sırasında subtree değiştirilmemeli. Bu hash semantik eşdeğerlik veya kaynak güvenilirliği garantisi değildir.
4. SnapshotRef ile seçilen subtree'yi bul. `DataModelIdentifier` ve `(model,entity,attribute)` index'lerini her snapshot için ayrı oluştur. Source ve target bağlamı kontrolü BR-07. Artifact sürüm ailesi ve Field logical ID üzerinden karşılaştır.
5. Immutable geçmiş için Git veya harici güvenilir kayıt ile daha önceki digest karşılaştırması gerekir; kendi hash alanını da değiştiren bir kişi salt iç doğrulama ile tespit edilemez.

## 8. Kalite hesapları ve örnek veri

İlk kapsamda iki alan düzeyi ölçüm: NON_MISSING_RATIO_V1: pay = null/eksik olmayan değer sayısı, payda = beklenen değer sayısı (alanın satır sayısı); boş string/whitespace örnek CSV politikasında eksik sayılır. DOMAIN_MATCH_RATIO_V1: pay = seçilmiş değer alanı kuralına uygun değer sayısı, payda = değerlendirilen tüm beklenen değerler; bu yerel prototipte null/eksik uygun sayılmaz. Örnek yerel kontrol `total_spending` için Decimal parse edilebilir, sonlu ve >=0. CSV okuma ve gerçek hesap Aşama 6'da; metadata sayıları kendi başına gerçek veri kanıtı değildir. Payda sıfırsa pay da 0, MeasuredValue yok, NOT_EVALUABLE. Negatif sayılar XSD tarafından reddedilir.

PY `Decimal(n)/Decimal(d)` için ROUND_HALF_UP altı ondalık, büyük tamsayılar için kesin Fraction/uygun precision kullan. Saklanan değer sayısal eşitlikle yuvarlanmış değere karşılaştırılır. PASS/FAIL için kesin karşılaştırma `n` ile `threshold*d` arasında yapılır (Decimal/Fraction ile, float yok), yuvarlanmış gösterimle değil. GE >=, LE <=, EQ ==. Örnek: 980/1000=0.980000, threshold .99, GE => FAIL; 0/0 => NOT_EVALUABLE; 9899999/10000000=.9899999 gösterim .990000 olsa da FAIL. Assessment bir kalite ölçümünden farklı olarak XML'in doğrulama sonucu değildir.

## 9. Yönetişim ve zaman kuralları

- Zamanlar timezone içermeli, Python datetime ile UTC'ye normalize edilmeli; ilk destek YYYY-MM-DDThh:mm:ss[.ffffff](Z|±hh:mm), dört basamak pozitif yıl, 24:00 ve leap second kapsam dışı; XSD tarih tipi + PY profil doğrulaması. Kayıtlar gelecekteki planları değil gerçekleşmiş olayları temsil eder; PLANNED zamanı gerçek başlangıç değildir.
- Etkin policy/assignment aralığı `[from,to)`, to yoksa sınırsız. `EffectiveFrom <= DecidedAt < EffectiveTo` ve ilgili APPROVER assignment aynı anda etkin. Policy dataset ve execution type ile eşleşmeli; gerçekleşmiş execution için karar başlangıçtan önce olmalı. PLANNED execution üzerinde decision olabilir; henüz INPUT event olmaması hata değil. DatasetRef karar ile planlanan hedefi bildirir. Geçmiş decision sonradan policy sona erdi diye geçersiz olmaz.
- Her decision için ilgili rule'ların karar anına kadar (AssessedAt <= DecidedAt) tamamlanmış uygun validation execution'larında en yeni assessment'ı bul (validation EndTime <= DecidedAt). EvidenceRefs sadece ilgili policy rule'ları, aynı dataset sürümü ve bu son uygun kayıtlar olmalı; rule başına en çok 1. Aynı rule/UTC ölçüm anı tekrar yasak. APPROVED için tüm rule'lar PASS ve tam evidence set. REJECTED, eksik kanıt, FAIL veya yerel insan kararı nedeniyle olabilir; reason zorunlu.
- v0.5 sonrası gerçekleşmiş MODEL_TRAINING (RUNNING, COMPLETED, FAILED) her dataset INPUT için start anında etkin policy varsa aynı policy/execution/dataset üçlüsündeki start öncesi son decision APPROVED olmalı; eşit UTC karar zamanı yasak. Policy etkin değilse bu yerel kural otomatik onay şartı getirmez; demo dataset'leri için policy tanımlıdır. Son kararın kanıtları start anında en güncel uygun assessment'lar olmalı ve PASS; arada yeni kanıt gelmişse yeniden onay gerekir (conservative). Start anında etkin operator; onaylayanın yetkisi karar anında değerlendirilir. Bu kurallar metadata tutarlılık denetimidir; çalışan pipeline'ı fiilen durdurmaz.
- Örnek: DSV1 1000/1000 PASS → APPROVED → TRAIN_001 gerçekleşir. DSV2 980/1000 FAIL → REJECTED → TRAIN_002 PLANNED, gerçek event yok. Yanlış APPROVED veya redden sonra aktif policy varken gerçek eğitim, semantik hatadır. Kalite başarısızlığı saklanmalıdır, silinmemelidir.

## 10. UML modülleri ve bütünleşik görünüm

Diyagramlar UML sınıf diyagramı gösterimi olarak Mermaid kaynaklarıdır; ilişki uçları çokluk belirtir. Koşullu ve XOR kuralları §4–5'te tanımlıdır. Sınıf başına ayrıntılı nitelikler veri sözlüğünde; diyagramlar okunabilirlik için başlıca alanları gösterir.

```mermaid
classDiagram
  class MLContext {
    ContextIdentifier
  }
  class MLArtifact {
    ArtifactIdentifier
    LogicalArtifactIdentifier
    Version
    ArtifactKind
  }
  class MLExecution {
    ExecutionIdentifier
    ExecutionType
    Status
  }
  class MLEvent {
    EventIdentifier
    Direction
  }
  MLContext "1" -- "0..*" MLArtifact : groups
  MLContext "1" -- "0..*" MLExecution : groups
  MLArtifact "1" -- "0..*" MLEvent : participates
  MLExecution "1" -- "0..*" MLEvent : records
```

```mermaid
classDiagram
  class DMMMSnapshot
  class DMMMMetadata
  class DataModelAttribute
  class MLArtifact
  class DatasetField
  class DatasetMapping
  class AttributeUsage
  class MLExecution
  class MLEvent
  DMMMSnapshot "1" *-- "1" DMMMMetadata : imported root
  DMMMMetadata "1" -- "0..*" DataModelAttribute : contains
  DMMMSnapshot "0..1" -- "0..*" MLArtifact : dataset binding
  MLArtifact "1" -- "0..*" DatasetField : fields
  DatasetField "1" -- "0..*" DatasetMapping : target
  DatasetField "0..1" -- "0..*" DatasetMapping : source XOR
  DataModelAttribute "0..1" -- "0..*" DatasetMapping : source XOR scoped
  MLExecution "0..1" -- "0..*" DatasetMapping : transforms
  DatasetField "1" -- "0..*" AttributeUsage : actual use
  MLExecution "1" -- "0..*" AttributeUsage : uses
  MLEvent "1" -- "0..*" AttributeUsage : input evidence
```

```mermaid
classDiagram
  class QualityMetric
  class QualityRule
  class QualityAssessment
  class MLArtifact
  class DatasetField
  class MLExecution
  QualityMetric "1" -- "0..*" QualityRule : measures
  MLArtifact "1" -- "0..*" QualityRule : dataset target
  DatasetField "0..1" -- "0..*" QualityRule : field target
  QualityRule "1" -- "0..*" QualityAssessment : evaluated
  MLExecution "1" -- "0..*" QualityAssessment : validation run
```

```mermaid
classDiagram
  class ResponsibleParty
  class ResponsibilityAssignment
  class GovernancePolicy
  class PolicyDecision
  class QualityRule
  class QualityAssessment
  class MLArtifact
  class MLExecution
  class DMMMSnapshot
  ResponsibleParty "1" -- "0..*" ResponsibilityAssignment : assigned
  DMMMSnapshot "0..1" -- "0..*" ResponsibilityAssignment : target XOR
  MLArtifact "0..1" -- "0..*" ResponsibilityAssignment : target XOR
  MLExecution "0..1" -- "0..*" ResponsibilityAssignment : target XOR
  GovernancePolicy "0..1" -- "0..*" ResponsibilityAssignment : target XOR
  MLArtifact "1" -- "0..*" GovernancePolicy : governs
  GovernancePolicy "0..*" -- "1..*" QualityRule : requires
  GovernancePolicy "1" -- "0..*" PolicyDecision : applied
  MLExecution "1" -- "0..*" PolicyDecision : execution
  MLArtifact "1" -- "0..*" PolicyDecision : dataset
  ResponsibleParty "1" -- "0..*" PolicyDecision : decides
  PolicyDecision "0..*" -- "0..*" QualityAssessment : evidence
```

Bütünleşik görsel için `MLDG_MM_UML_Overview.png`; DMMM kutusunda mevcut 8 sınıf ve temel bağlantılar, domain tarafında 15 entity. Diyagramda çapraz hatların okunabilirliği için bazı çokluklar metinsel §5'e bırakılmıştır. Aşama 5 sonunda UML-XSD alan eşleştirmesi ayrıca kontrol edilecek.

## 11. Etki analizi algoritmasının sözleşmesi (v0.6)

Girdi: eski ve yeni DATASET artifact ID'leri (aynı logical family) veya iki snapshot'taki kaynak DMMM üçlü anahtarı. Alanları logical field ID üzerinden eşleştir; eklenen/silinen alan ve (scheme,name,precision,scale,length,nullable,unit) farkı kaydet. Aynı source anlamının değişimini snapshot içindeki ilgili entity/attribute/domain/type tanımları üzerinden karşılaştır (description değişimi potansiyel semantik değişiklik, kesin anlam değişimi iddia edilmez).

1. Değişen eski field veya kaynak DMMM referansını başlangıç düğümü olarak al; DatasetMapping source→target ile transitif field bağımlılıklarını izle (visited set, graph döngü kontrolü).
2. Her etkilenen field için AttributeUsage üzerinden execution/input event ve role bilgilerini al; FEATURE/LABEL/FILTER/OTHER ayrı raporlanır. COMPLETE input kapsamı ve kayıt yok ise kayıtlı kapsamda doğrudan kullanım yok; PARTIAL/UNKNOWN ise bilinmeyen potansiyel bağımlılık ayrı raporlanır. Dataset-level input var diye bütün sütunlara gerçek usage atfedilmez.
3. Execution OUTPUT event'lerinden potansiyel downstream artifact'ları, bunların sonraki INPUT event'lerinden downstream execution'ları izleyebilirsin; doğrudan alan katkısı olmayan bağlantıları coarse-grained/potential olarak ayır. Model doğrudan bozuldu denmez. ExpectedDatatype ile karşılaştır, varsa dönüşüm bilgisi; uyumluluk kanıtı yoksa inceleme uyarısı.
4. İlgili quality rule, assessment, policy, assignment ve decision bilgilerini bağla; eski ve yeni version farklı kayıtlar olarak korunur. Hesaplanan rapor `ImpactAssessment` entity'si değildir. Çıktı: değişim türü, eski/yeni field ID, lineage yolu, kullanılan role, affected execution/artifact, coverage, potansiyel risk ve sorumlu/politika. Veri kümesi örneği `F_SPEND_V1` DECIMAL(12,2) → `F_SPEND_V2` STRING; `TRAIN_001`/`MODEL_V1` aday; F_ID COMPLETE örneğinde doğrudan feature etkisi yok.

## 12. Standart gereksinim izlenebilirliği ve kabul test planı

Bu tablo Aşama 1/2'deki 21 yerel gereksinim kodunu korur. Normatif ISO clause uygunluk kanıtı değildir. Tüm testler plan, §13'teki küçük probe hariç henüz koşulmadı.

| ID | Tasarım / kaynak | Beklenen doğrulama |
|---|---|---|
| MDR-01 | 11179-3; §6, BR-01/05/06/08 | Tekrarlı ID ve family/sürüm reddi, snapshot ayrımı; token whitespace uyumu |
| MDR-02 | 11179-3; veri sözlüğü, DMMM bakım | Boş zorunlu açıklama reddi |
| MDR-03 | 11179-31; BR-06/07 | Aynı anlam DECIMAL/STRING farklı field sürümleri |
| MDR-04 | 11179-31; DMMM + BR-10/11 | Bozuk domain ref reddi ve domain uygunluğu ölçümü |
| MDR-05 | 11179-3/-6; BR-05 | İçerik hash farkı ve tarihsel snapshot referansı |
| MDR-06 | 11179-3/-6; BR-05/12/13 | Bilinmeyen party/status, dataset owner yokluğu reddi; genel registry yok |
| MDR-07 | 11179-33; BR-01/06 | Dataset binding ve alanlar, model dataset olamaz |
| DQ-01 | 5259-2; BR-09 | Bilinmeyen metot veya characteristic mismatch reddi |
| DQ-02 | 5259-2/-3; BR-10 | Threshold 1.5, yanlış field/dataset reddi |
| DQ-03 | 5259-2; BR-11, §8 | Doğru FAIL kabul; yanlış PASS, yanlış ölçüm, 0/0 PASS reddi |
| DQ-04 | 5259-3/-4; BR-11 | İki dataset sürümü, tekrar ölçüm geçmişi |
| GOV-01 | 38505,5259-5; BR-12–14 | Yetkisiz rol, örtüşen policy, bilinmeyen refs reddi |
| GOV-02 | 38505,5259-5; BR-15, §9 | FAIL ile APPROVED, eski kanıt, redden sonra eğitim reddi; REJECTED kabul |
| LC-01 | 8183; BR-02/03 | Ters zaman ve PLANNED gerçek event reddi |
| LC-02 | 8183,11179-33; BR-01/05 | Yeni artifact/snapshot eski kaydı değiştirmez |
| PR-01 | PROV/MLMD; BR-03 | Olmayan artifact/exec; çift üretici; döngü reddi |
| PR-02 | PROV/Tozer; BR-13 | Operator ve approver sorgulanabilir |
| PR-03 | PROV/OpenLineage/DMMM; BR-07/08 | Yanlış snapshot/source, OUTPUT usage, yanlış dataset field ve mapping döngüsü reddi |
| IA-01 | Yerel; §11 | Değişen field→training/model adayları, COMPLETE vs UNKNOWN ayrımı |
| XSD-01 | W3C XSD; ADR-07, §6 | Import ile gömülü DMMM root doğrulanır |
| XSD-02 | W3C XSD + PY; §6–7 | İç DMMM refs, domain refs ve scoped source triple denetimi |

Pozitif fixture: EXP_PURCHASE_PREDICTION, S1, DS_V1, DS_V2, MODEL_V1; iki dataset için SPEND ve ID logical field (mevcut DMMM örneğinde customer_id DataModelAttribute üyeliği yok, kopyaya ekle), DS_V1 external, DS_V2 external (örnek kaynak değişimi; dönüşüm testinde ayrı LOCAL dataset üretimi gösterilir). DS_V1 quality validation ve eğitim INPUT'ları, MODEL_V1 LOCAL OUTPUT; 1000/1000 PASS ve onay, DS_V2 980/1000 FAIL ve ret, TRAIN_002 PLANNED. Bütün zamanlar kronolojik UTC sentetik; role assignment'lar oluşturma/başlangıç/karar anında etkin. Dataset field coverage COMPLETE yalnız demo fixture'da tam kayıt varsayımıyla; ayrı PARTIAL/UNKNOWN fixture. Aynı S1 iki dataset için geçerli; mantıksal tanım değişikliği S2 testinde gösterilecek. Eski örneğin `ID_DOMAIN` açıklaması ile TEXT tipi uyumsuzluğu ve Tozer owner kişi/team farkı bakım notu olarak korunur; yeni fixture'da net sentetik açıklama kullanılır.

## 13. Aşama 4 teknik fizibilite testi — gerçekleştirildi

Mevcut `DMMM_Core.xsd` v0.4.1 ile lxml XMLSchema üzerinde geçici minimal domain şeması oluşturuldu: `xs:import`, DMMMSnapshot içine `ref="dmmm:DMMMMetadata"`, SnapshotKey ve MappingToSnapshot keyref. `DMMM_Valid.xml` iki farklı snapshot'a kopyalandı; source triple snapshot bazlı Python index ile kontrol edildi. Nihai dosyalar değiştirilmedi, tüm 15 entity implemente edilmedi.

| Test | Beklenen ve gözlenen |
|---|---|
| S1 ve S2 içinde aynı DMMM kimlikleri | OK — iki scope bağımsız |
| Olmayan SnapshotRef S404 | XSD_REJECT |
| Tekrarlanan snapshot kimliği | XSD_REJECT |
| S2 içinde olmayan DOMAIN referansı | XSD_REJECT — imported core çalışıyor |
| Kaynak üçlü yalnız S2'de var, mapping S1'i gösteriyor | XSD geçer, PY_REJECT — doğru snapshot gerekli |
| Exclusive C14N hash embedding ve serialize/reparse sonrası | OK — aynı subtree digest'i |
| DMMM açıklaması değiştirilince hash | OK — digest değişti |

7/7 mini fizibilite kontrolü beklenen sonucu verdi. Bu, import/anahtar kapsamı ve hash tasarımının seçili örnekte mümkün olduğunu gösterir; 15 entity ve iş kurallarının test edildiği anlamına gelmez. Probe kodu teslim implementasyonu değildir. Full validator v0.4.2 bakım maddeleriyle birlikte Aşama 5–6'da geliştirilecek.

## 14. Aşama 5 geliştirme sözleşmesi

| Sürüm | Entity / özellik | Çıkış koşulu |
|---|---|---|
| v0.1 | E01–04, import edilen IdentifierType, root, keys/refs | Minimal context/dataset/train/model XML + pozitif/negatif referans/durum testleri; binding ve usage zorunluluğu v0.2'ye kadar uygulanmaz |
| v0.2 | E05–08, imported DMMM root, binding, mapping, usage | Snapshot hash, doğru DMMM üçlü üyelik, dataset/field/event uyumu; DMMM bakım maddelerini tamamla veya validator'da açık uyum adaptörü sağla |
| v0.3 | Lifecycle/provenance | Üretici, zaman, döngü, version, coverage kuralları |
| v0.4 | E09–11 | Ratio/threshold ve PASS/FAIL/NOT_EVALUABLE testleri, örnek CSV ölçümü |
| v0.5 | E12–15 | Sorumluluk, policy kararları, zaman ve kanıt, ret senaryosu |
| v0.6 | Impact analysis | Alan sürüm değişimi ve potansiyel etki raporu |
| v1.0 | Bütünleşik paket | 23 entity, 21 yerel gereksinimin kabul testleri, UML-XSD eşleştirmesi ve rapor |

DMMM Core v0.4.1 orijinal dosyaları korunmuştur. v0.4.2 bakım önerileri: whitespace-only açıklama, normalize kimlik, örnek ID_DOMAIN/value-check açıklaması, negatif testler. DMMM Tozer kapsamındaki IDENTIFIER/FOREIGN IDENTIFIER eksiklikleri devam eder. İlk final paket üç ana dosya + yardımcı docs, diagram, validator ve testler olarak sunulacak; PDF veya üretim uygulaması zorunlu değil.

## 15. Kaynaklar ve sınırlılıklar

- Tozer, G. (1999). *Metadata Management for Information Control and Business Success*. Appendix A/B/D; proje kaynak kitabı. DMMM'nin kısmi temsili ve kaynak ilişkilerinin kapsamı Aşama 2'de belgelenmiştir.
- ISO/IEC 11179-3/-30/-31/-33/-6:2023; ISO/IEC 5259-2/-3/-4:2024, -5:2025; ISO/IEC 8183:2023; ISO/IEC 38505-1 (Aşama 1'de incelenen baskı). Resmî katalog bağlantıları `Standards_Analysis.md` ve `MLDG_MM_Entity_Selection.md` kaynakçalarında. Burada yeni normatif hüküm iddiası yoktur.
- [Google MLMD](https://www.tensorflow.org/tfx/guide/mlmd); [W3C PROV-DM](https://www.w3.org/TR/prov-dm/); [PROV-CONSTRAINTS](https://www.w3.org/TR/prov-constraints/); [OpenLineage Column Lineage](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/). Yerel kavramsal uyarlamalar, format uyumluluğu iddia edilmez.
- [W3C XML Schema 1.0 Structures §3.11](https://www.w3.org/TR/xmlschema-1/#cIdentity-constraint_Definitions), [Datatypes](https://www.w3.org/TR/xmlschema-2/); [Exclusive XML Canonicalization 1.0](https://www.w3.org/TR/xml-exc-c14n/). Scope ve canonicalization seçiminin teknik dayanakları.

**Aşama 4 çıkışı:** 15 entity için veri sözlüğü, ilişkiler ve çokluklar, anahtar/ref kapsamı, XML serileştirme, iş kuralları, UML modülleri, doğrulama ayrımı, test planı ve küçük fizibilite denemesi tamamlandı. Domain XSD, gerçek fixture ve tüm testler Aşama 5–6'ya aittir.

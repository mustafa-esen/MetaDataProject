# MLDG-MM — Final UML Design & Verification

**Sürüm:** RC2 kaynaklarına dayalı UML doğrulama eki (2026-12-16). DMMM XSD 0.4.1 / MLDG-MM XSD 0.5 / RC1 semantik profil / v0.6 impact analysis. Bu çalışma final release değildir.

## 1. İnceleme kapsamı ve yöntem

Kaynak olarak `MLDG_MM_v1.0_RC2.zip` içindeki `DMMM_Core.xsd`, `MLDG_MM.xsd`, `MLDG_MM_Example.xml`, `docs/MLDG_MM_Metamodel_Design.md` (§3–6), `docs/UML_XSD_Uyumluluk_ve_Sinirlar.md`, `tests/validate_mldg.py`, `tests/xml_common.py` ve `README.md` kullanıldı. Eski overview PNG’si tek başına tasarım otoritesi olarak kullanılmadı. XSD ağaçlarından sınıf isimleri, alanlar, sıralar, çokluklar, tipler ve anahtar/referans kısıtları çıkarıldı; koddan koşullu kurallar kontrol edildi. Üç diyagramın SVG ve PNG çıktıları üretildi ve önizlemeleri incelendi.

## 2. Çıktılar ve nasıl okunacağı

| Diyagram | Kapsam |
|---|---|
| `DMMM_Core_UML` | 8 entity; 31 alan/element alternatifi (iç içe Attribute dahil), 8 keyref, 1 containment, 2 Python attribute lookup |
| `MLDG_MM_Domain_UML` | 15 entity; tüm alanlar ve choice alternatifleri; 30 keyref; 2 DMMM çapraz lookup + embedded root; DMMM dış sınıf kutuları domain sayısına dahil değil |
| `MLDG_MM_Integrated_UML` | 23 entity’nin ayrı sınıfları, anahtarlar, tüm doğrudan keyref’ler ve çapraz bağlantılar; teknik XML kabı ayrıca gösterilir |

Her diyagram `.svg` (vektörel, yakınlaştırma), `.png` (150 dpi raster) ve `.dot` (düzenlenebilir Graphviz kaynak) biçiminde sunulur. Aynı diyagramın üç biçimi üç farklı model değildir. İlişkiler yoğun olduğu için özellikle domain ve integrated diyagramlarını yakınlaştırarak okuyun. Rapor/sunumda modül düzeyinde kırpılmış görünümler kullanmak daha okunaklı olabilir.

- `[K]`: metadata kimliği; bileşik alanlar birlikte anahtardır. ATTRIBUTE için parent ENTITY kapsamındaki yerel `xs:unique` işaretlenir. Tozer’ın IDENTIFIER entity’si değildir.
- `ID`: `dmmm:IdentifierType` (xs:token minLength=1). `xs:` / `ml:` tip önekleri görselde kısaltılır; `dmmm:AttributeType` ayrı tutulur. `[1]`, `[0..1]`, `[0..*]`, `[1..*]` XSD alan çokluğudur.
- Çizginin hedef ucundaki çokluk bir kaynak kayıt için hedef kayıt sayısıdır; kaynak ucundaki çokluk bir hedef için olası referans veren kayıt sayısıdır. Dolu elmas XML containment’ı, ok referans yönünü gösterir (data lineage yönü değildir). Düz çizgiler XSD, kesikli turuncu çizgiler Python lookup; integrated diyagramdaki noktalı `scopes` çizgisi XML kabının kapsamını şematik olarak gösterir.
- Choice gruplarında tek alternatif seçilir; ayrı ayrı `0..1` referanslar toplamda tam bir hedef/kaynak zorunluluğu taşır. DOMAIN value-check ikilisi birlikte bulunur veya birlikte yoktur.
- DMMMMetadata ve MLDGMetadata XML kök kapları; DatasetBindingType ve DMMMSourceType yardımcı değer yapılarıdır, 23 entity sayısına eklenmez.

## 3. Ölçülebilir yapısal karşılaştırma

| Kontrol | Sonuç |
|---|---:|
| DMMM kavramsal entity | 8/8 |
| MLDG-MM domain entity | 15/15 |
| MLDG doğrudan adlandırılmış XSD elementi | 112/112 |
| Gömülü global DMMMMetadata referansı | 1/1 |
| Choice grupları (alternatif ad/tipleri dahil) | 2/2 |
| Yardımcı tipler (DatasetBindingType ve DMMMSourceType) | 6/6 alan |
| Tasarım sözlüğü satırı (isim, sıralama, çokluk, tip ailesi) | 115/115 |
| Choice alternatifleri dahil gerçek element konumları | 119 |
| Enum değer kümeleri | 23/23 (22 sözlük enum’u + yerel PolicyExecutionTypeEnum) |
| Enum alanına doğru enum tipi atanması | 25/25 |
| MLDG root xs:key | 15/15 |
| MLDG xs:unique alan demetleri | 8/8 |
| MLDG xs:keyref selector/field/target | 30/30 |
| DMMM xs:key / xs:unique / xs:keyref (mevcut) | 7 / 1 / 8 |
| Toplam kimlik/referans kısıtı | 69 |

112 önceki denetimdeki doğrudan **adlandırılmış** alan sayısıdır. 115 satır hesabında 112 adlandırılmış alan + 1 global element referansı + 2 choice grubu vardır; choice grupları 2 ve 4 alternatif içerdiğinden element konumu sayısı 119 olur. Yardımcı DatasetBindingType (2 alan) ve DMMMSourceType (4 alan) bu sayılara dahil değildir. DMMM 31 element sayısı DOMAIN opsiyonel çiftindeki iki alanı ve ENTITY içindeki Attribute koleksiyonunu kapsar. Her sayı farklı bir sayım düzeyini ifade eder. `UML_XSD_Attribute_Matrix.tsv` satır bazındaki karşılaştırmayı içerir. Tip ailesi karşılaştırmasında genel Enum ifadeleri ayrıca gerçek enum tip ataması ve değer listesiyle doğrulandı.

**Sonuç:** İncelenen XSD yapısı ile Aşama 4’teki doğrudan domain veri sözlüğü arasında uyuşmazlık bulunmadı. Bu, tüm UML semantiğinin biçimsel eşdeğerlik kanıtı veya tam standart uygunluğu değildir.


### 3.1. Bileşik benzersizlik kısıtları

| XSD unique | Alanlar (birlikte) |
|---|---|
| ArtifactFamilyVersion | LogicalArtifactIdentifier, Version |
| EventTuple | ArtifactRef, ExecutionRef, Direction |
| SnapshotSeriesVersion | LogicalSnapshotSeriesIdentifier, Version |
| FieldNameWithinDataset | DatasetArtifactRef, FieldName |
| LogicalFieldWithinDataset | DatasetArtifactRef, LogicalFieldIdentifier |
| UsageTuple | InputEventRef, FieldRef, UsageRole |
| AssessmentRuleTime | RuleRef, AssessedAt |
| PolicyFamilyVersion | LogicalPolicyIdentifier, Version |

## 4. DMMM Core ilişkileri ve kimlikler

| Kaynak | Hedef | XSD hedef çokluğu | Kısıt |
|---|---|---|---|
| Domain | AttributeType | 1 | `DomainToType` |
| Attribute | Domain | 1 | `AttributeToDomain` |
| DataModelEntity | DataModel | 1 | `ModelEntityToModel` |
| DataModelEntity | Entity | 1 | `ModelEntityToEntity` |
| DataModelAttribute | DataModelEntity | 1 | `ModelAttributeToModelEntity` |
| Relationship | Entity | 1 | `RelationshipToDominant` |
| Relationship | Entity | 1 | `RelationshipToDependent` |
| Domain | Entity | 0..1 | `DomainValueCheckToEntity` |
| Entity | Attribute | 1..* | İç içe kayıt, minOccurs=1 |
| DataModelAttribute | Attribute | 1 | Python: EntityIdentifier + AttributeIdentifier |
| Domain | Attribute | 0..1 | Python: value-check çifti |

DMMM `DataModelAttribute` kaydı DATA MODEL’e `DataModelEntity` üzerinden, `Attribute` ise `AttributeTypeDefinition` kaydına DOMAIN üzerinden bağlanır; ayrı keyref varmış gibi gösterilmez. `Relationship` sınıfındaki `DependentCardinalityMinimum`, `DominantCardinalityMinimum` ve opsiyonel `DependentCardinalityMaximum` gerçek iş verisinin kardinalite tanımlarıdır; diagramdaki Relationship→Entity metadata ilişki uçlarıyla aynı kavram değildir. XSD, gerçek müşteri/sipariş satırlarının kardinalitesini denetlemez. DMMM’de 7 root key ve ATTRIBUTE için parent ENTITY içinde 1 unique bulunur. `DataModelOwner` yalnız ID değeridir; ResponsibleParty’ye otomatik referans değildir. Tozer Appendix B’nin 17 entity’sinin tamamı uygulanmamıştır; IDENTIFIER ve FOREIGN IDENTIFIER dahil seçilmeyen kavramlar ve RELATIONSHIP→FOREIGN IDENTIFIER zorunluluğu kapsam dışıdır.

## 5. MLDG-MM doğrudan ilişki envanteri

| Kaynak | Hedef | XSD hedef çokluğu | Kısıt |
|---|---|---|---|
| MLArtifact | MLContext | 1 | `ArtifactToContext` |
| MLExecution | MLContext | 1 | `ExecutionToContext` |
| MLEvent | MLArtifact | 1 | `EventToArtifact` |
| MLEvent | MLExecution | 1 | `EventToExecution` |
| MLArtifact | DMMMSnapshot | 0..1 | `BindingToSnapshot` |
| DatasetField | MLArtifact | 1 | `FieldToArtifact` |
| DatasetMapping | DatasetField | 1 | `MappingToTarget` |
| DatasetMapping | DatasetField | 0..1 | `MappingToSourceField` |
| DatasetMapping | DMMMSnapshot | 0..1 | `MappingToSnapshot` |
| DatasetMapping | MLExecution | 0..1 | `MappingToExecution` |
| AttributeUsage | DatasetField | 1 | `UsageToField` |
| AttributeUsage | MLExecution | 1 | `UsageToExecution` |
| AttributeUsage | MLEvent | 1 | `UsageToEvent` |
| QualityRule | QualityMetric | 1 | `RuleToMetric` |
| QualityRule | MLArtifact | 1 | `RuleToDataset` |
| QualityRule | DatasetField | 0..1 | `RuleToField` |
| QualityAssessment | QualityRule | 1 | `AssessmentToRule` |
| QualityAssessment | MLExecution | 1 | `AssessmentToExecution` |
| ResponsibilityAssignment | ResponsibleParty | 1 | `AssignmentToParty` |
| ResponsibilityAssignment | DMMMSnapshot | 0..1 | `AssignmentToSnapshot` |
| ResponsibilityAssignment | MLArtifact | 0..1 | `AssignmentToArtifact` |
| ResponsibilityAssignment | MLExecution | 0..1 | `AssignmentToExecution` |
| ResponsibilityAssignment | GovernancePolicy | 0..1 | `AssignmentToPolicy` |
| GovernancePolicy | MLArtifact | 1 | `PolicyToDataset` |
| GovernancePolicy | QualityRule | 1..* | `PolicyToRule` |
| PolicyDecision | GovernancePolicy | 1 | `DecisionToPolicy` |
| PolicyDecision | MLExecution | 1 | `DecisionToExecution` |
| PolicyDecision | MLArtifact | 1 | `DecisionToDataset` |
| PolicyDecision | ResponsibleParty | 1 | `DecisionToParty` |
| PolicyDecision | QualityAssessment | 0..* | `DecisionToAssessment` |
| MLArtifact | DMMM DataModel | 0..1 | Python: DatasetBinding.DataModelRef, selected snapshot |
| DatasetMapping | DMMM DataModelAttribute | 0..1 | Python: DMMMSource triple, selected snapshot |
| DMMMSnapshot | DMMMMetadata | 1 | xs:element ref=dmmm:DMMMMetadata (containment) |

Tüm `xs:keyref` denetimleri aynı XML kökü kapsamındadır. DMMM snapshot başına bağımsız DMMMMetadata kapsamı vardır. `DataModelRef` ve DMMMSource üçlü anahtarının ilgili snapshot’ta çözülmesi Python’da yapılır. MLDG root için MLContext 1..*, diğer 14 üst düzey entity 0..*; DMMM root için AttributeType, Domain, Entity 1..*, diğer 4 üst düzey koleksiyon 0..*. ATTRIBUTE üst düzey kayıt değildir.

## 6. XSD çoklukları ile koşullu iş kuralları

| İlişki / alan | XSD | Semantik profil (uygulanan) |
|---|---|---|
| Artifact → Snapshot/Model (DatasetBinding) | 0..1 | DATASET: tam 1; diğer artifact türlerinde 0 (BR-01) |
| Artifact → DatasetField | 0..* ters uç | DATASET: 1..*, diğer türlerde 0 (BR-01/06) |
| Artifact üretici OUTPUT event | 0..* ters uç | EXTERNAL: 0; LOCAL: tam 1 (BR-01) |
| Execution → Event | 0..* ters uç | PLANNED: 0; COMPLETED eğitimde dataset INPUT ve trained-model OUTPUT (BR-02/03) |
| MLEvent.UsageCoverage | 0..1 | Dataset INPUT için 1; diğer event türleri 0 (BR-03) |
| DatasetMapping kaynak | DMMMSource xor SourceFieldRef | Seçilen kaynak geçerli; dataset kaynağında ExecutionRef zorunlu, input/output uyumlu (BR-07) |
| DatasetField.Precision / Scale | 0..1 ayrı | DECIMAL için ikisi de 1 ve Precision>=Scale; diğer tiplerde yok (BR-06) |
| AttributeUsage beklenen tip çifti | 0..1 ayrı | İkisi birlikte bulunur veya ikisi yok; INPUT event ile field/execution uyumu (BR-08) |
| QualityRule.FieldRef | 0..1 | Desteklenen iki field-level metotta 1 ve aynı dataset (BR-10) |
| QualityAssessment.MeasuredValue | 0..1 | Payda 0: yok, NOT_EVALUABLE; aksi halde doğru yuvarlanmış oran ve kesin PASS/FAIL (BR-11) |
| ResponsibilityAssignment hedefi | 4 alternatiften tam 1 | Rol-hedef matrisi ve geçerlilik zamanı (BR-13) |
| Dataset → ResponsibilityAssignment | 0..* ters uç | CreatedAt anında en az bir OWNER veya STEWARD (BR-13) |
| Training → ResponsibilityAssignment | 0..* ters uç | PLANNED dışındaki eğitimlerde başlangıç anında etkin OPERATOR (BR-13) |
| GovernancePolicy.RuleRef | 1..* | Tekrar yok, aynı dataset; ALL_RULES_PASS (BR-14) |
| PolicyDecision.AssessmentRef | 0..* | APPROVED için her kuralın en güncel uygun PASS kanıtı; REJECTED eksik kanıt içerebilir (BR-15) |
| Training → PolicyDecision | 0..* ters uç | Aktif politika varsa başlama öncesi en güncel geçerli onay; güncel kanıt zorunlu (BR-15) |
| Snapshot.CreatedAt / Dataset.CreatedAt | xs:dateTime | Snapshot zamanı <= dataset zamanı (RC1-LC-01) |

Diğer koşullar: XSD dışındaki zaman dilimi ve interval kontrolleri, açıklama doluluğu, SHA-256 snapshot digest, türler arası ID benzersizliği, döngü denetimi, kesin kalite oranı, yetki ve güncel kanıt kuralları Python’da kalır. XSD’nin 0..1 veya 0..* çokluğu semantik profilin daha sıkı kuralını tek başına temsil etmez.

## 7. Tasarım dokümanı ile implementasyon arasındaki notlar

| Bulgu | Değerlendirme |
|---|---|
| 112 / 115 alan sayısı | Farklı sayım kapsamı; yapısal hata değil. |
| PolicyExecutionTypeEnum | Tasarımda ilk kapsam MODEL_TRAINING olarak belirtilmiş; XSD bunun için ayrı, tek değerli enum kullanıyor. Uyumlu netleştirme. |
| BR-13 operator şartı | Aşama 4 metni tamamlanmış eğitim derken gerçek RC2 kodu tüm PLANNED dışındaki eğitimlere (RUNNING, COMPLETED, FAILED) uygulanıyor. Daha sıkı mevcut implementasyon korunuyor; UML doğrulama ekinde güncel şart açıkça kaydedildi. |
| Snapshot zaman kuralı | RC1’de eklenen yerel şart, Aşama 4’ün tarihsel tasarım belgesine sonradan gelen karar. |
| DMMM açıklama ve normalizasyon bakımı | Aşama 4’te açık iş olarak yazılmış; RC1 ortak xml_common.py ile tamamlandı. |
| Eski overview | 8 DMMM entity tek kutuda gösteriliyordu; yeni integrated UML 23 sınıfı tek tek gösteriyor. |
| DMMM owner / ResponsibleParty | DMMM owner ID’si ile taraf kaydı otomatik eşleştirilmez. İsim benzerliği yetki kanıtı değildir. |

Aşama 4’ün tarihsel dosyası değiştirilmedi; bu belge güncel yorum için ek niteliğindedir. XSD ve XML dosyaları değiştirilmedi.

## 8. Enum envanteri (gerçek XSD)

| Tip | Değerler |
|---|---|
| ArtifactKindEnum | DATASET, TRAINED_MODEL, EVALUATION_RESULT |
| ArtifactOriginEnum | EXTERNAL, LOCAL |
| LifecycleStatusEnum | ACTIVE, RETIRED |
| ExecutionTypeEnum | DATA_ACQUISITION, DATA_PREPARATION, DATA_VALIDATION, MODEL_TRAINING, MODEL_EVALUATION, MONITORING |
| ExecutionStatusEnum | PLANNED, RUNNING, COMPLETED, FAILED |
| ContextKindEnum | PROJECT, EXPERIMENT |
| DirectionEnum | INPUT, OUTPUT |
| RegistrationStatusEnum | REGISTERED, RETIRED |
| DatatypeSchemeEnum | MLDG_BASIC_V1 |
| DatatypeNameEnum | STRING, INTEGER, DECIMAL, FLOAT, BOOLEAN, DATE, DATETIME |
| TransformationKindEnum | DIRECT, CAST, DERIVED |
| UsageRoleEnum | FEATURE, LABEL, FILTER, OTHER |
| UsageCoverageEnum | COMPLETE, PARTIAL, UNKNOWN |
| QualityCharacteristicEnum | COMPLETENESS, DOMAIN_CONFORMANCE |
| MeasurementMethodEnum | NON_MISSING_RATIO_V1, DOMAIN_MATCH_RATIO_V1 |
| MeasurementUnitEnum | RATIO |
| OperatorEnum | GE, LE, EQ |
| AssessmentResultEnum | PASS, FAIL, NOT_EVALUABLE |
| PartyKindEnum | PERSON, TEAM, ORGANIZATION |
| RoleEnum | OWNER, STEWARD, OPERATOR, APPROVER |
| DecisionModeEnum | ALL_RULES_PASS |
| DecisionEnum | APPROVED, REJECTED |
| PolicyExecutionTypeEnum | MODEL_TRAINING (local restricted subset) |

## 9. Regresyon ve dosya bütünlüğü

RC2 temiz ZIP bağımsız klasöre çıkarılarak `python tests/run_all.py` çalıştırıldı: ana XML PASS, 276 domain + 43 impact + 3 import + 15 DMMM + 23 hardening = 360/360. Bunlar mevcut testlerdir; UML karşılaştırmaları yeni 360 test iddiası değildir. Testlerin bazı kapsamları örtüşür.

| Dosya | SHA-256 (RC2 ile aynı) |
|---|---|
| `DMMM_Core.xsd` | `3105fc48ef3f1aa894db8e33eee3c2b64a3b2d6de487a4a4df4a4f0a4c6e4534` |
| `MLDG_MM.xsd` | `6535424998da7c7b5b5c647f58d3f72efb4520adf8fc185ecd1a2ad92ac2464d` |
| `MLDG_MM_Example.xml` | `2ae43efdde341f89a4b1b5fc8d2890d595e4408bf2f1b698edebf52a4cab23bc` |

## 10. Kapsam sınırları ve sonraki adım

Bu inceleme mevcut 23 entity, XSD ve RC1 Python kurallarının görsel/teknik karşılaştırmasıdır; Tozer’ın tüm modelinin veya ISO/TSE normatif metinlerinin tam uyumluluğuna ilişkin bir sertifika değildir. Gerçek CSV kalite ölçümü ve ML pipeline yürütülmesi yoktur. İlişkilerin görsel gösterimi özellikle yoğun domain/integrated SVG’lerde yakınlaştırma gerektirir. Kod çalıştırması ve karşılaştırma belirtilen RC2 paketi ile sınırlıdır; kullanıcının son yerel dosyalarına doğrudan erişim yoktur.

Sonraki aşama: başlangıçtaki 21 gereksinim için Requirements Traceability Matrix; ardından v1.0 final release ve final raporu/sunum.

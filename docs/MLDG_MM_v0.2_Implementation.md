# MLDG-MM v0.2 — Implementation

**Aşama:** 5.2 — DMMM Integration & Dependency Management  
**Referans:** `MLDG_MM_Metamodel_Design.md`, E01–E08, BR-01–08, ADR-07, §6–7.  
**Temel sürüm:** MLDG-MM v0.1, DMMM Core v0.4.1.  
**Durum:** Çalışır XSD 1.0, örnek XML, Python semantik doğrulayıcı ve regresyon testleri. ISO normatif uygunluk belgesi değildir.

## 1. Sürüm farkı

v0.1'de DMMM sadece `IdentifierType` için import ediliyordu. v0.2'de aynı import üzerinden `dmmm:DMMMMetadata` global elementi de kullanılır. DMMM çekirdeğinde hiçbir değişiklik yapılmamıştır. Domain sayısı 4 → 8; final hedef 15 (toplam DMMM dahil 23). Şu an 8+8=16 kavramsal entity uygulanmıştır. DatasetBinding ve DMMMSource yardımcı değer tipleridir; bağımsız entity sayılmaz.

| Entity | Kimlik | Görevi |
|---|---|---|
| DMMMSnapshot | SnapshotIdentifier | DMMM metadata sürümünü ve bütünlük bilgisini tutar |
| DatasetField | FieldIdentifier | Bir dataset sürümündeki somut alan temsili |
| DatasetMapping | MappingIdentifier | Alanın kaynak DMMM niteliğini veya kaynak dataset alanını gösterir |
| AttributeUsage | UsageIdentifier | Alanın belirli INPUT olayında gerçekleşmiş kullanım beyanı |

### E05 — DMMMSnapshot

Sırasıyla SnapshotIdentifier, LogicalSnapshotSeriesIdentifier, Version, CreatedAt, SchemaVersion, SHA256, RegistrationStatus ve tam bir `dmmm:DMMMMetadata` öğesi. Seri ve sürüm bileşimi unique. Aynı CUSTOMER kimliği farklı snapshot'larda bulunabilir. Her imported DMMM root kendi XSD key/keyref kapsamını korur. Her snapshot bağımsız semantik kontrolden geçer. SHA256, gömülü DMMM root'un Exclusive C14N 1.0 (comments hariç) canonical byte dizisinden hesaplanır. XML içeriği biçimlendirilirken whitespace/prefix değişebilir; hash semantik eşdeğerlik ya da kimlik doğrulama kanıtı değildir. Önceden güvenilen digest ile karşılaştırma olmadan saldırganın belgeyle birlikte hash'i de değiştirmesi tespit edilemez.

### E06 — DatasetField

FieldIdentifier, DatasetArtifactRef, FieldName, LogicalFieldIdentifier, DatatypeScheme, DatatypeName, opsiyonel Precision/Scale/Length/Unit ve Nullable. DatatypeScheme=MLDG_BASIC_V1. Tipler STRING, INTEGER, DECIMAL, FLOAT, BOOLEAN, DATE, DATETIME. Her field bir DATASET'e ait; fiziksel isim ve logical field ID dataset içinde unique. DECIMAL precision/scale gerektirir, precision>=scale; diğer tiplerde bu alanlar yoktur; Length sadece STRING. Nullable, gerçek verinin gözlemlendiği anlamına gelmez.

### E07 — DatasetMapping

MappingIdentifier, TargetFieldRef, `xs:choice` ile DMMMSource veya SourceFieldRef, TransformationKind, opsiyonel TransformationDescription ve ExecutionRef. DMMMSource = SnapshotRef + DataModelIdentifier + EntityIdentifier + AttributeIdentifier. DMMM kaynak seçimi hedef dataset binding'iyle eşleşir. Üçlü membership sadece ilgili snapshot içinde aranır; global attribute ve domain bağlantısı doğrulanır. DatasetField kaynaklı mapping için kaynak ve hedef farklı dataset kayıtları olmalı ve aynı context'te bulunmalı; execution kaynak INPUT ve hedef OUTPUT olayına sahip olmalı. CAST/DERIVED açıklaması zorunlu. DMMM kaynaklı mapping'de opsiyonel execution verilirse hedef dataset'i üreten OUTPUT olayını aramak ek yerel tutarlılık kararıdır. Aynı kaynak/hedef/execution üçlüsü tekrarlanamaz. Field grafiği döngüsüz olmalı; execution grafiği kuralı bazı döngüleri daha erken reddeder.

### E08 — AttributeUsage

UsageIdentifier, FieldRef, ExecutionRef, InputEventRef, UsageRole, opsiyonel ExpectedDatatypeScheme/ExpectedDatatypeName. Field, event ve execution uyumlu olmalıdır. Expected type çift olarak bulunur; farklı tip otomatik ret değildir (cast mümkün). UsageTuple (InputEventRef,FieldRef,UsageRole) unique. DATASET INPUT event için UsageCoverage zorunlu: COMPLETE, PARTIAL veya UNKNOWN. COMPLETE, kayıtların tam olduğu beyanına dayanır; eksik kullanım kaydı bu durumda doğrudan kullanım yok demektir. PARTIAL/UNKNOWN halinde yokluk bilinmezliktir. Pipeline kanıtı olmadan beyanın doğruluğu ispatlanmaz.

## 2. Mevcut entity değişiklikleri

MLArtifact sonuna opsiyonel yapısal DatasetBinding (SnapshotRef + DataModelRef) eklendi. Python, DATASET için tam bir binding ve en az bir field; diğer artifact türlerinde binding/field olmaması koşullarını uygular. v0.1 XML'i olduğu gibi v0.2 semantik kurallarını karşılamaz; v0.2 örnek XML ile güncellenmelidir. MLEvent'te önceden opsiyonel olarak bulunan UsageCoverage, dataset INPUT için artık semantik olarak zorunludur. MLContext, MLExecution ve önceki kurallar korunur.

## 3. XSD entegrasyonu

```xml
<xs:import namespace="https://example.org/dmmm" schemaLocation="DMMM_Core.xsd"/>
<!-- DMMMSnapshotType sequence içinde -->
<xs:element ref="dmmm:DMMMMetadata"/>
```

Root sırası: MLContext, DMMMSnapshot, MLArtifact, MLExecution, MLEvent, DatasetField, DatasetMapping, AttributeUsage. Snapshot ve yeni kayıt grupları `0..*`; koşullu zorunluluklar Python ile. Root domain key'leri: 8; unique: 6; keyref: 13. Bunlar imported core'un kendi kısıtlarına ek domain kısıtlarıdır.

| Yeni keyref | Hedef |
|---|---|
| BindingToSnapshot | SnapshotKey |
| FieldToArtifact | ArtifactKey |
| MappingToTarget / MappingToSourceField | FieldKey |
| MappingToSnapshot | SnapshotKey |
| MappingToExecution | ExecutionKey |
| UsageToField | FieldKey |
| UsageToExecution | ExecutionKey |
| UsageToEvent | EventKey |

XSD, kaynak türü choice, ID varlığı ve unique kuralları denetler. Python, snapshot'a özel DMMM üyeliklerini ve domain semantiğini denetler. `core_snapshot_checks` orijinal DMMM semantic_checks'in üç kuralını (DataModelAttribute, value-check, kardinalite) xs:token whitespace normalizasyonuyla tek snapshot kapsamında uygular. Orijinal `tests/validate.py` dosyasına dokunulmamıştır; boş DMMM açıklaması gibi önceki bakım maddeleri halen açıktır.

## 4. Örnek senaryo

İki snapshot S1/S2, her biri kendi DMMM kayıtlarını içerir. Orijinal örnekten türetilen snapshot'ta customer_id için bağlamsal üyelik eklenmiş ve ID_DOMAIN açıklaması metinsel kimliğe göre netleştirilmiştir; orijinal örnek dosyalar değiştirilmemiştir. S2'de CUSTOMER açıklaması örnek olarak netleştirilmiştir. İki dataset sürümü DS_V1 ve DS_V2, aynı logical artifact ailesindedir. DS_V1.total_spending DECIMAL(12,2), DS_V2.total_spending STRING; DMMM mantıksal para tanımı korunur. F_SPEND_V1/F_SPEND_V2 aynı logical field ID'ye sahiptir. TRAIN_001, DS_V1'i kullanır ve MODEL_V1'i üretir. USE_SPEND_001, total_spending için FEATURE kullanımını kaydeder; customer_id veri kümesindedir ancak COMPLETE event kapsamında kullanımı kayıtlı değildir. DS_V2 ile henüz eğitim yapılmamıştır. Örnekler sentetiktir.

```mermaid
flowchart LR
  S1[DMMMSnapshot S1] --> DMA[DATA MODEL ATTRIBUTE: CUSTOMER.total_spending]
  DMA --> MAP[DatasetMapping]
  MAP --> F[DatasetField F_SPEND_V1]
  F --> U[AttributeUsage FEATURE]
  U --> T[MLExecution TRAIN_001]
  T --> O[MLEvent OUTPUT]
  O --> M[MLArtifact MODEL_V1]
  S2[DMMMSnapshot S2] --> F2[DatasetField F_SPEND_V2: STRING]
```

Bu akış kavramsal izlenebilirlik gösterimidir, UML çokluklarının yerine geçmez. Kalite değerlendirmesi, governance ve otomatik impact analysis henüz yoktur.

## 5. Test sadeleştirmesi

`tests/run_tests.py` ana XML'den `deepcopy` ile senaryolar üretir; `TemporaryDirectory` içinde yazıp XSD/Python'a gönderir; context manager çıkışında temizler. v0.1 senaryoları korunur ve v0.2 kurallarına uygun temel örneğe uyarlanır. Üç regresyon senaryosunda yeni referansların etkisi temizlenmiştir: input silme, event ID çakışması, cycle. Doğrulama katmanı (OK/XSD/SEMANTIC/XML) beklenenle karşılaştırılır. Örneğin event silme testinde AttributeUsage da kaldırılır ki önceki eğitim girdisi kuralı gerçekten sınansın. Kalıcı fixture klasörü üretilmez. İsteğe bağlı `--keep-failures` beklenmedik normal test sonuçlarının XML'lerini kaydeder. TXT/JSON raporları test kanıtı olarak kalır. Eski v0.1 fixture klasörü kullanıcı tarafından yedeklenip kaldırılabilir; DMMM Invalid_*.xml dosyaları korunur.

## 6. Gerçekleştirilen testler

| Grup | Geçerli | XSD negatif | Semantik negatif | XML negatif | Toplam |
|---|---:|---:|---:|---:|---:|
| v0.1 regresyon | 8 | 17 | 21 | 1 | 47 |
| v0.2 | 7 | 21 | 30 | 0 | 58 |
| Toplam | 15 | 38 | 51 | 1 | 105 |

105/105 test beklenen katmanda PASS; 3/3 ek core/import kontrolü PASS. `tests/mldg_test_results.txt` ve `.json` tam sonuçları içerir. Geçerli çoklu kaynak mapping ve aynı DMMM kimlikli iki snapshot kabul edildi; yanlış snapshot, eksik source membership, hash değişikliği, bozuk iç DMMM referansı, yanlış input field, decimal precision/scale ve eksik coverage reddedildi. Eski DMMM negatif test dosyaları sağlanmadığından bunların tam yeniden yürütümü yapılmadı. Core dosyası byte düzeyinde eşit. Testler örneklenmiş senaryoları kapsar, bütün olası girişleri kanıtlamaz.

## 7. Proje klasörüne entegrasyon

Kökte MLDG_MM.xsd, MLDG_MM_Example.xml, MLDG_MM_README.md değiştir; requirements dosyası aynı. docs/ altına bu dokümanı ekle. tests/ altında validate_mldg.py, run_tests.py, mldg_test_results.txt, mldg_test_results.json değiştir; check_core_import.py aynı, core_import_checks.txt yeniden üretilebilir. Eski DMMM dosyalarını, testlerini ve önceki dokümanları koru. Eski tests/fixtures klasörü yeni runner için gerekli değil. Paket tek başına domain testlerini ve iki DMMM örneğini doğrular.

## 8. Kaynak ve sınırlılıklar

Tasarım dayanağı önceki aşamaların kaynak analizidir: Guy Tozer (1999) Appendix B, ISO/IEC 11179-31/-33 (https://www.iso.org/standard/78925.html ve https://www.iso.org/standard/81725.html), W3C PROV-DM (https://www.w3.org/TR/prov-dm/), OpenLineage column lineage (https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/), W3C XSD 1.0 (https://www.w3.org/TR/xmlschema-1/), W3C Exclusive C14N (https://www.w3.org/TR/xml-exc-c14n/). Tam ISO normatif metinleri ve TSE teyitleri açık. Yeni dış standart araştırması yapılmadı; önceki tasarım sözleşmesi implementasyon kaynağıdır. Bütün örnekler sentetiktir. Mapping ve usage kayıtları pipeline kanıtı değildir. Hash, harici güvenilir geçmiş kaydı olmadan değişmezlik garantisi vermez. v0.3'te yaşam döngüsü/provenance kuralları genişletilecek ve regresyon kapsamı gözden geçirilecektir. v0.4 kalite, v0.5 governance, v0.6 impact analizi.

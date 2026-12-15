# MLDG-MM v0.4 — Data Quality Management

**Aşama 5.4 | 14 Aralık 2026 | Tasarım dayanağı:** `MLDG_MM_Metamodel_Design.md` E09–E11, BR-09–11, §6 ve §8; `Standards_Analysis.md` DQ-01–04. Bu belge uygulama ve test raporudur. ISO tam normatif uygunluk belgesi değildir.

## 1. Kapsam ve önceki sürüm

v0.3 paketi temel alındı. DMMM Core v0.4.1 byte düzeyinde korundu; eski domain entity tanımları, import ve semantik kurallar değişmedi. 8 mevcut domain entity'ye 3 yeni entity eklendi: 11 domain + 8 DMMM = 19/23 hedef kavram. v0.3 ana örneği v0.4 ile doğrulanabiliyor; kalite modülü root altında 0..* olduğu için eski belgeler zorunlu kalite kaydı gerektirmiyor. Yeni örneğin her iki snapshot canonical hash'i önceki sürümle aynı. Yeni örnek sentetik metadata'dır; CSV okunmadı, gerçek ML eğitimi ve kalite ölçümü gerçekleştirilmedi.

## 2. Entity veri sözlüğü

ID/REF: import edilen `dmmm:IdentifierType`. Text: `ml:NonEmptyText`. Zorunlu alanlar aksi belirtilmedikçe 1. `Description` xs:string + Python boş olmama. Aşağıdaki tip adları XSD'de tanımlıdır.

| Entity | Alan | Tip | Çokluk |
|---|---|---|---|
| QualityMetric | MetricIdentifier | ID | 1 |
| | Name | Text | 1 |
| | QualityCharacteristic | QualityCharacteristicEnum | 1 |
| | MeasurementMethod | MeasurementMethodEnum | 1 |
| | Unit | MeasurementUnitEnum | 1 |
| | MethodVersion | xs:positiveInteger | 1 |
| | Description | xs:string | 1 |
| QualityRule | RuleIdentifier | ID | 1 |
| | MetricRef | REF | 1 |
| | DatasetRef | REF | 1 |
| | FieldRef | REF | 0..1 (mevcut iki metot için Python ile zorunlu) |
| | Operator | OperatorEnum | 1 |
| | Threshold | Ratio | 1 |
| | Description | xs:string | 1 |
| QualityAssessment | AssessmentIdentifier | ID | 1 |
| | RuleRef | REF | 1 |
| | ExecutionRef | REF | 1 |
| | AssessedAt | xs:dateTime | 1 |
| | Numerator | xs:nonNegativeInteger | 1 |
| | Denominator | xs:nonNegativeInteger | 1 |
| | MeasuredValue | MeasuredRatio | 0..1 |
| | Result | AssessmentResultEnum | 1 |
| | EvidenceRef | xs:anyURI | 0..1 |

### E09 — QualityMetric

Yeniden kullanılabilir ölçüm tanımı. COMPLETENESS + NON_MISSING_RATIO_V1: null/boş olmayan değerlerin beklenen satır sayısına oranı; örnek CSV politikasında whitespace-only değer de eksik sayılacak. DOMAIN_CONFORMANCE + DOMAIN_MATCH_RATIO_V1: belirli yerel domain koşuluna uyan değer sayısının beklenen satır sayısına oranı. Örnek `total_spending` kontrolü: sonlu, Decimal olarak ayrıştırılabilen, >=0. Null/eksik uygun sayılmaz. İkinci characteristic yerel kavramdır; ISO'nun birebir kalite başlığı değildir. Unit=RATIO, MethodVersion=1. Bu sürüm sayımları doğrular, gerçek satır değerlerini ölçmez.

### E10 — QualityRule

Bir metric, bir DATASET artifact sürümü ve mevcut metotlarda bir DatasetField hedefi; GE, LE, EQ ve [0,1] eşiği. FieldRef XSD'de gelecekte dataset düzeyi ölçümler için opsiyonel; Python mevcut metotlarda zorunlu tutar. Alan hedef dataset sürümüne ait olmalı. Eşik veya dataset sürümü değiştiğinde yeni kural kimliği kullanılmalı; tek belge doğrulaması geçmiş harici dosyalara karşı değişmezliği garanti etmez.

### E11 — QualityAssessment

Bir rule'un belirli tamamlanmış DATA_VALIDATION execution içindeki ölçümü. Rule hedef dataset INPUT olmalı, ölçüm anı başlangıç/bitiş aralığında ve bilinen veri edinme/üretim/kullanım zamanlarından önce olmamalı. Aynı rule/UTC ölçüm anı benzersiz. Farklı zamanlarda tekrar ölçüm mümkündür. EvidenceRef boş olmayan opsiyonel URI; URI dereference edilmez ve kaynak kanıtı doğrulanmaz. FAIL doğru kaydedilirse geçerli metadata'dır. NOT_EVALUABLE yalnız sıfır payda ve sıfır pay, MeasuredValue yokken geçerli.

## 3. UML ve DMMM bağlantısı

```mermaid
classDiagram
    QualityMetric "1" -- "0..*" QualityRule : defines measurement
    MLArtifact "1" -- "0..*" QualityRule : dataset target
    DatasetField "0..1" -- "0..*" QualityRule : field target
    QualityRule "1" -- "0..*" QualityAssessment : evaluated by
    MLExecution "1" -- "0..*" QualityAssessment : validation run
    MLArtifact "1" -- "0..*" DatasetField : contains
    DatasetField "1" -- "0..*" DatasetMapping : target
    DMMMSnapshot "0..1" -- "0..*" DatasetMapping : DMMM source
```

Mevcut iki metotta DatasetField hedefi semantik olarak tam bir. DatasetMapping kaynak seçimi DMMMSource veya SourceFieldRef. QualityRule DMMM tanımına dolaylı erişir: FieldRef → DatasetField → DatasetMapping/DatasetBinding → snapshot ve DMMM DataModelAttribute. UML overview önceki tasarımın tamamını zaten içeriyor; ayrı PNG üretilmedi.

## 4. XSD implementasyonu

`MLDG_MM.xsd` version=0.4, namespace'ler ve xs:import aynı. Yeni simpleType'lar: QualityCharacteristicEnum, MeasurementMethodEnum, MeasurementUnitEnum, OperatorEnum, AssessmentResultEnum, Ratio (xs:decimal minInclusive 0/maxInclusive 1), MeasuredRatio (Ratio fractionDigits=6). Üç complexType ve root sıra sonunda üç opsiyonel tekrarlanabilir entity. Yeni 3 key, 1 unique, 5 keyref:

| Kısıt | Hedef |
|---|---|
| MetricKey | QualityMetric.MetricIdentifier |
| RuleKey | QualityRule.RuleIdentifier |
| AssessmentKey | QualityAssessment.AssessmentIdentifier |
| AssessmentRuleTime (unique) | RuleRef + AssessedAt |
| RuleToMetric | MetricKey |
| RuleToDataset | ArtifactKey |
| RuleToField | FieldKey |
| AssessmentToRule | RuleKey |
| AssessmentToExecution | ExecutionKey |

Toplam domain kısıtları: 11 xs:key, 7 xs:unique, 18 xs:keyref. DMMM kısıtları ayrı ve korunur.

## 5. Python semantik kuralları

`quality_checks(doc)` önceki semantic_checks, dependency_checks, lifecycle_checks sonrasında çalışır. BR-09: metric tanımı boş olamaz, characteristic/method/version uyumu. BR-10: rule açıklaması, hedef dataset türü, alanın hedef sürümde bulunması. BR-11: tamamlanmış validation, girdi bağlantısı, UTC zamanları ve benzersizlik, sayımlar, evidence URI, ölçüm ve sonuç. Global domain ID tekrarı ID kuralıyla denetlenir. XSD geçmeden semantik kontrol çağrılmaz.

Oran = n/d, 0<=n<=d. `Fraction` ile kesin karşılaştırma; gösterim için ROUND_HALF_UP altı ondalık:

```python
exact = Fraction(n, d)
rounded = Fraction((2*n*1_000_000+d)//(2*d), 1_000_000)
threshold = Fraction(val(rule, 'Threshold'))
```

GE/LE/EQ sonucu exact ve threshold ile belirlenir, rounded ile değil. 9.899.999/10.000.000 = 0.9899999; altı basamaklı gösterim 0.990000 olsa bile GE 0.99 için FAIL. 0/0: NOT_EVALUABLE, MeasuredValue bulunmaz. 0/1000: ölçüm 0, eşik 0.99 için FAIL. Float veya sabit Decimal context hassasiyetine bağlı karar yok.

## 6. Ana XML örneği

38 önceki üst düzey kayıt korunarak 3 validation execution + 3 input event + 2 metric + 6 rule + 6 assessment eklenmiştir (toplam 58 üst düzey kayıt, gömülü DMMM alt kayıtları hariç). Her dataset sürümü için ayrı kurallar, aynı metric'ler yeniden kullanılır. Ölçüm sayıları sentetik.

| Dataset | Validation | Completeness | Domain conformance | Eşik (GE) |
|---|---|---|---|---|
| DS_V1 | VALIDATE_001 | 1000/1000 PASS | 1000/1000 PASS | 0.99 |
| DS_V2 | VALIDATE_002 | 980/1000 FAIL | 970/1000 FAIL | 0.99 |
| DS_PREP_V1 | VALIDATE_003 | 997/1000 PASS | 995/1000 PASS | 0.99 |

DS_V2 hazırlık girdisidir; TRAIN_002, DS_PREP_V1 ile gerçekleşmiştir. Eski eğitim kayıtları değişmemiştir. Kalite başarısızlığını kaydetmek otomatik eğitim engelleme anlamına gelmez. v0.5 policy ve decision kuralları eklenecek.

## 7. Test planı ve gerçekleşen sonuçlar

Python 3.13.5, lxml 6.1.1. 135 eski senaryo yeni şema/doğrulayıcı üzerinde (ilgili sürüm kapsamı ana örnekten kopyalanıp daraltılarak) yeniden çalıştırıldı. 64 yeni test: 14 geçerli örnek, 22 XSD negatif, 28 semantik negatif. Toplam 199/199 domain testi geçti: 41 geçerli, 60 XSD negatif, 97 semantik negatif, 1 XML güvenlik. Ek 3/3 DMMM/import kontrolü geçti. Eski v0.3 XML ayrıca v0.4 ile doğrulandı. DMMM XSD ve snapshot hash karşılaştırmaları eşit. Eski DMMM'nin 13 negatif dosyası burada yok; kullanıcının yerel 15 testi ayrıca çalıştırılmalı.

| Gereksinim | Test kanıtı |
|---|---|
| DQ-01 | Bilinmeyen characteristic/method, yanlış kombinasyon/version reddi |
| DQ-02 | Negatif ve 1 üstü eşik, yanlış hedef sürümü/eksik alan reddi |
| DQ-03 | PASS/FAIL doğruluğu, sıfır payda, kesin yuvarlama, GE/LE/EQ, büyük sayım, yanlış ölçüm reddi |
| DQ-04 | Tamamlanmış validation ve dataset INPUT, UTC zaman benzersizliği, tekrarlı ölçüm, ayrı dataset sürümleri |

Negatif semantik testler ilgili BR veya ID/TIME kodunu bekler; test raporları TXT ve JSON. Geçici XML üretimi korunmuştur; fixtures klasörü yok. `--keep-failures` sadece beklenmedik sonuçları saklar. Testler gerçek kaynak veri kalitesini, ISO tam uyumunu veya bütün olası metadata belgelerini kanıtlamaz.

## 8. Kurulum ve geçiş

Mevcut DMMM_Core klasöründe v0.3 yedeği/commit al. Kökte MLDG_MM.xsd, MLDG_MM_Example.xml, MLDG_MM_README.md dosyalarını değiştir. docs altında yalnız bu yeni belgeyi ekle. tests altında validate_mldg.py, run_tests.py, mldg_test_results.txt ve .json değiştir. check_core_import.py, requirements-mldg.txt, UML overview ve DMMM dosyaları aynı kalır. Eski Invalid_*.xml ve validate.py korunsun; fixtures geri eklenmesin. Bağımsız ZIP eski 13 negatif DMMM dosyasını içermez.

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/check_core_import.py
# Yerel orijinal DMMM_Core projesinde:
python tests/validate.py
```

## 9. Kaynak ve sınırlılıklar

- ISO/IEC 5259-2:2024, Data quality measures: https://www.iso.org/standard/81860.html
- ISO/IEC 5259-3:2024, Data quality management: https://www.iso.org/standard/81092.html
- ISO/IEC 5259-4:2024, Data quality process framework: https://www.iso.org/standard/81093.html
- Önceki proje dokümanları: Standards_Analysis.md, DMMM_Standards_Alignment.md, MLDG_MM_Entity_Selection.md, MLDG_MM_Metamodel_Design.md.
- W3C XSD 1.0: https://www.w3.org/TR/xmlschema-1/ ve https://www.w3.org/TR/xmlschema-2/.

Bu implementasyon önceki standart analizine dayanır; tam normatif ISO metinleri, Annex B UML ve bazı TSE baskı teyitleri açık kalır. CSV'den ölçüm üretme Aşama 6 kapsamında planlıdır. Metadata oranı kontrolü kaynak verinin fiilen doğru ölçüldüğünü ispatlamaz. Yerel örnek domain ölçümü tüm DMMM DOMAIN kurallarını genel amaçlı çalıştırmaz. DMMM bakım işleri açık. Sıradaki v0.5: ResponsibleParty, ResponsibilityAssignment, GovernancePolicy, PolicyDecision; kalite değerlendirmelerini karar kanıtı olarak kullanma.

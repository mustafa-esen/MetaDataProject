# MLDG-MM v0.5 — Data Governance Management

**Aşama:** 5.5 — 15.12.2026  
**Girdi:** v0.4 paketi, `MLDG_MM_Metamodel_Design.md` §4 E12–E15, §6 ve §9; Aşama 1/2/3 analizleri.  
**Durum:** E01–E15 domain XSD ve semantik doğrulama implementasyonu tamamlandı. DMMM'nin sekiz entity'si korunuyor. 276/276 domain testi, 3/3 ek DMMM/import kontrolü başarılı. Aşama 6 ve final doğrulaması henüz tamamlanmadı.

## 1. Amaç ve kapsam

v0.4 kalite ölçümü ve değerlendirmesi kayıtlarını sağladı. v0.5 sorumlu taraflar, yetki atamaları, sürümlü politikalar ve karar geçmişini ekler. Gerçek kimlik doğrulama/erişim denetimi, çalışan ML pipeline'ını durdurma, ISO sertifikasyonu veya gerçek veri kalitesi ölçümü iddiası yoktur. Kurallar sentetik metadata'nın tutarlılığını doğrular. ISO/IEC 38505, ISO/IEC 5259-5, PROV ve Tozer Appendix D tasarım girdileridir; yerel entity ve enum adları bunların birebir normatif sınıfları değildir.

## 2. Yeni entity'ler ve XSD veri sözlüğü

`ID` = `dmmm:IdentifierType` (import); `REF` = aynı tip + hedef keyref; `Text` = `ml:NonEmptyText`; `Description` = `xs:string` + gerekli yerlerde boş olmama; `Time` = `xs:dateTime` + UTC normalizasyonu/timezone denetimi; `Version` = `xs:positiveInteger`. Alanlar aşağıdaki sırada serileştirilir.

| Entity | Alanlar (sıra ve çokluk) | İşlev |
|---|---|---|
| ResponsibleParty (E12) | PartyIdentifier:ID 1; PartyKind:Enum 1; Name:Text 1; Description:string 0..1 | Sorumlu taraf |
| ResponsibilityAssignment (E13) | AssignmentIdentifier:ID 1; PartyRef:REF 1; SnapshotRef/ArtifactRef/ExecutionRef/PolicyRef:choice REF 1; Role:Enum 1; ValidFrom:Time 1; ValidTo:Time 0..1 | Hedefe zaman sınırlı rol ataması |
| GovernancePolicy (E14) | PolicyIdentifier:ID 1; LogicalPolicyIdentifier:ID 1; Name:Text 1; Version:Version 1; DatasetRef:REF 1; ApplicableExecutionType:Enum 1; RuleRef:REF 1..*; DecisionMode:Enum 1; EffectiveFrom:Time 1; EffectiveTo:Time 0..1; Description:Description 1 | Dataset sürümü için kalite yönetişim politikası |
| PolicyDecision (E15) | DecisionIdentifier:ID 1; PolicyRef:REF 1; ExecutionRef:REF 1; DatasetRef:REF 1; DecidedByRef:REF 1; DecidedAt:Time 1; AssessmentRef:REF 0..*; Decision:Enum 1; Reason:Description 1 | Tarihsel onay/ret ve kanıtlar |

Enum: PartyKind=PERSON/TEAM/ORGANIZATION; Role=OWNER/STEWARD/OPERATOR/APPROVER; PolicyExecutionType=MODEL_TRAINING; DecisionMode=ALL_RULES_PASS; Decision=APPROVED/REJECTED. TargetKind ayrı alan değil; xs:choice dalından türetilir. PolicyExecutionTypeEnum teknik olarak daha dar bir enum; yeni entity değildir.

```mermaid
classDiagram
    ResponsibleParty "1" -- "0..*" ResponsibilityAssignment : party
    DMMMSnapshot "0..1" -- "0..*" ResponsibilityAssignment : target XOR
    MLArtifact "0..1" -- "0..*" ResponsibilityAssignment : target XOR
    MLExecution "0..1" -- "0..*" ResponsibilityAssignment : target XOR
    GovernancePolicy "0..1" -- "0..*" ResponsibilityAssignment : target XOR
    MLArtifact "1" -- "0..*" GovernancePolicy : dataset
    GovernancePolicy "0..*" -- "1..*" QualityRule : rules
    GovernancePolicy "1" -- "0..*" PolicyDecision : policy
    MLExecution "1" -- "0..*" PolicyDecision : execution
    MLArtifact "1" -- "0..*" PolicyDecision : dataset
    ResponsibleParty "1" -- "0..*" PolicyDecision : approver
    PolicyDecision "0..*" -- "0..*" QualityAssessment : evidence
```

DMMM DataModelOwner, Tozer'ın genel kavramı olarak değişmeden kalır. Aynı isimli/kimlikli ResponsibleParty bulunması kendiliğinden yetki oluşturmaz; atama gereklidir.

## 3. XSD implementasyonu

Root `ml:MLDGMetadata` sırasının sonuna dört entity eklendi (her biri 0..*). Global dört complexType ve beş simpleType eklendi. Yeni 4 key: PartyKey, AssignmentKey, PolicyKey, DecisionKey. Yeni unique: PolicyFamilyVersion (LogicalPolicyIdentifier, Version). Toplam domain 15 key, 8 unique, 30 keyref (DMMM içindeki kısıtlar hariç). Önceki 11 entity tanımı ve kısıtları korunur.

| Yeni keyref | Hedef |
|---|---|
| AssignmentToParty | PartyKey |
| AssignmentToSnapshot | SnapshotKey |
| AssignmentToArtifact | ArtifactKey |
| AssignmentToExecution | ExecutionKey |
| AssignmentToPolicy | PolicyKey |
| PolicyToDataset | ArtifactKey |
| PolicyToRule | RuleKey |
| DecisionToPolicy | PolicyKey |
| DecisionToExecution | ExecutionKey |
| DecisionToDataset | ArtifactKey |
| DecisionToParty | PartyKey |
| DecisionToAssessment | AssessmentKey |

Tekrarlı RuleRef ve AssessmentRef öğelerinde selector doğrudan referans öğesi, field `.`. XSD choice tam bir hedefi zorlar. Farklı türler arasındaki ID tekrarları, rol-hedef uyumu, zamansal koşullar ve tekrar eden referans listeleri Python ile denetlenir. DMMM_Core.xsd ve iki orijinal DMMM XML örneği byte düzeyinde değişmedi; önceki 58 üst düzey domain kaydının exclusive canonical XML karşılaştırması da eşit.

## 4. Python: governance_checks()

Fonksiyon, `semantic_checks → dependency_checks → lifecycle_checks → quality_checks` sonrasında çağrılır. Diğer doğrulama fonksiyonları korunur. Tasarım §9 gereği UTC instant karşılaştırmaları mevcut exact Fraction tabanlı `instant()` ile yapılır. Etkin aralık [başlangıç,bitiş), bitiş yoksa açık uçlu. Tarihsel yetki, günümüzdeki değil karar anındaki atamaya göre değerlendirilir.

### BR-12 — ResponsibleParty

Kimlikler bütün domain türlerinde benzersiz; varsa açıklama boş olamaz (yerel ek doğrulama). DMMM owner kodu ile otomatik yetki verilmez.

### BR-13 — ResponsibilityAssignment

- OWNER/STEWARD yalnız SnapshotRef/ArtifactRef; OPERATOR yalnız ExecutionRef; APPROVER yalnız PolicyRef.
- Bitiş başlangıçtan büyük; aynı taraf, hedef ve rol için örtüşen atamalar reddedilir. Farklı tarafların aynı hedefi paylaşması mümkündür.
- Her DATASET için CreatedAt anında etkin OWNER veya STEWARD aranır.
- §9'daki daha kapsamlı koşulu uygulayarak PLANNED dışındaki MODEL_TRAINING kayıtlarının tamamında başlangıçta etkin OPERATOR aranır (RUNNING/COMPLETED/FAILED). §4 BR-13'teki tamamlanmış eğitim şartını böylece kapsar.

### BR-14 — GovernancePolicy

- DatasetRef DATASET türüne ait; her RuleRef aynı dataset sürümüne ait; tekrar yok, en az bir kural.
- Politika geçerlilik aralığı doğru; aynı dataset ve işlem türünde etkin aralıklar örtüşemez. Ardışık aralıklar mümkündür; politika ailesi ve sürümü benzersiz.
- Politika ve karar kapsamı yalnız MODEL_TRAINING ve ALL_RULES_PASS. Açıklama zorunlu.

### BR-15 — PolicyDecision

- Politika, dataset, execution type ve context uyumlu; karar dataset'in oluşumundan önce olamaz. Gerçekleşmiş eğitimde kararın dataset'i gerçek INPUT olmalı, karar anı StartTime'dan kesinlikle önce olmalı. PLANNED işlemde INPUT aranmaz.
- Karar anında politika ve karar verenin ilgili politika üzerindeki APPROVER ataması etkin olmalı.
- Aynı policy/execution/dataset/UTC instant için iki karar bulunamaz. Kanıtlar tekrarsız olmalı.
- Her kural için AssessedAt <= karar anı ve validation EndTime <= karar anı koşullarını sağlayan en yeni assessment bulunur. Kanıt olarak yalnız bunlar kabul edilir. APPROVED tüm kurallar için tam kanıt ve PASS gerektirir. REJECTED eksik kanıtla veya tüm kurallar geçse bile insan kararıyla olabilir; gerekçe zorunludur.
- Gerçekleşmiş eğitim, her dataset INPUT için başlangıç anında etkin politika varsa o politika/execution/dataset üçlüsündeki son karar APPROVED olmalıdır. Başlangıç anındaki en yeni uygun kalite kanıtları karardaki kanıtlarla aynı ve PASS olmalıdır; yeni kanıt geldiğinde yeniden onay gerekir. Etkin politika yoksa otomatik onay şartı uygulanmaz; dataset sahipliği ve operator koşulu devam eder.
- Bu kurallar kayıt tutarlılığını doğrular, gerçek sistemde yetki denetimi veya eğitim engelleme yapmaz. Yetkinin kaynak kimliğiyle doğrulanması, politika geçmişinin değişmezliği ve ölçüm kanıtının haricen doğrulanması ayrı çalışma gerektirir.

## 5. Ana örnek senaryosu

Önceki 58 kayıt korunarak 1 PLANNED eğitim, 3 ResponsibleParty, 13 ResponsibilityAssignment, 3 GovernancePolicy, 3 PolicyDecision eklendi. Toplam 81 üst düzey kayıt (snapshot içi DMMM kayıtları bu sayıya dahil değil).

| Dataset | Kalite ölçümleri (eksiksizlik/domain) | Politika | Karar | Eğitim |
|---|---|---|---|---|
| DS_V1 | %100/%100 | POL_DS_V1 | DEC_001 APPROVED, 01.12 08:50 UTC | TRAIN_001 COMPLETED, 09:00 UTC |
| DS_V2 | %98/%97 | POL_DS_V2 | DEC_002 REJECTED, 02.12 08:39:30 UTC | TRAIN_RAW_003 PLANNED; event yok |
| DS_PREP_V1 | %99,7/%99,5 | POL_DS_PREP | DEC_003 APPROVED, 02.12 08:59:30 UTC | TRAIN_002 COMPLETED, 09:00 UTC |

DS_V2 hazırlama işlemine (PREP_002) girebilir çünkü yerel politika yalnız MODEL_TRAINING'i kapsıyor. Hazırlanmış DS_PREP_V1 ayrı dataset sürümü/ailesi ve kendi kalite değerlendirmelerine/politikasına sahiptir. Kalite sonuçları ve %99 eşik sentetiktir. Ret kararının doğru kaydedilmesi geçerli XML'dir; ret sonrası aynı hedefte etkin politika varken gerçekleşmiş eğitim kaydı semantik hatadır.

## 6. Test yöntemi ve sonuçları

Python 3.13.5, lxml 6.1.1. v0.4'ün 199 testi değişiklikten önce yeniden çalıştırıldı. v0.5'te önceki testlerin amaçları, mutasyonları, beklenen katman ve kural kodları korunur. Eski sürüm fixture'ları yeni governance yükümlülüklerini karşılamadığından `regression_governance()` her eski mutasyondan sonra yalnız gerekli sentetik OWNER/OPERATOR atamalarını ekler. Eski fixture'lara yeni politikalar veya kararlar eklenmez; governance testleri ayrı tam örnek üzerinde çalışır. Bu nedenle değiştirilmemiş v0.4 XML'inin v0.5 semantik doğrulamasından geçmesi beklenmez. v0.5 ana XML'iyle birlikte güncelleme gerekir.

| Grup | Başarı |
|---|---:|
| v0.1 regression | 47/47 |
| v0.2 regression | 58/58 |
| v0.3 regression | 30/30 |
| v0.4 regression | 64/64 |
| v0.5 | 77/77 |
| Toplam | 276/276 |

77 yeni test: 10 pozitif, 26 XSD negatif, 41 semantik negatif. Toplam dağılım: 51 pozitif, 86 XSD negatif, 138 semantik negatif, 1 XML güvenlik testi. Negatif semantik senaryolarda ilgili kural kodunun gerçekten tetiklenmesi de denetlenir. Örnek testler: doğru tarihsel ret, eksik kanıtla ret, etkin politika olmaması, sona ermiş yetkinin geçmiş kararı, bitiş sınırı, örtüşmeyen ardışık atamalar, yanlış hedef, eksik owner/operator, hatalı referans/enum, yinelenen policy version, örtüşen politika, yetkisiz approver, yanlış evidence, FAIL/NOT_EVALUABLE ile APPROVED, kalite işlemi tamamlanmadan karar, aynı UTC anda iki karar, son karar ret, yeni kalite kanıtı ile eski onayın geçersizliği, yeni politika sürümü için yeni onay, güncel kanıtlarla yeniden onay.

Ek kontroller: iki geçerli orijinal DMMM XML örneği + eksik import halinde schema compile hatası = 3/3. Eski 13 negatif DMMM fixture'ı bağımsız paket içinde bulunmuyor; kullanıcının orijinal `tests/validate.py` paketi korunacak. `tests/mldg_test_results.txt` ve JSON ayrıntılı sonuçlar. Test XML'leri TemporaryDirectory ile üretilir, fixtures klasörü oluşmaz. `--keep-failures` yalnız beklenmedik hata örneklerini saklar.

## 7. Gereksinim izlenebilirliği

| Gereksinim | v0.5 karşılığı | Test/kanıt |
|---|---|---|
| MDR-06 | ResponsibleParty ve explicit assignment | Eksik owner, yanlış hedef, DMMM owner ile otomatik yetki yok |
| GOV-01 | Role matrix, policy, dataset ve rule refs | Örtüşme, geçerlilik aralığı, role/target testleri |
| GOV-02 | PolicyDecision, evidence ve son karar | Ret, yetkisiz onay, eski kanıt, tekrar onay |
| PR-02 | Operatör ve onaylayıcı metadata bağlantıları | Eksik operator/approver testleri |
| XSD-01/02 | İçe aktarılan ID ve yeni key/keyref | 12 yeni referans, import kontrolü |

## 8. Klasör yapısı ve geçiş

Mevcut DMMM_Core/ ana dizini korunur. Kökte `MLDG_MM.xsd`, `MLDG_MM_Example.xml`, `MLDG_MM_README.md` güncellenir. `docs/MLDG_MM_v0.5_Implementation.md` yeni; diğer docs ve diagrams korunur. `tests/validate_mldg.py`, `tests/run_tests.py`, `tests/mldg_test_results.txt`, `tests/mldg_test_results.json` güncellenir; `check_core_import.py` aynı, `core_import_checks.txt` yeniden üretilebilir. DMMM dosyaları, eski DMMM validator ve 13 Invalid_*.xml, requirements-mldg.txt korunur. fixtures geri eklenmez. Bağımsız ZIP eski negatif DMMM fixture'larını içermez, mevcut projedeki dosyaları silmek için kullanılmamalı.

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/check_core_import.py
# Mevcut kullanıcının DMMM_Core klasöründe:
python tests/validate.py
```

Beklenen çıktı: `OK: XSD and v0.5 semantic checks passed`, `276/276 tests passed`, `3/3 ancillary checks passed`. Eski DMMM testleri kullanıcı ortamında tekrar çalıştırılacak. Yeni bağımlılık yok.

## 9. Açık işler

v0.6: Sütun düzeyinde bağımlılık grafiği ve sürüm değişikliklerinin potansiyel etki analizi; COMPLETE/PARTIAL/UNKNOWN farkı; CAST/DIRECT dönüşümler, DMMM snapshot değişimleri, kalite ve politika bağlantıları. Aşama 6: gerçek örnek CSV üzerinden kalite ölçümü prototipi, bütünleşik pozitif/negatif testler ve UML–XSD eşleştirme. v1.0: paket/test sadeleştirme, DMMM bakım iyileştirmeleri ve dokümantasyon. Tam ISO normatif uygunluk ve bazı TSE baskı teyitleri açık. Metadata içi hash, kimlik ve karar kayıtları gerçek olayların doğruluğunu veya tarihsel değişmezliği garanti etmez.

## 10. Kaynaklar

- Guy Tozer (1999), *Metadata Management for Information Control and Business Success*, Appendix B ve D.
- ISO/IEC 38505-1:2026, Governance of data, [ISO katalog](https://www.iso.org/standard/87195.html).
- ISO/IEC 5259-5:2025, Data quality governance framework, [ISO katalog](https://www.iso.org/standard/5259-5).
- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), [W3C XML Schema 1.0 Structures](https://www.w3.org/TR/xmlschema-1/).
- Proje içi: Standards_Analysis.md, DMMM_Standards_Alignment.md, MLDG_MM_Entity_Selection.md, MLDG_MM_Metamodel_Design.md §9, v0.1–v0.4 implementasyon dokümanları. Bu sürüm önceki kaynak analizlerini uygular; yeni tam normatif standart incelemesi yapılmamıştır.

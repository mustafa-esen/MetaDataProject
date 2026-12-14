# MLDG-MM v0.1 — Implementation & Validation

**Aşama:** 5.1 — ML Metadata Core  
**Tarih:** 14.12.2026  
**Durum:** E01–E04 çalışır XSD 1.0 ve yerel semantik doğrulama; final domain henüz tamamlanmadı.

## 1. Amaç ve kaynaklar

`MLDG_MM_Metamodel_Design.md` §3, §4 E01–E04, §6 ve §14 esas alındı. Önceki `Standards_Analysis.md`, `DMMM_Standards_Alignment.md`, `MLDG_MM_Entity_Selection.md` kararları korunur. Kaynak kavramlar Google MLMD (Artifact/Execution/Event/Context), W3C PROV-DM (Entity/Activity/Usage/Generation), ISO/IEC 8183 (veri yaşam döngüsü), ISO/IEC 11179 (kimlik/sürüm/metadata) ve W3C XSD 1.0. Bu sürüm yerel model profili; standartların birebir veri formatı veya normatif ISO uygunluk implementasyonu değildir. Tam normatif metin ve TSE teyitleri açık kalır.

## 2. Eklenen dört entity

| Entity | Alanlar (sıralı XSD sequence; ? = 0..1, diğerleri 1) | Görev |
|---|---|---|
| MLContext | ContextIdentifier, Name, ContextKind, Description, CreatedAt? | Deney/proje |
| MLArtifact | ArtifactIdentifier, LogicalArtifactIdentifier, Version, ArtifactKind, ArtifactOrigin, Name, URI?, CreatedAt, LifecycleStatus, ContextRef | Dataset/model/değerlendirme çıktısının bir sürümü |
| MLExecution | ExecutionIdentifier, ContextRef, ExecutionType, Status, StartTime?, EndTime?, Description | Gerçekleşen veya planlanan işlem |
| MLEvent | EventIdentifier, ArtifactRef, ExecutionRef, Direction, EventTime?, Port?, UsageCoverage? | Gerçek girdi/çıktı ilişkisi |

Identifier ve referanslar `dmmm:IdentifierType`, isimler `ml:NonEmptyText` (token, minLength=1), açıklamalar `xs:string` + Python boş olmama kuralı, sürüm `xs:positiveInteger`, zaman `xs:dateTime` + Python timezone şartı, URI `xs:anyURI` + boş olmama. Dokuz enum Aşama 4 değer sözlüğüne göre tanımlandı; UsageCoverage opsiyonel olarak hazır, zorunluluk ve alan kullanım bütünlüğü v0.2'de.

```mermaid
classDiagram
  MLContext "1" -- "0..*" MLArtifact : context
  MLContext "1" -- "0..*" MLExecution : context
  MLArtifact "1" -- "0..*" MLEvent : artifact
  MLExecution "1" -- "0..*" MLEvent : execution
```

## 3. DMMM import

```xml
<xs:import namespace="https://example.org/dmmm" schemaLocation="DMMM_Core.xsd"/>
```

DMMM_Core.xsd ve MLDG_MM.xsd aynı klasördedir. URI'ler namespace kimliği; ağ adresine bağlanılmaz. `dmmm:IdentifierType` yeniden tanımlanmaz. Core kaldırıldığında domain şeması derlenemez (ayrı duman testi bunu doğrular). v0.1 XML'de DMMMMetadata instance yoktur; `dmmm:DMMMMetadata` ref, inline snapshot ve model/attribute referansları v0.2'de gelecektir. Core orijinal kopyası değiştirilmemiştir.

## 4. Kimlik ve referanslar

Root `ml:MLDGMetadata`, sequence sırası MLContext (1..*), MLArtifact (0..*), MLExecution (0..*), MLEvent (0..*).

| XSD constraint | Selector / field |
|---|---|
| ContextKey | MLContext / ContextIdentifier |
| ArtifactKey | MLArtifact / ArtifactIdentifier |
| ExecutionKey | MLExecution / ExecutionIdentifier |
| EventKey | MLEvent / EventIdentifier |
| ArtifactFamilyVersion | MLArtifact / (LogicalArtifactIdentifier, Version) |
| EventTuple | MLEvent / (ArtifactRef, ExecutionRef, Direction) |
| ArtifactToContext | MLArtifact.ContextRef → ContextKey |
| ExecutionToContext | MLExecution.ContextRef → ContextKey |
| EventToArtifact | MLEvent.ArtifactRef → ArtifactKey |
| EventToExecution | MLEvent.ExecutionRef → ExecutionKey |

Bunlar XML kayıt kimliğidir; Tozer'ın iş düzeyindeki IDENTIFIER entity'si değildir. Türler arası domain kimliği tekrarı Python'da reddedilir. `xs:token` XML whitespace normalizasyonu Python'da aynı dört XML whitespace karakteriyle uygulanır.

## 5. Yerel semantik kurallar

| Kural | Bu sürümde uygulanan kontrol |
|---|---|
| BR-01 | Artifact ailesinde tür/context değişemez. EXTERNAL üretici içermez, LOCAL tam bir üretici OUTPUT taşır (self-contained kayıt paketi). Trained modelin yerel üreticisi MODEL_TRAINING olmalı; yaratılma zamanı üretim aralığında, bilinen output zamanından sonra olamaz. URI varsa boş olamaz. |
| BR-02 | PLANNED için start/end yok, RUNNING için yalnız start; COMPLETED/FAILED için start ve end, start ≤ end. Açıklama boş olamaz. Tamamlanmış eğitim en az bir dataset INPUT ve trained model OUTPUT gerektirir. FEATURE usage koşulu v0.2'ye ertelendi. |
| BR-03 | Aynı artifact aynı execution için hem INPUT hem OUTPUT olamaz; PLANNED için gerçek event yok. Bilinen event zamanı aralıkta; input artifact yaratımından önce olamaz. Bilinen output zamanı sonraki input'tan geç olamaz. UsageCoverage yalnız DATASET INPUT için. Execution bağımlılık grafiği döngüsüz. |
| BR-04 | Her artifact/execution aynı context üzerinden event ile bağlanır. Context açıklaması boş olamaz. Çoklu context üyeliği yok. |
| TIME / ID | Tüm verilen zamanlar timezone'lu; UTC anı olarak karşılaştırılır (kesirli saniye Fraction ile). İlk Python profilinde CE 0001–9999 yılları desteklenir; XSD'nin daha geniş tarih alanının tamamı değil. Domain genelinde türler arası ID tekrarı yasak. |

**Netleştirmeler:** BR-01'de tamamlanmış paket için LOCAL tam bir üretici kuralı bu v0.1 belgesinin tamamlanmış metadata paketi olduğu varsayımıyla uygulanır. Henüz üretilmemiş planlanan çıktı LOCAL artifact olarak kaydedilmez. FAILED işlemin gerçekleşmiş kısmi output'u geçerli olabilir. EventTime yoksa olay sırası uydurulmaz. LifecycleStatus=RETIRED geçmiş kullanımı engellemez. Tam tarihsel değişmezlik tek XML ile kanıtlanamaz. URI erişilebilirliği veya içeriği doğrulanmaz. XSD 1.0 dışındaki kurallar yerel proje kararlarıdır. v0.3'te daha kapsamlı lifecycle/provenance testleri ve v0.2 ilişkileriyle regresyon uygulanacak.

Güvenli XML okuma: DTD/entity çözümleme ve ağ kapalı, DOCTYPE reddi; XInclude çalıştırılmaz; şema yerel güvenilir dosyadan yüklenir.

## 6. Ana örnek XML

`MLDG_MM_Example.xml`: EXP_PURCHASE_PREDICTION → DS_V1 (external DATASET) → EV_INPUT_001 → TRAIN_001 (COMPLETED MODEL_TRAINING) → EV_OUTPUT_001 → MODEL_V1 (local TRAINED_MODEL). Toplam 1 context, 2 artifact, 1 execution, 2 event. URI ve tarihler sentetik; gerçek model eğitimi yapılmadı. DS_V2, field/snapshot ve governance kayıtları sonraki sürümlere aittir.

## 7. Gerçek test sonuçları

Python 3.13.5, lxml 6.1.1 ile çalıştırıldı. `tests/run_tests.py` ana XML'i kopyalayıp deterministik fixture'lar oluşturur; pozitif testin gerçekten kabul edilmesini, negatif testin beklenen katmanda reddedilmesini kontrol eder. Tüm fixture'lar ve gerçek sonuç dosyaları pakettedir.

| Test grubu | Başarılı / toplam |
|---|---:|
| Geçerli XML: baseline, whitespace, timezone, PLANNED, RUNNING, FAILED, context-only, belirsiz event zamanı | 8/8 |
| XSD reddi: 4 ref, 4 key, 2 unique, enum, versiyon, zorunlu alan ve tip kısıtları | 17/17 |
| Semantik ret: durum/zaman, bağlam, türler arası ID, üretici, aile, coverage, döngü vb. | 21/21 |
| XML güvenli okuma: DOCTYPE reddi | 1/1 |
| **Domain toplamı** | **47/47** |

Ek `tests/check_core_import.py`: iki orijinal DMMM XML örneği core XSD ile kabul edildi; core yokken domain şeması derlenmedi. 3/3 duman testi, 47 domain fixture'a dahil değil. Orijinal DMMM negatif test arşivi elimizde olmadığından onun tamamının yeniden çalıştırıldığı iddia edilmez. Core bakım işleri v0.2'ye açık.

## 8. Klasör yapısı ve kullanım

Proje köküne `MLDG_MM.xsd`, `MLDG_MM_Example.xml`, `MLDG_MM_README.md`, `requirements-mldg.txt` eklenir. Core şema aynı klasörde kalır. `tests/validate_mldg.py`, `tests/run_tests.py`, `tests/check_core_import.py`, `tests/fixtures/`, `tests/mldg_test_results.txt`, `tests/mldg_test_results.json`, `tests/core_import_checks.txt` ayrı tutulur. `docs/MLDG_MM_v0.1_Implementation.md` bu sürümün ek dokümanıdır. Önceki docs ve hedef UML kopyaları pakette kolaylık için bulunur; mevcut proje dosyaları silinmez, eski `tests/validate.py` korunur. Çalıştırma komutları MLDG_MM_README.md dosyasındadır.

## 9. Sonraki sürümler

| Sürüm | Çıkış |
|---|---|
| v0.1 (tamamlandı) | E01–04; 47/47 test + 3 ek kontrol |
| v0.2 | E05–08, inline DMMM snapshot/hash, dataset binding, scoped kaynak referansı, field mapping ve usage; core bakım veya normalize adaptör |
| v0.3 | Lifecycle/provenance kurallarının bütünleşik regresyonu |
| v0.4 | E09–11 kalite ölçümü, kural ve değerlendirme |
| v0.5 | E12–15 sorumluluk ve politika |
| v0.6 | Impact Analysis |
| v1.0 | Bütünleşik XSD/XML, 21 yerel gereksinim, UML eşleşmesi, final rapor |

v0.2 ile yeni zorunlu dataset binding/usage kuralları devreye gireceği için v0.1 fixture'larının bazıları genişletilecektir. Sürüm arşivleri ayrı tutulabilir. Henüz standartlara tam uyum, 15 entity'nin tamamlanması veya gerçek veri/model doğrulaması iddiası yoktur.

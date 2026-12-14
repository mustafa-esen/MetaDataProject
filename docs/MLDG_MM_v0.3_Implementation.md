# MLDG-MM v0.3 — Lifecycle & Provenance Implementation

**Aşama:** 5.3 — Yaşam döngüsü ve veri kökeni kuralları  
**Temel:** MLDG-MM v0.2, DMMM Core v0.4.1  
**Tasarım kaynağı:** `MLDG_MM_Metamodel_Design.md`, E01–E08, BR-01–08, §6–7 ve sürüm planı; `Standards_Analysis.md` LC-01/02 ve PR-01/03.  
**Durum:** XSD 1.0 + Python semantik doğrulama; 135/135 domain testi, 3/3 ek core/import kontrolü. Standartlara tam normatif uygunluk iddiası yoktur.

## 1. Sürüm farkı ve kapsam

Yeni entity eklenmemiştir: 8 domain entity + 8 DMMM entity = 16/23 hedef kavram. DatasetBinding ve DMMMSource bağımsız entity değildir. v0.2'nin bütün alanları, enum değerleri, ilişkileri ve XSD anahtarları korunur. XSD'nin sürüm ve açıklama alanı dışında yapısal değişiklik yoktur. `DMMM_Core.xsd` orijinaliyle byte düzeyinde aynıdır. SHA-256: `3105fc48ef3f1aa894db8e33eee3c2b64a3b2d6de487a4a4df4a4f0a4c6e4534`.

| Dosya | Değişiklik |
|---|---|
| MLDG_MM.xsd | version=0.3 ve dokümantasyon; 8 key, 6 unique, 13 keyref korunur |
| MLDG_MM_Example.xml | Önceki kayıtlar korunarak yeni preparation, training ve evaluation zinciri eklenir |
| tests/validate_mldg.py | Yeni lifecycle_checks(doc) fonksiyonu ve v0.3 mesajı |
| tests/run_tests.py | 105 eski senaryo + 30 yeni senaryo; önceki örnek kapsamını yeniden oluşturan regression base |
| tests/mldg_test_results.txt/.json | Yeniden üretilen test sonuçları |
| MLDG_MM_README.md | Sürüm ve kurulum açıklamaları |
| docs/MLDG_MM_v0.3_Implementation.md | Bu belge |

## 2. Yeni kurallar ve tasarım gerekçeleri

Aşama 1 gereksinim kodları LC-01/02 ile karışmaması için yeni doğrulama kural kodları `V03-LC-01`…`V03-LC-09` olarak isimlendirilmiştir. Bunlar yerel kurallardır; ISO maddesi numarası değildir.

| Kod | Kural | Gerekçe / önceki tasarım |
|---|---|---|
| V03-LC-01 | Aynı artifact ailesinde yüksek sürüm daha eski CreatedAt taşıyamaz. Eşit zaman, sürüm boşluğu kabul edilir. | BR-01; LC-02 tarihsel sürüm yönetimi |
| V03-LC-02 | Aynı snapshot serisinde yüksek sürüm daha eski CreatedAt taşıyamaz. | BR-05; MDR-05, LC-02 |
| V03-LC-03 | INPUT zamanı verilmemişse bilinen artifact creation ve varsa üretici OUTPUT zamanının en büyüğü, bilinen tüketici EndTime'ı aşamaz. INPUT zamanı biliniyorsa bu zaman üst sınırdır. | BR-01/03; PR-01, LC-01; kanıtlanabilir zamansal çelişkiler |
| V03-LC-04 | LOCAL EVALUATION_RESULT üreticisi MODEL_EVALUATION olmalıdır. | BR-01 genişletmesi; yerel artifact türü tutarlılığı |
| V03-LC-05 | COMPLETED acquisition: DATASET output; preparation: DATASET input + output; evaluation: DATASET + TRAINED_MODEL input ve EVALUATION_RESULT output. | BR-02 genişletmesi; LC-01, PROV/MLMD girdi/çıktı yaklaşımı |
| V03-LC-06 | COMPLETED MODEL_TRAINING, önceki dataset INPUT ve model OUTPUT şartlarına ek olarak en az bir FEATURE AttributeUsage kaydı taşımalıdır. | Aşama 4 BR-02'de v0.2 sonrası öngörülen kural |
| V03-LC-07 | DatasetField kaynaklı aynı artifact ailesi mapping'inde hedef sürüm kaynak sürümden büyük olmalıdır. | LC-02, BR-07; yerel ileri sürüm politikası |
| V03-LC-08 | DatasetField → DatasetField DIRECT mapping'de datatype scheme/name, precision, scale ve length (varlıkları dahil) aynı olmalı; iki Unit de biliniyorsa eşleşmeli. Farklı temsil CAST/DERIVED ile ifade edilmeli. | MDR-03, PR-03, BR-06/07; teknik temsil ayrımı |
| V03-LC-09 | DatasetField kaynaklı mapping'in kaynak INPUT event'i COMPLETE ise aynı kaynak alan için AttributeUsage bulunmalıdır. PARTIAL/UNKNOWN yokluğu bilinmezliktir. | BR-07/08; PR-03; kayıt kapsamı tutarlılığı |

Bütün yeni kontroller XSD doğrulaması, v0.1 semantic_checks ve v0.2 dependency_checks sonrasında çalışır. Bu koşullar kayıtlar arası ilişkileri karşılaştırdığı için XSD 1.0 anahtar/eleman kısıtları yerine Python kullanılmıştır. XSD ana metamodel olarak kalır. Eski tek üretici, döngü kontrolü, snapshot hash, context ve referans kuralları aynen korunur.

### 2.1. Zaman ve sürüm örneği

Dataset CreatedAt 10:01, eğitim EndTime 10:00 ise INPUT olay zamanı eksik olsa dahi o dataset'in bu eğitimde kullanımı mümkün değildir. V03-LC-03 bunu reddeder. Eksik zaman tek başına hata değildir; kanıtlanmış çelişki aranır. UTC karşılaştırması önceki exact Fraction tabanlı instant fonksiyonunu kullanır. Tarihler 0001–9999 yerel profilindedir; timezone gerekir.

Sürüm sırası kuralları paketimizin yerel politika tercihidir; farklı kaynak sistemlerinin sürümleme/retrospektif kayıt kuralları değişebilir. Snapshot CreatedAt ile dataset CreatedAt arasında yeni zorunlu sıra getirilmemiştir; geçmiş bir dataset sonradan kataloglanabilir. RETIRED durumu geçmiş kullanımı geçersiz kılmaz. Retirement zamanı olmadığı için yeni kullanım yasağı veya aktif sürümün tekliği çıkarılmaz.

### 2.2. Veri dönüşümü ve kapsam beyanı

STRING → DECIMAL(12,2) dönüşümü DIRECT olarak etiketlenirse V03-LC-08 reddeder. CAST için açıklama zorunluluğu önceki BR-07 kuralından gelir. DMMM kaynaklı mapping'lerde genel ATTRIBUTE TYPE somut temsil değildir; bu nedenle yeni DIRECT eşitlik kuralı yalnız iki DatasetField arasındaki mapping'e uygulanır. CAST/DERIVED gerçek kodun çalıştırıldığını veya dönüşümün doğru sonuç verdiğini kanıtlamaz. ExpectedDatatype uyuşmazlığı da halen kabul edilir: dönüşüm mümkün olabilir, daha sonraki analiz için risk işaretidir. Nullable bilgisi değişebilir, DIRECT kuralı nullability eşitliği dayatmaz.

COMPLETE olan bir input event'te mapping kaynağı olarak kullanılan field'ın kullanım kaydı yoksa V03-LC-09 reddeder. PARTIAL veya UNKNOWN için yokluk otomatik ret değildir. COMPLETE tamlık beyanının doğruluğunu dış pipeline kanıtı olmaksızın ispatlayamayız. Tamamlanmış eğitimin en az bir FEATURE kaydı taşıması ayrı yerel minimum gereksinimdir; eksik metadata içeren gerçek eğitim geçmişleri bu profile uymayabilir.

## 3. Güncellenen örnek XML

v0.2'nin bütün kayıtları korunmuştur. Ana örnekte S1/S2'nin gömülü DMMM canonical hash değerleri değişmemiştir. Önceki TRAIN_001, DS_V1 ve MODEL_V1 geçmişi aynıdır. Yeni kayıtlar 2 Aralık 2026 tarihli sentetik olayları temsil eder.

```mermaid
flowchart TD
  S1[DMMM S1] --> D1[DS_V1: DECIMAL]
  D1 --> T1[TRAIN_001]
  T1 --> M1[MODEL_V1]
  S2[DMMM S2] --> D2[DS_V2: STRING]
  D2 --> P[PREP_002]
  P --> D3[DS_PREP_V1: DECIMAL]
  D3 --> T2[TRAIN_002]
  T2 --> M2[MODEL_V2]
  D3 --> E[EVAL_002]
  M2 --> E
  E --> R[EVAL_RESULT_002]
```

| Yeni kayıtlar | Amaç |
|---|---|
| DS_PREP_V1 | DS_V2'den türetilen, farklı mantıksal dataset ailesindeki hazırlanmış veri kümesi |
| PREP_002 | customer_id DIRECT, total_spending STRING→DECIMAL CAST dönüşümü |
| TRAIN_002 ve MODEL_V2 | Hazırlanan dataset ile yeni eğitim ve model sürümü |
| EVAL_002 ve EVAL_RESULT_002 | Dataset ve model girdilerinden değerlendirme çıktısına köken ilişkisi |
| F_ID_PREP, F_SPEND_PREP | Hazırlanan dataset'in somut alanları |
| MAP_ID_PREP, MAP_SPEND_PREP | DS_V2 alanlarından hazırlanan alanlara mapping |
| USE_ID_PREP, USE_SPEND_PREP, USE_SPEND_TRAIN2 | Hazırlama ve eğitim kullanımı beyanları |

Toplam 38 domain kaydı (1 context, 2 snapshot, 6 artifact, 4 execution, 9 event, 6 field, 6 mapping, 4 usage). Bu sayıya snapshot içindeki DMMM kayıtları dahil değildir. Dataset binding'leri ve event referansları korunur. EVAL_002 için dataset INPUT kapsamı UNKNOWN; gerçek sütun kullanımı çıkarılmaz. Örnek eğitim ve değerlendirmede aynı dataset kullanılması yalnızca metadata ilişkisi gösterimidir; bağımsız test seti veya gerçek model başarımı iddiası değildir.

## 4. Testler ve regresyon yöntemi

| Grup | Geçerli | XSD negatif | Semantik negatif | XML negatif | Toplam |
|---|---:|---:|---:|---:|---:|
| v0.1 regresyon | 8 | 17 | 21 | 1 | 47 |
| v0.2 regresyon | 7 | 21 | 30 | 0 | 58 |
| v0.3 | 12 | 0 | 18 | 0 | 30 |
| Toplam | 27 | 38 | 69 | 1 | 135 |

135/135 domain testi geçti (Python 3.13.5, lxml 6.1.1). Yeni 18 negatif test yalnız SEMANTIC katmanını değil, beklenen V03-LC kodunu da denetler. Önceki 105 senaryonun mutasyonları değişmemiştir; yeni ana XML'den eski kapsamı elde etmek için `v02_base()` eklenmiştir. Oluşturulan eski kapsam canonical XML olarak orijinal v0.2 XML ile aynı olduğu ayrıca kontrol edilmiştir. v0.2 orijinal XML'i de v0.3 doğrulayıcı ile kabul edilmiştir. v0.1 regresyonları önceki v0.2 uyarlamalarıyla devam eder. Yeni ana XML'e ileride kayıtlar eklerken regression base sınırları korunmalı veya açık ID filtreleriyle güncellenmelidir.

3/3 ek core/import kontrolü geçti: iki orijinal DMMM geçerli XML örneği ve import kaldırıldığında şemanın derlenememesi. Kullanıcının v0.2 yerel doğrulamasında eski DMMM testleri 15/15 olarak bildirilmiştir. Orijinal 13 negatif DMMM XML dosyası bu pakette olmadığı için v0.3 ortamında eski 15 testin tamamı tekrar çalıştırılmamıştır. Yerel projedeki eski testler korunmalıdır.

Testler `TemporaryDirectory` kullanır; kalıcı `fixtures/` üretmez. `--keep-failures` yalnız beklenmedik normal test sonuçlarını `tests/failures/` altında saklar. TXT/JSON raporları yeniden üretilebilir; finalde gereksiz rapor kopyaları birleştirilebilir. Test örnekleri bütün olası hataları kapsama garantisi vermez.

## 5. Mevcut projeye aktarım

Ana klasörde MLDG_MM.xsd, MLDG_MM_Example.xml, MLDG_MM_README.md dosyalarını değiştir. docs/ altına bu belgeyi ekle; eski dokümanları koru. tests/ altındaki validate_mldg.py, run_tests.py, mldg_test_results.txt, mldg_test_results.json dosyalarını değiştir. check_core_import.py, DMMM_Core.xsd, requirements-mldg.txt ve UML Overview değişmedi. Eski `tests/validate.py`, `tests/Invalid_*.xml`, `tests/test_results.txt` dosyalarına dokunma. Yeni kalıcı test XML'i ekleme.

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/check_core_import.py
python tests/validate.py # mevcut DMMM_Core projesinde
```

## 6. Kaynak ve sınırlar

Önceki tasarım kaynakları: ISO/IEC 8183:2023 (AI data life cycle framework), ISO/IEC 11179 (metadata registries), W3C PROV-DM (https://www.w3.org/TR/prov-dm/), Google MLMD (https://www.tensorflow.org/tfx/guide/mlmd), OpenLineage column lineage (https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/), XSD 1.0 (https://www.w3.org/TR/xmlschema-1/). Yeni dış standart araştırması yapılmadı; önceki tasarım sözleşmesinin implementasyonudur. Tam ISO normatif metinleri ve bazı TSE karşılıkları açık. Hash doğrulaması dış güvenilir kayıt olmadan değişmezlik veya doğruluk ispatlamaz. Gerçek pipeline, model eğitimi, dönüşüm çalıştırması ve değerlendirme metriği yoktur. DMMM çekirdeğinin önceki küçük bakım işleri açıktır. v0.4 QualityMetric, QualityRule, QualityAssessment; v0.5 governance; v0.6 etki analizi ile devam edilecek.

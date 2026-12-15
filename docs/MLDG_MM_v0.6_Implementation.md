# MLDG-MM v0.6 — Automated Impact Analysis

## 1. Amaç ve kapsam

Bu sürüm, Aşama 4 `MLDG_MM_Metamodel_Design.md` §11 ve yerel IA-01 gereksinimini gerçekleştiren salt okunur Python prototipidir. XSD/Python doğrulaması kayıtların uygunluğunu denetler; etki analizi ise kayıtlar arasında belgelenen bağımlılıklardan potansiyel değişiklik etkisini hesaplar. Hocanın üç dosyalı teslim yapısına ek gösterimdir. Yeni entity eklenmedi: 8 DMMM + 15 domain = 23. DMMM_Core.xsd, MLDG_MM.xsd (schema version 0.5), MLDG_MM_Example.xml ve v0.5 doğrulayıcısı byte düzeyinde korundu. Analiz sürümü 0.6, XSD sürümü 0.5'tir; sürüm numarası değişikliği yapısal değişiklik değildir. Gerçek pipeline, model eğitimi, CSV ölçümü veya yetkilendirme çalıştırılmaz.

## 2. Girdi ve çıktı sözleşmesi

- `dataset OLD NEW`: aynı LogicalArtifactIdentifier ailesine ait iki DATASET sürümü, artan Version. LogicalFieldIdentifier ile eşleştirme; ekleme, silme, FieldName ve DatatypeScheme/DatatypeName/Precision/Scale/Length/Nullable/Unit farkı. Sayısal ve boolean XML lexical karşılıklar normalize edilir. Direkt DMMM kaynak üçlüsü ve ilgili tanımlardaki farklar da kaydedilir. Snapshot hash farkı tek başına anlam değişikliği sayılmaz.
- `snapshot OLD NEW MODEL ENTITY ATTRIBUTE`: aynı LogicalSnapshotSeriesIdentifier, artan Version; her snapshot'taki DataModelAttribute üyeliği ve ilgili entity, attribute, domain, attribute type, data model ve data model entity açıklamalarının karşılaştırılması. Domain value-check referansları karşılaştırılır, referans verilen verinin gerçek değeri incelenmez. Bir tarafta üyelik yoksa ekleme/silme, ikisinde de yoksa giriş hatası.
- XML tek sefer parse edilir; DOCTYPE reddi, XSD 1.0 ve v0.1–v0.5 semantik katmanları uygulanır. Analiz doğrulanan aynı ağaç üzerinde çalışır. Kayıtlar değiştirilmez. Rapor JSON veya terminalde, tarihsel iki taraf ayrı. JSON dosyası özel `x` moduyla oluşturulur; mevcut dosya üzerine yazılmaz.

## 3. Algoritma

1. Entity kimlikleri, dataset/logical field, source→mapping, field→usage, artifact INPUT ve execution OUTPUT indexleri oluşturulur.
2. Her değişen field için eski/yeni başlangıç düğümü ayrı alınır. Snapshot modunda DMMM snapshot+model+entity+attribute üzerinden doğrudan eşleştirilen field'lar bulunur. `deque` ile genişlik öncelikli geçiş, ziyaret edilmiş alanlar tekrar işlenmez. Mapping kimliği, dönüşüm tipi ve tanımlı açıklaması yol kanıtında korunur.
3. AttributeUsage varsa `DOCUMENTED_USAGE`; DatasetMapping varsa `DOCUMENTED_MAPPING`. UsageRole ve ExpectedDatatypeScheme/Name korunur. Eski kullanımdaki beklenen type, eski kayıt ve doğrudan yeni karşılıkla ayrı karşılaştırılır (`MATCH`, `MISMATCH`, `NOT_DECLARED`). Type eşleşmesi tam uyumluluk kanıtı değildir; diğer temsil farkları review flag olarak raporlanır. Yeni dönüşümlerin gerçek sonucu doğrulanmaz.
4. Bir input event üzerinde alan kullanım kaydı yoksa COMPLETE durumunda `NO_RECORDED_USAGE_COMPLETE`, PARTIAL/UNKNOWN durumunda `UNKNOWN_USAGE`. İkincisi potansiyel olarak execution'a ve çıktısına ulaşır; gerçek sütun kullanımı olarak sunulmaz.
5. Execution OUTPUT olayından `POTENTIAL_OUTPUT` artifact'lara ve artifact'ın INPUT olaylarından `COARSE_POTENTIAL` execution'lara geçilir. Bu düzey sütuna özgü kanıt değildir. Bilinen mapping ile hedef dataset alanına erişilebiliyorsa bütün hedef dataset'i kaba düzeyde tekrar dolaşmak yerine alan yolu tercih edilir; kaydedilmemiş başka katkılar keşfedilemeyebilir. Her alan/evidence türü için deterministik bir örnek yol saklanır; bütün alternatif yolların enumerasyonu değildir.
6. QualityRule ilgili field veya kaba düzeyde ilişkili dataset, QualityAssessment ilgili kural, GovernancePolicy ilgili dataset/kural, PolicyDecision ilgili politika, ResponsibilityAssignment ilgili snapshot/artifact/execution/policy üzerinden bulunur. Bu bağlar tarihsel/inceleme bağlamı, otomatik etkilenmişlik veya aktif yetki iddiası değildir. `TRAIN_RAW_003` gibi planlanan reddedilmiş eğitimler decision listesinde kalır; gerçek execution bağımlılığına eklenmez. Sorumluluk geçerlilik aralıkları raporlanır; bildirim gönderilmez.

## 4. Örnek sonuç: DS_V1 → DS_V2

`python impact_analysis.py dataset DS_V1 DS_V2`

İki değişiklik tespit edilir:

| Logical field | Fiziksel değişim | Kaynak tanım değişimi |
|---|---|---|
| LF_SPEND | DECIMAL(12,2) → STRING (precision/scale kalkar) | CUSTOMER global entity açıklaması |
| LF_ID | Yok | CUSTOMER global entity açıklaması |

LF_SPEND eski taraf: F_SPEND_V1 → USE_SPEND_001 (FEATURE) → TRAIN_001 → EV_OUTPUT_001 → MODEL_V1; mevcut type MATCH, önerilen DS_V2 alanı MISMATCH. Geçmiş modelin bozulduğu iddia edilmez. VALIDATE_001 sütun kullanımı UNKNOWN; kalite kayıtları ayrıca ilişkilidir. QR_COMP_001 ve QR_DOMAIN_001 PASS, POL_DS_V1, DEC_001 APPROVED; ilişkili OWNER, STEWARD, OPERATOR ve APPROVER atamaları raporlanır.

Yeni taraf: F_SPEND_V2 → MAP_SPEND_PREP (CAST) → F_SPEND_PREP → USE_SPEND_TRAIN2 (FEATURE) → TRAIN_002 → MODEL_V2. EVAL_002/EVAL_RESULT_002 kaba/potansiyel downstream bağımlılık olarak bulunur. DS_V2 kalite sonuçları FAIL, DEC_002 REJECTED, TRAIN_RAW_003 PLANNED; hazırlanan DS_PREP_V1 kalite sonuçları PASS, DEC_003 APPROVED. CAST dönüşümü yalnızca beyan edilmiştir, gerçek uyum kanıtı değildir.

LF_ID için TRAIN_001 ve TRAIN_002'nin COMPLETE kullanım beyanlarında kayıtlı kullanım yok; bu iki eğitim/model doğrudan sütun etkisi olarak raporlanmaz. PREP_002'nin customer_id aktarımı ve EVAL_002/VALIDATE işlemlerindeki eksik kullanım kapsamı ayrı değerlendirilir. Açıklama farkı kesin semantik değişiklik değildir. İlgili politikaların listelenmesi, bu alanı kullandıklarının veya etkilenmelerinin kanıtı değildir.

`python impact_analysis.py snapshot S1 S2 ML_PURCHASE_DATA CUSTOMER total_spending` kaynak açıklamasındaki aynı değişimi DMMM referansı üzerinden izler; fiziksel tip farkı için dataset modu kullanılır.

Örnek JSON: `docs/MLDG_MM_v0.6_Example_Impact.json` (yeniden üretilebilir, kurulum için zorunlu değil).

## 5. Test sonuçları (gerçek çalıştırma)

Python 3.13.5, lxml 6.1.1. 276/276 önceki domain doğrulama testleri, 43/43 unittest etki analizi testi, 3/3 DMMM/import kontrolü: toplam 322/322 (3 ek kontrol dahil). Ana XML ayrıca doğrulandı. Testler geçici klasörlerde çalışır, kalıcı fixture üretilmez. Orijinal 13 DMMM negatif XML dosyası mevcut kullanıcının proje klasöründe olduğundan bu eski 15 test bağımsız pakette koşulmadı; önceki sürümde kullanıcı 15/15 sonucu bildirmişti, bu sürümde tekrar kendi ortamında çalıştırmalı.

| Test alanı | Örnek |
|---|---|
| Sürüm/alan karşılaştırması | fiziksel temsil, açıklama, rename, eklenen/silinen, değişiklik yok, boolean normalizasyonu, versiyon boşluğu |
| Bağımlılık ve coverage | eski/yeni model ayrımı, CAST yolu, COMPLETE dışlama, PARTIAL belirsizliği, kaba değerlendirme |
| Kalite/yönetişim | ilgili kurallar, ölçümler, politikalar, planlanan reddedilmiş eğitim, sorumlular |
| Snapshot | kaynak yolu, eksik/eklenen/silinen üyelik, değişiklik yok, geçersiz snapshot sırası |
| Güvenli giriş/çıkış | yanlış aile/kimlik/tür/sıra, XSD hatası, hash hatası, DOCTYPE, JSON üzerine yazmama, kaynak XML'e yazmama, deterministik sonuç |

Komutlar:

```bash
python tests/validate_mldg.py
python tests/run_tests.py
python tests/test_impact_analysis.py
python tests/check_core_import.py
python impact_analysis.py dataset DS_V1 DS_V2
python impact_analysis.py --json impact_report.json dataset DS_V1 DS_V2
python impact_analysis.py snapshot S1 S2 ML_PURCHASE_DATA CUSTOMER total_spending
```

JSON çıktı yolu mevcutsa hata alınır; başka dosya adı kullan. `--xml` ve `--json` genel seçenekleri alt komuttan önce gelir. `--xml` yoksa ana örnek kullanılır. Yeni dependency yok.

## 6. Dosya geçişi

Kökte `impact_analysis.py` yeni, `MLDG_MM_README.md` güncellenir. `tests/test_impact_analysis.py` yeni. `docs/MLDG_MM_v0.6_Implementation.md` yeni; örnek JSON isteğe bağlı. Diğer tüm mevcut dosyalar korunur. Eski DMMM testleri, mevcut v0.5 XSD/XML, validate_mldg.py ve run_tests.py değişmez. `.venv` korunur. Test raporları yeniden üretilebilir; fixture klasörü geri eklenmez.

## 7. Sınırlar ve final işleri

Tek doğrulanmış XML paketindeki beyanlar analiz edilir. Eksik mapping, kullanım ve bağlamlar gerçek dünyada ilave bağımlılık saklayabilir. Sadece doğrudan DMMM source tanımları dataset karşılaştırmasına dahil; tüm dönüşüm kodunun semantik eşdeğerliği, otomatik rename çıkarımı, domain'in gerçek değerleri, model performansı veya dış sistemler analiz edilmez. Eski ve yeni sürümler değiştirilmez, onaylar iptal edilmez. Normatif ISO tam uyumu iddia edilmez. Aşama 6/7 final bütünleşik doğrulama, DMMM bakım ve eski testlerin sadeleştirilmesi, UML-XSD izlenebilirlik kontrolü, final raporu ve sunumu açık kalır.

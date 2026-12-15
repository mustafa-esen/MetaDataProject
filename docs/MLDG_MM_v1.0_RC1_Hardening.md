# MLDG-MM v1.0-rc1 — Teknik Hata Düzeltmeleri

**Temel kaynak:** kullanıcının MetadataProject.zip içindeki DMMM_Core projesi, v0.6. Final teknik incelemesindeki F01–F14 bulgularına dayanır. Orijinal arşiv değişmedi. RC1, final sürüm adayıdır; entity tasarımı, XSD'ler ve ana MLDG XML korunur. Bu belge önceki tasarım sözleşmesine yerel doğrulama profili ekler; önceki sürüm belgeleri tarihsel kayıttır.

## 1. Düzeltmeler ve gerekçe

| Bulgu | Çözüm | Kanıt |
|---|---|---|
| F01 | Beklenen kök QName için parse_checked; DMMM/MLDG/analiz girişinde ortak kontrol. Yanlış kök XML katmanında ret. | A11–12; hardening wrong_root testleri |
| F02 | XPath string(.) ile basit değerlerin tamamını oku; xs:token XML whitespace normalizasyonu; tekrar eden RuleRef ve AssessmentRef dahil. | A13–16; comment/PI, yanlış oran ve analiz eşitliği testleri |
| F03 | DMMM'nin zorunlu anlamsal açıklamaları ve ilişki sözel ifadesi boş olamaz; opsiyonel açıklamalar verilmişse boş olamaz (yerel tercih). Aynı semantik fonksiyon standalone ve snapshot içinde çalışır. | A01/A03, tüm yedi zorunlu tanım ve opsiyonel açıklama testleri |
| F04 | Ortak xs:token normalizasyonu; standalone ve snapshot referansları aynı biçimde değerlendirilir. | A02/A04 |
| F05 | Ortak güvenli parser: resolve_entities=False, load_dtd=False, no_network=True; DOCTYPE reddi. | A05; v0.1 ve impact DOCTYPE testleri |
| F06 | RC1-LC-01: bağlı snapshot.CreatedAt <= dataset.CreatedAt. Snapshot'ın dataset oluşturulurken mevcut olan tanımı temsil etmesi yerel tasarım tercihidir. Geriye dönük kayıt oluşturma desteklenmez. | A06; eşit zaman pozitif testi |
| F10 | Önceki 51 semantik negatif teste sabit beklenen kural ailesi eklenir; artık tüm 138 semantik negatif senaryo beklenen rule prefix kontrolü yapar. | 276 domain regresyonu |
| F13 | İki standalone DMMM örneğinde ORDER_ID_DOMAIN ayrı; ID_DOMAIN müşteri kimliği olarak açıklanır. VALUE CHECKING müşteri kimliğine bağlı kalır. | 15 eski test ve ayrı domain testi |

F06 kuralı mevcut tasarımın açıkça zorunlu tuttuğu normatif şart değil, RC1 yerel zaman politikasıdır. DMMM schema v0.4.1 sabit tutulduğu için boş açıklamalar XSD-only kontrolünde kabul edilebilir; ortak Python semantik doğrulaması bunları reddeder. XML yorumları canonical snapshot hash hesabına önceki gibi dahil edilmez; processing instruction dahil olduğu için PI içeren yeni snapshot testinde hash yeniden hesaplanır. Hash hesabının kendisi değişmedi. Yorum ve PI'leri parser'da silmek yerine XML string-value doğru okunur.

### Test uyarlamaları

- 51 beklenen kural kodu eski başarılı rapordaki hata aileleri incelenerek sabitlendi. Bu kontrol her bir hata mesajının/tekil alt koşulun bağımsız kapsamını kanıtlamaz. `v02_cross_context_transformation` önce BR-01 aile tutarlılığında duruyordu; farklı logical dataset ailesi verilerek BR-04 çapraz bağlam event kuralı doğrudan tetiklendi. Mapping'in bağımsız çapraz bağlam kuralı bu önkoşul altında erişilemez; aynı bağlam event tutarlılığı önce gelir.
- `v03_valid_equal_artifact_version_times`: iki artifact aynı zamanla oluşturulurken S2 de daha önceye çekilir; böylece yeni RC1-LC-01 kuralına uyan gerçek pozitif senaryo korunur.
- `test_33_bad_xsd`: eski `<bad/>` artık kök kontrolünde durduğu için doğru köklü ama geçersiz elementli XML kullanılır. Yeni hardening testleri yanlış kök retlerini ayrıca sınar.
- 23 hardening unittest metodu, bazıları birden çok subtest içerir. Geçici XML kullanılır; yeni kalıcı fixture yok.

## 2. Dosya mimarisi

`tests/xml_common.py`: güvenli parser, QName kontrolü, XML string-value, token normalizasyonu, tekrar eden referanslar, DMMM semantik kontrolleri. `validate.py`, `validate_mldg.py` ve `impact_analysis.py` aynı yardımcıları kullanır. XSD key/keyref mekanizmaları değişmez; Python daha karmaşık kuralları denetler.

## 3. Doğrulama sonuçları

Python 3.13.5, lxml 6.1.1. Ana XML geçerli. Mevcut testler: 276/276 domain, 43/43 etki analizi, 3/3 DMMM/import, 15/15 orijinal DMMM. Yeni hardening testleri: 23/23. Toplam 360/360 (örtüşen kontroller bulunur). Önceki 16 audit probe ayrıca tekrar çalıştırıldı: 16/16 hedefle uyumlu; bazı hedefler bilinçli kapsam sınırlarıdır, dolayısıyla 16'yı ayrı özgün test toplamına eklemiyoruz. Dataset JSON raporu eski örnek ile eşleşir. Üç ana teslim dosyası orijinal ZIP ile byte-identical; iki standalone DMMM örneği güncellenmiştir. 13 eski negatif XML aynen korunur.

## 4. Açık kalan kararlar ve final çalışmaları

- F07: DIRECT için nullability eşitliği zorunlu değil (nullable özelliğinin değişmesi doğrudan veri kopyasını her zaman bozmaz; veri doğrulaması ayrı). F08: aktif politika yoksa eğitim onayı zorunlu değil. F09: yalnız mapping dönüşüm mantığının değişmesi dataset diff kapsamı dışında. Bunlar bilinen sınırlar; yeni kapsam kararı olmadan sessizce değiştirilmez.
- F11/F12: RC1 dağıtım paketinde .venv, .git, macOS artıkları, cache yok. Eski 13 fixture, iki README ve tarihsel kopyalar şimdilik korunur. README'lerdeki iki bilinen yanlış referans düzeltildi. Finalde dinamik DMMM testleri, birleştirilmiş README ve duplicate dosya temizliği.
- 8 DMMM ve 15 MLDG entity için ayrı UML, 21 gereksinim izlenebilirlik matrisi, final test raporu ve teslim düzeni sonraki aşama.
- F14: gerçek CSV kalite ölçümü henüz yok; metadata pay/payda tutarlılığı test edilir. Tam ISO/TSE normatif uygunluğu ve gerçek model performansı iddia edilmez.

## 5. Yerel kullanım

Kök klasörde `source .venv/bin/activate`; `python tests/validate_mldg.py`, `python tests/run_tests.py`, `python tests/test_impact_analysis.py`, `python tests/check_core_import.py`, `python tests/validate.py`, `python tests/test_hardening.py`. Ana validator mesajı `OK: XSD and v1.0-rc1 semantic checks passed`. Yeni dependency yok. XSD şema sürümleri değişmedi; RC1 semantik profil sürümüdür.

## 6. Audit probe çıktısı

```text
MATCH | A01 blank standalone DMMM definition | expected=SEMANTIC actual=SEMANTIC | DMMM-SEM: DMMM blank definition: GlobalEntityDescription
MATCH | A02 whitespace standalone DMMM reference | expected=OK actual=OK | Validated with XSD and supplementary business rules
MATCH | A03 blank embedded DMMM definition, correct hash | expected=SEMANTIC actual=SEMANTIC | BR-05: DMMM blank definition: GlobalEntityDescription
MATCH | A04 whitespace embedded DMMM reference | expected=OK actual=OK | XSD and v1.0-rc1 semantic checks passed
MATCH | A05 standalone DMMM DOCTYPE | expected=XML actual=XML | DOCTYPE not allowed
MATCH | A06 future snapshot for historical training (proposed temporal rule) | expected=SEMANTIC actual=SEMANTIC | RC1-LC-01: DS_V1: snapshot S1 created after dataset
MATCH | A07 DIRECT nullability change (review boundary) | expected=OK actual=OK | XSD and v1.0-rc1 semantic checks passed
MATCH | A08 training without policy (documented optional policy) | expected=OK actual=OK | XSD and v1.0-rc1 semantic checks passed
MATCH | A09 mapping transformation only (documented limitation) | expected=NOT_DETECTED actual=NOT_DETECTED | XSD and v1.0-rc1 semantic checks passed
MATCH | A10 regenerated JSON equality | expected=EQUAL actual=EQUAL | semantic JSON equality
MATCH | A11 DMMM root accepted as domain | expected=XML actual=XML | Invalid document root: expected {https://example.org/mldg-mm}MLDGMetadata, got {https://example.org/dmmm}DMMMMetadata
MATCH | A12 invalid DMMM semantics accepted as domain | expected=XML actual=XML | Invalid document root: expected {https://example.org/mldg-mm}MLDGMetadata, got {https://example.org/dmmm}DMMMMetadata
MATCH | A13 comment within domain reference | expected=OK actual=OK | XSD and v1.0-rc1 semantic checks passed
MATCH | A14 comment within correct numerator | expected=OK actual=OK | XSD and v1.0-rc1 semantic checks passed
MATCH | A15 comment within DMMM reference | expected=OK actual=OK | Validated with XSD and supplementary business rules
MATCH | A16 incorrect ratio accepted due to comment | expected=SEMANTIC actual=SEMANTIC | BR-11: QA_COMP_002: MeasuredValue must equal ratio rounded HALF_UP to 6 places
16/16 audit expectations matched; 0 deviations (including proposed profile rule)
```

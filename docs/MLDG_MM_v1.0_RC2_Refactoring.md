# MLDG-MM v1.0-RC2 — Project & Test Refactoring

## Amaç ve kapsam

RC1 (son gönderilen proje + doğrulanmış yama) temel alınmıştır. RC2 bir paket/test organizasyonu sürümüdür; üç ana teslim dosyası, 23 entity, semantik kurallar ve analiz algoritması değiştirilmemiştir. XSD sürümleri 0.4.1 ve 0.5, doğrulama profili v1.0-rc1 olarak kalır. Kullanıcının RC1 için bildirdiği yerel sonuç 360/360'dür; RC2 yerel doğrulaması ayrıca yapılmalıdır.

## DMMM test dönüşümü

`tests/test_dmmm.py` iki mevcut geçerli XML'den XPath ile hedeflenmiş mutasyonlar üretir; `TemporaryDirectory` ile temizler. Hedef sayısı kontrol edilir; XSD hatasında son hata yerine tüm hata günlüğünden beklenen kısıt/eksik alan aranır, semantik hatada tam mesaj karşılaştırılır. `validate.py` aynı komut olarak korunur; yeni test modülüne delegasyon yapar. Hardening testindeki eski dosya referansı dinamik üretime taşınmıştır.

| Eski fixture | Yeni mutasyon | Beklenen katman / neden |
|---|---|---|
| Invalid_CardinalitySemantic.xml | DependentCardinalityMinimum=200 | SEMANTIC / min exceeds max |
| Invalid_DomainValueCheckSemantic.xml | NONNEGATIVE_DECIMAL'a yalnız ValueCheckingEntityIdentifier ekle | XSD / ValueCheckingAttributeIdentifier eksik |
| Invalid_DuplicateEntity.xml | ORDER kimliği CUSTOMER olur | XSD / EntityKey (ek ilişki hatası da oluşur) |
| Invalid_MissingAttribute.xml | ORDER'ın iki Attribute öğesini kaldır | XSD / Attribute eksik |
| Invalid_MissingOwner.xml | DataModelOwner kaldır | XSD / DataModelOwner eksik |
| Invalid_PartialValueCheck_XSD.xml | ID_DOMAIN value-check attribute kaldır | XSD / ValueCheckingAttributeIdentifier eksik |
| Invalid_UnknownAttributeSemantic.xml | Model attribute=missing_feature | SEMANTIC / model attribute missing |
| Invalid_UnknownDomain.xml | total_spending domain=NOT_EXISTS | XSD / AttributeToDomain |
| Invalid_UnknownModel.xml | DataModelEntity model=UNKNOWN_MODEL | XSD / ModelEntityToModel (ek membership hatası da oluşur) |
| Invalid_UnknownModelEntity.xml | DataModelAttribute entity=ORDER | XSD / ModelAttributeToModelEntity |
| Invalid_UnknownRelationshipEntity.xml | DependentEntityIdentifier=INVOICE | XSD / RelationshipToDependent |
| Invalid_UnknownType.xml | NONNEGATIVE_DECIMAL type=UNKNOWN | XSD / DomainToType |
| Invalid_UnknownValueCheckingAttribute.xml | ID_DOMAIN value-check attribute=bogus | SEMANTIC / value-check attribute missing |

RC1'in gerçek 13 fixture'ı ile RC2'de üretilen 13 fixture'ı aynı RC1/RC2 validator üzerinde eşleştirdim. Her çiftte kabul/ret, katman ve XSD hata tipleri ile mesajlarının **tam listesi** (dosya yolu/satır hariç) ya da tam semantik hata mesajı eşleşti (13/13). XML'ler byte düzeyinde aynı değildir: yeni örnekler RC1'de düzeltilen ORDER_ID_DOMAIN ve açıklamaları içerir. Eski isimde Semantic yazması katmanı belirlemez. İki eksik value-check testi ayrı mutasyonlar olarak korunmuştur.

## Merkezi çalıştırma

`python tests/run_all.py` mevcut Python yorumlayıcısı ile altı komutu çalıştırır; çıkış kodu ve beklenen özet sayısını denetler. Çalışma dizininden bağımsızdır. Hata olduğunda sıfır olmayan çıkış kodu ve başarısız paketlerin özeti üretilir. Ana XML kontrolü toplam 360'a eklenmez; bazı kapsamlar örtüşür. Rapor `tests/final_test_results.txt` altında ayrıntılı çıktılarla saklanır. Eski ayrı raporlar komut çalıştırıldığında yeniden oluşur; temiz ZIP'te sadece birleşik rapor tutulur.

| Paket | Sonuç |
|---|---:|
| Domain regresyon | 276/276 |
| Impact Analysis | 43/43 |
| DMMM import | 3/3 |
| DMMM testleri | 15/15 |
| RC1 hardening | 23/23 |
| Toplam | 360/360 |

Ana XML de başarılıdır. Kullanılan ortam Python 3.13.5, lxml 6.1.1. 13 negatif XML temiz kopyadan kaldırıldıktan sonra bütün testler yeniden çalıştırılmıştır. Ana üç dosya, iki standalone XML, analiz, domain validator ve domain testleri RC1 ile byte düzeyinde aynıdır. Dataset etki analizi JSON çıktısı v0.6 canonical örneğiyle byte düzeyinde eşleşir.

## Güvenli yerel güncelleme

1. RC1 proje klasörünün yedeğini veya Git commit'ini al. Yama ZIP'i içindeki dosyaları aynı konumlara kopyala. Mevcut `.gitignore` varsa kişisel kuralları koruyarak birleştir. Eski `.venv` ve `.git` klasörünü silme.
2. `source .venv/bin/activate` ve `python tests/run_all.py` çalıştır. 360/360 beklenir. Bu aşamada eski fixture'lar bulunsa bile yeni çalıştırıcı onları kullanmaz.
3. Aşağıdaki 16 dosyayı yalnızca yedeğe aldıktan, yerel içeriğinin RC1 karşılığıyla veya aşağıdaki hash'lerle eşleştiğini doğruladıktan sonra proje kökünden kaldır. Kendi değişikliklerin varsa koru/arşivle. `DMMM_Core_v0_4.xsd` yerine sabit `DMMM_Core.xsd` kalır; root `impact_report.json` yerine `docs/MLDG_MM_v0.6_Example_Impact.json` kalır; `MLDG_MM_README.md` yerine birleşik README kalır. Yama otomatik silme yapmaz.
4. `python tests/run_all.py` tekrar çalıştır, 360/360 ve fixture klasörü/negatif XML üretilmediğini kontrol et. `python impact_analysis.py --json impact_report_rc2.json dataset DS_V1 DS_V2` ile örnek raporu karşılaştırabilirsin. Aynı dosya varsa yeni ad kullan.

### RC1 kaldırma adayları ve SHA-256

| Yol | RC1 SHA-256 |
|---|---|
| `tests/Invalid_CardinalitySemantic.xml` | `924616f57e5e17d6eeb686856b87c59b15a03ae9114c9b4a1bc90baa991b2017` |
| `tests/Invalid_DomainValueCheckSemantic.xml` | `625b3afdf326607babd5362194cc3e52d083afd1a650085748a0816786ee2e1d` |
| `tests/Invalid_DuplicateEntity.xml` | `84fd79df3b64c1af6d8d8aa15b7772228f5d943b95d8903b2f567e1aa9896a06` |
| `tests/Invalid_MissingAttribute.xml` | `0322791eff5388b10484dc835f9d88f5000eded14e44370c3acf068c33c3037a` |
| `tests/Invalid_MissingOwner.xml` | `d66585ebc1f944f00681165858483c9a20e77c80e3edec5ac8d5537baf56ac98` |
| `tests/Invalid_PartialValueCheck_XSD.xml` | `afd5a9fbd24778c855e68912058655c9abe017aa1ae4a5429de6980f51b9d782` |
| `tests/Invalid_UnknownAttributeSemantic.xml` | `afa77726b02128bba8f922bfa9f48325ad5561b21b89d116b3975c6cc77685a8` |
| `tests/Invalid_UnknownDomain.xml` | `7c6527f830b6078acbc038035254d427cfacb1f914d21ab62f2fdbc484734133` |
| `tests/Invalid_UnknownModel.xml` | `fbb5bf4d7f3a13534672dc70ba9605a29474e699a0b09461070bb21e5e6fd7fb` |
| `tests/Invalid_UnknownModelEntity.xml` | `8ff34fd5e39345f4860ab29b397249436bfa5bdfcf84238b61675498d88722cf` |
| `tests/Invalid_UnknownRelationshipEntity.xml` | `b0869f04a7383969223f0ed932905cef4e8192c0f73a550ebb8118e75d200a51` |
| `tests/Invalid_UnknownType.xml` | `e04625b41440568f946370ebc06442846b8782d317fe8b715af31d6b7e4b493c` |
| `tests/Invalid_UnknownValueCheckingAttribute.xml` | `15de4bec805ba8976dc56b08df7a44c4a379e7faccf7ef8c26e695d7784fcc4f` |
| `DMMM_Core_v0_4.xsd` | `3105fc48ef3f1aa894db8e33eee3c2b64a3b2d6de487a4a4df4a4f0a4c6e4534` |
| `impact_report.json` | `ca3384eb9b380c75f31c0e7e87d423f2e4f0fb64433123ba60c71b6585605693` |
| `MLDG_MM_README.md` | `617f140e345cf31b5655de1011e08553fa1298fff9731eabce72a8c58d381301` |

### Korunan üç teslim dosyası

| Yol | RC1 = RC2 SHA-256 |
|---|---|
| `DMMM_Core.xsd` | `3105fc48ef3f1aa894db8e33eee3c2b64a3b2d6de487a4a4df4a4f0a4c6e4534` |
| `MLDG_MM.xsd` | `6535424998da7c7b5b5c647f58d3f72efb4520adf8fc185ecd1a2ad92ac2464d` |
| `MLDG_MM_Example.xml` | `2ae43efdde341f89a4b1b5fc8d2890d595e4408bf2f1b698edebf52a4cab23bc` |

## Paket düzeni ve açık işler

Tam ZIP, `.venv`, `.git`, cache, macOS artıkları, 13 eski negatif XML, yinelenen XSD/JSON, eski ikinci README ve yeniden üretilebilir ayrı test raporlarını içermez. `.gitignore` yeni geçici dosyaları kapsar; daha önce Git tarafından izlenen dosyaları kendiliğinden untrack etmez. Geçmiş dokümanlar korunmuştur; eski dosya isimleri tarihsel bağlamdadır. README güncel kullanımın tek kaynağıdır. Patch ZIP yeni/güncellenmiş dosyaları içerir; silme adımı manuel yapılır. Final UML, 21 gereksinim matrisi, v1.0 teslim incelemesi ve akademik rapor/sunum ayrı aşamalardır. Tam standart uygunluğu, gerçek CSV ölçümü ve gerçek pipeline enforcement kapsam dışı; RC1'de belirtilen sınırlılıklar değişmedi.

# MLDG-MM — Aşama 2: DMMM Standards Alignment

**Tarih:** 12 Aralık 2026  
**Doküman sürümü:** 1.0  
**İncelenen çekirdek:** DMMM Core v0.4.1 (XSD 1.0)  
**Önceki aşama:** [Standards_Analysis.md](Standards_Analysis.md)  
**Durum:** Kavramsal eşleştirme ve boşluk analizi tamamlandı; teknik iyileştirmeler tasarım/backlog olarak belirlendi. Tam normatif uygunluk değerlendirmesi yapılmadı.

## 1. Amaç ve yöntem

Bu aşama, Guy Tozer'ın Appendix B'den seçilen sekiz DMMM varlığının ISO/IEC 11179 ve diğer Aşama 1 standartları açısından değerlendirilmesini amaçlar. Amaç yeni kavramları mekanik olarak eklemek değil, mevcut yapıyı koruyarak eksik gereksinimleri doğru katmana yerleştirmektir.

İncelenen proje dosyaları: `DMMM_Core.xsd`, `DMMM_Core_v0_4.xsd`, `DMMM_Valid.xml`, `DMMM_Valid_With_ValueCheck.xml`, `validate.py`, `README.md`, `Data_Model_Baglantilari_Aciklama.md`, `Tasarim_Kararlari_ve_Tests.md`, `UML_XSD_Uyumluluk_ve_Sinirlar.md`, `Standards_Analysis.md`. İki XSD dosyasının içeriği birebir aynıdır; şema sürümü 0.4.1 ve namespace `https://example.org/dmmm`'dir. Tozer kitabının basılı s. 217–245 (PDF 228–256) ve ilgili önceki analizleri esas alınır.

Standart kanıtları: ISO resmî katalogları, 11179-31 erişilebilir ön izleme §3.1–3.25, W3C PROV-DM ve XSD dokümanları, Ulusal Veri Sözlüğü kamu dokümanı. Tam ISO normatif metinleri/uygunluk şartları erişilebilir olarak doğrulanamadığından madde bazlı tam uygunluk iddiası yoktur. ISO 11179-3:2023/Amd 1:2026 eşleştirme eki mevcut, ancak bu kapsamda uygulanmıyor. Eşleştirmeler proje yorumudur; ISO'nun resmî dönüşüm tablosu değildir.

Karar kategorileri: **KORU** (mevcut yapıyı kullan), **İYİLEŞTİR** (sınırlı çekirdek/doğrulama değişikliği), **GENİŞLET** (ihtiyaç kanıtlanırsa yeni genel veya domain kavramı), **DOMAIN** (MLDG-MM katmanına bırak), **KAPSAM DIŞI** (bu sürümde uygulanmayacak). Gereksinim durumları, yerel proje gereksinimlerinin karşılanmasını anlatır; ISO uygunluk yüzdesi değildir.

## 2. Mevcut çekirdek envanteri

| Entity | XSD tipi | Kimlik kapsamı | Zorunlu alanlar ve temel ilişkiler |
|---|---|---|---|
| ENTITY | EntityType | EntityIdentifier | GlobalEntityDescription; 1..* Attribute |
| ATTRIBUTE | AttributeType | EntityIdentifier + AttributeIdentifier | GlobalAttributeDescription; DomainIdentifier; üst ENTITY'den kimlik alınır |
| ATTRIBUTE TYPE | AttributeTypeDefinition | AttributeTypeIdentifier | AttributeTypeDescription |
| DOMAIN | DomainType | DomainIdentifier | DomainDescription; AttributeTypeIdentifier; opsiyonel birlikte bulunan value-check entity/attribute çifti |
| DATA MODEL | DataModelType | DataModelIdentifier | DataModelDescription, DataModelOwner |
| DATA MODEL ENTITY | DataModelEntityType | DataModelIdentifier + EntityIdentifier | İki referans; açıklama opsiyonel |
| DATA MODEL ATTRIBUTE | DataModelAttributeType | DataModelIdentifier + EntityIdentifier + AttributeIdentifier | Model-entity üyeliği; global attribute; açıklama opsiyonel |
| RELATIONSHIP | RelationshipType | DominantEntityIdentifier + DependentEntityIdentifier + RelationshipIdentifier | İki uç, verbal phrase, açıklama, dependent min, dominant min; dependent max opsiyonel |

Şemada 7 xs:key, 8 xs:keyref ve ENTITY içinde 1 xs:unique bulunur. ATTRIBUTE kimliği üst varlığa göre yereldir. Root altında AttributeType, Domain ve Entity koleksiyonlarının her biri en az bir kayıt içerir; diğer dört koleksiyon opsiyoneldir. Python gerçek entity.attribute üyeliğini, value-check çiftinin gerçek hedefini ve dependent min/max tutarlılığını denetler. Anahtarlar tek DMMMMetadata belgesi/kapsamı için geçerlidir. XML teknik kimlikleri Tozer'ın iş anahtarı IDENTIFIER varlığının yerine geçmez.

## 3. ISO/IEC 11179: kavramsal fark ve ortaklık

11179-3 §6–11 kayıt öğelerinin çekirdeği, kimlik, ad/tanım, kayıt, sınıflandırma ve eşleştirme konularını ayırır. 11179-30 tam registry gerekmeyen durumda temel nitelik yaklaşımını sunar. 11179-31 §3.1–3.25 anlamsal ve temsil düzeyleri arasındaki farkı gösterir. 11179-33 veri kümelerinin kayıt metadata'sı, köken ve değerlendirmeleri ile ilgilidir. 11179-6 kayıt süreçlerine referanstır.

| 11179 kavramı | DMMM ile bağlantısı | Sınırlama |
|---|---|---|
| Object Class | ENTITY | DMMM kurumsal veri varlığı tanımı; tam ISO sınıfı değil |
| Property | ATTRIBUTE'un özellik anlamı | ATTRIBUTE ayrıca domain referansı taşıyor |
| Data Element Concept (DEC) | ENTITY + ATTRIBUTE'un anlamı | DMMM ATTRIBUTE kimliği anlam ve temsili tek kayıtta bağlıyor |
| Conceptual Domain (CD) | DOMAIN açıklamasının anlamsal kısmı | Ayrı CD ve value meaning kayıtları yok |
| Value Domain (VD) | DOMAIN | İzin verilen temsil değerleri doğal dilde, makinece uygulanabilir değil |
| Datatype | ATTRIBUTE TYPE ile ilişkili | NUMBER/TEXT genel tür; somut fiziksel tip veya datatype scheme değil |
| Data Element (DE) | ATTRIBUTE ve DOMAIN bağlantısı | Aynı anlamın birden çok temsilini ayrı kayıtlarla ifade eden ISO yapısı yok |
| Registry item | Genel metadata kaydı | DMMM kayıtları var, ortak kayıt yönetimi sınıfı yok |
| Dataset registration | MLArtifact/Dataset adayları | DATA MODEL ile fiziksel dataset eşdeğer değil |
| Model registration (11179-35; ek referans) | DATA MODEL | Kavramsal ilişki; tam kayıt metamodeli değil |

Örnek (yerel tasarım): `CUSTOMER.total_spending`, müşterinin belirli dönemdeki toplam harcaması anlamını taşır. DEC aynı kalsa bile bir fiziksel sütun DECIMAL(12,2), diğeri tam sayı kuruş veya metinsel aktarım olabilir. Değer anlamı ile kodlama birbirinden ayrılmalıdır; bir dönüşümün birimi, hassasiyeti ve kullanım uyumluluğu ayrıca tanımlanmalıdır. DMMM global ATTRIBUTE'un tek DOMAIN bağlantısı mevcut olduğu için bu ayrım tam olarak temsil edilemez. ML tarafında somut dataset sütun temsili ve kaynak eşleştirmesiyle ilk kullanım karşılanabilir. İleride birden çok uygulama alanında genel temsil yönetimi gerekiyorsa çekirdek genişletme yeniden değerlendirilir.

## 4. Sekiz entity için ayrıntılı analiz

### 4.1 ENTITY — KORU + İYİLEŞTİR

**Tozer:** s. 230–232; ortak özellikleri olan varlık sınıfı, en az bir ATTRIBUTE, bağlama göre birden fazla DATA MODEL ENTITY. IDENTIFIER ve diğer ertelenmiş ilişkiler tam Appendix B kapsamı dışında kalır.

**Mevcut:** `EntityIdentifier`, `GlobalEntityDescription` ve 1..* `Attribute`; EntityKey ile benzersizlik. 11179-3 kimlik ve anlamsal tanım, 11179-31 Object Class ile kavramsal bağlantı.

**Boşluk:** Kimlik belge içinde benzersiz; açıklama `xs:string` olduğu için boş/yalnız boşluk olabilir. Adlandırma kuralları, kayıt otoritesi ve sürüm geçmişi yok. Kimlik açıklama ile eşdeğer değil; ID değişimi referansları kırabilir.

**Karar:** ENTITY'yi yeniden adlandırma, ObjectClass adlı kopya entity ekleme. Anlamlı global açıklama kuralı, tutarlı kimlik karşılaştırması ve kimliklerin kararlılığı için yerel politika oluştur. XML dışı global kimlik/registry gerekirse ileride değerlendir. MDR-01/02/03.

### 4.2 ATTRIBUTE — KORU + DOMAIN

**Tozer:** s. 217–220; bir ENTITY'ye ait özellik ve tam bir DOMAIN ile sınırlandırılır. Aynı global nitelik birden çok model bağlamında yer alabilir.

**Mevcut:** `AttributeIdentifier`, `GlobalAttributeDescription`, `DomainIdentifier`. Üst ENTITY bağlamı ve `AttributeIdentifierUniqueWithinEntity` ile kimlik; AttributeToDomain ile referans kontrolü.

**Standart farkı:** Property, DEC ve DE ayrımı mevcut ATTRIBUTE'ta tam ayrıştırılmamıştır. Örneğin `total_spending` anlamı değişmeden fiziksel format değişebilir. Bir ATTRIBUTE'un modelde temsil edilmesi gerçek eğitimde kullanıldığı anlamına gelmez.

**Karar:** ATTRIBUTE'u Tozer anlamında koru. Kaynak niteliğin `(EntityIdentifier, AttributeIdentifier)` çiftiyle; bağlamsal kullanımın `(DataModelIdentifier, EntityIdentifier, AttributeIdentifier)` üçlüsüyle referanslanmasını şart koş. ML dataset sütunu, fiziksel tip ve gerçek işlem kullanımı domain katmanında ayrı kayıtlar olsun. Metadata tanımının değişmez geçmiş sürümlerine erişim sağla (bkz. §6). MDR-01/02/03/05, PR-03, IA-01.

### 4.3 ATTRIBUTE TYPE — KORU + DOMAIN

**Tozer:** s. 227–228; iş bağlamından bağımsız genel tür kısıtları. DOMAIN ve ATTRIBUTE ile ilişkili.

**Mevcut:** `AttributeTypeIdentifier`, `AttributeTypeDescription`; örnek NUMBER, TEXT. DOMAIN üzerinden ATTRIBUTE türü türetilir. Bağımsız doğrudan type referansı eklenmemiştir.

**Boşluk:** NUMBER, decimal ve integer ayrımını tek başına ifade etmez. `xs:string` gibi XML schema tipleri metadata alanının tipidir, gerçek kaynak sütununun tipi değildir.

**Karar:** NUMBER/TEXT gibi genel kategorileri koru. Somut tip, tip sistemi/şema ve gerekiyorsa precision/scale/length bilgilerini dataset alanı temsilinde tanımla. Örnek XML'de tip bilgisi daha açık yazılabilir; ancak fiziksel temsil ile genel type kavramını birbirine karıştırma. MDR-03/04, IA-01.

### 4.4 DOMAIN — KORU + İYİLEŞTİR/DOMAIN

**Tozer:** s. 228–230; ATTRIBUTE'un değer kümesini sınırlar, tam bir ATTRIBUTE TYPE'a bağlıdır; izin verilen değerler isteğe bağlı bir başka ATTRIBUTE'un değerlerinden belirlenebilir.

**Mevcut:** `DomainIdentifier`, `DomainDescription`, `AttributeTypeIdentifier`, opsiyonel `ValueCheckingEntityIdentifier` ve `ValueCheckingAttributeIdentifier` çifti. XSD DOMAIN→TYPE ve value-check ENTITY; Python gerçek ATTRIBUTE eşleşmesini denetler.

**Standart farkı:** 11179-31 §3.13–3.19 değer temsili ile anlamı ayırır; listelenen veya açıklama/kural ile belirlenen değer alanları mümkündür. Mevcut DOMAIN doğal dil tanımı taşır, değer aralığına veya gerçek veri değerlerine makinece kısıt uygulamaz. `NONNEGATIVE_DECIMAL` adının varlığı negatif değerleri reddetmez. Value-check hedefinin varlığı da izin verilen gerçek değer listesinin doğruluğunu ispatlamaz.

**Karar:** DOMAIN'i yeniden adlandırma, ayrı ValueDomain sınıfını aynı amaçla kopyalama. Açıklamayı netleştir (`ID_DOMAIN` pozitif kimlik açıklaması ile TEXT tipini tutarlı hale getir; gerekiyorsa farklı domain tanımları kullan). Örnek değer aralığı, null politikası ve somut formatı ML alan temsili/QualityRule üzerinden ifade et; DOMAIN referansını koru. Global makinece çalıştırılabilir değer kısıtları birden çok domain için zorunlu olursa çekirdekte opsiyonel ValueDomainConstraint değerlendir. Value-check kaynağı için örnek kod kümesi (ör. DEPARTMENT.department_code) ileride daha anlaşılır olabilir. MDR-04, DQ-01/02.

### 4.5 DATA MODEL — KORU + DOMAIN

**Tozer:** s. 220–221; kurumun belirli faaliyetleri için sınırlı veri görünümü, model sahibi kodu. Appendix A ve Chapter 9 genel model ile bağlamsal model uyumluluğunu destekler.

**Mevcut:** `DataModelIdentifier`, `DataModelDescription`, `DataModelOwner` zorunlu. Örnek ML_PURCHASE_DATA, DATA_SCIENCE_TEAM. Owner bir token; ayrı sorumlu kayıtlarına referans denetimi yok. Tozer'ın sahibi bir kişi kodu örneğine karşılık burada takım kodu seçilmiştir; yerel uyarlama.

**Boşluk:** DATA MODEL fiziksel dataset veya eğitilmiş ML modeli değil. Sürüm, onay durumu, owner atama tarihi yok. 11179-33 dataset kaydına doğrudan eşdeğer değil; 11179-35 model kaydıyla daha yakın tematik ilişki var (ek referans, tam metin incelenmedi).

**Karar:** DATA MODEL ve owner alanını koru. Dataset ve trained model için ayrı MLArtifact; kayıt yaşam döngüsü ve sorumluluk ilişkileri domain katmanında. DataModelOwner ile ResponsibleParty arasında açık eşleştirme/tekrar etmeme kuralı geliştir. MDR-05/06/07, GOV-01.

### 4.6 DATA MODEL ENTITY — KORU

**Tozer:** s. 223–224; global ENTITY'nin tek DATA MODEL bağlamındaki temsili. Açıklama bağlamsal ve opsiyonel.

**Mevcut:** model ve entity kimliği, opsiyonel açıklama; ModelEntityKey, iki keyref. Var olmayan model veya varlığa üyelik reddedilir.

**Standart bağlantısı:** bağlamsal tanım ve model kaydı yaklaşımı; 11179-31'de birebir aynı sınıf olduğu varsayılmaz. Bu entity fiziksel tablo, dataset veya MLContext yerine geçmez.

**Karar:** mevcut iki referans ve çokluklar korunur. Snapshot bağlamı domain seviyesinde yönetilir. MDR-01/02/03, XSD-02.

### 4.7 DATA MODEL ATTRIBUTE — KORU + DOMAIN

**Tozer:** s. 222–223; global niteliğin tek modeldeki yorumu/kullanım kapsamı. Bağlamsal açıklama, global açıklamayı tamamlar.

**Mevcut:** üçlü kimlik ve opsiyonel açıklama. ModelAttributeToModelEntity keyref mevcut üyeliği, Python gerçek ENTITY.ATTRIBUTE hedefini doğrular.

**Boşluk:** fiziksel veri kümesi alanı, dönüşüm, sürüm, çalışma zamanı kullanımı yok; 11179-31'in temsil ayrımı ve PROV/MLMD lineage gereksinimleri için yeterli değil.

**Karar:** DATA MODEL ATTRIBUTE'u değiştirme; DatasetMapping ve AttributeUsage (aday) üzerinden sırasıyla alanın veri kümesindeki karşılığını ve gerçekleşmiş eğitim kullanımını ayrı modelle. Bir DATA MODEL ATTRIBUTE'un varlığından eğitim kullanımı türetme. Kaynak alanı silme/değiştirme eski snapshot bağlantısını kırmamalı. MDR-03, PR-03, IA-01.

### 4.8 RELATIONSHIP — KORU (kısmi)

**Tozer:** s. 236–239; iki ENTITY arasındaki iş ilişkisi ve kardinalite metadata'sı. Dominant/dependent uçlar ve üçlü kimlik. s. 238'de tek FOREIGN IDENTIFIER zorunludur.

**Mevcut:** iki entity keyref, ilişki kimliği, verbal phrase, açıklama ve üç kardinalite alanı; Python dependent minimum <= maximum kontrol eder. Maksimumun boş bırakılması sınırsız anlamına gelir (yerel karar). Örnek CUSTOMER PLACES ORDER, dependent 0..100, dominant min 1.

**Boşluk:** FOREIGN IDENTIFIER, IDENTIFIER ailesi ve DATA MODEL RELATIONSHIP kapsam dışı. Şema gerçek müşteri ve sipariş kayıtlarının çokluklarını kontrol etmez. Dominant max ayrı alan olarak tutulmaz (Tozer temel nitelik listesinde de yoktur). PROV köken ilişkisi, Tozer iş ilişkisiyle aynı değildir.

**Karar:** RELATIONSHIP'i kısmi Tozer temsili olarak koru. ML input/output/derivation için MLEvent ve gerekli köken bağlantılarını ayrı tanımla. FK veya bağlamsal ilişki analizi zorunlu hale gelirse ilgili Tozer entity'lerini yeniden değerlendir. XSD-02, PR-01.

## 5. Diğer standartların çekirdekle sınırı

| Kaynak | DMMM'de yeniden kullanılacak | MLDG-MM'ye aktarılacak | Kapsam dışı |
|---|---|---|---|
| 11179-3/-30/-6 | kimlikler, tanımlar, owner | seçilmiş kayıtlar için sürüm/durum/sorumlu | tam registry, sınıflandırma ve kayıt otoritesi altyapısı |
| 11179-31 | ENTITY, ATTRIBUTE, DOMAIN, ATTRIBUTE TYPE | somut dataset alan temsili ve kaynak eşleştirme | tam CD/DE/VD katalog metamodeli |
| 11179-33 | DATA MODEL ve üyelikleri | dataset artifact, sürüm, köken, kalite değerlendirmesi | bütün kayıt metamodelini kopyalama |
| 5259-2/-3/-4 | DOMAIN anlamı, nitelik hedefi | ölçüt, kural, hedef ve sonuç; kalite işlemleri | tüm kalite ölçümleri; normatif uygunluk iddiası |
| 5259-5 / 38505-1 | DataModelOwner | sorumlu taraf, politika, değerlendirme/karar | gerçek IAM, kurum çapında yönetişim sertifikasyonu |
| 8183 | kaynak veri tanımı | işlem türü, zaman, dataset sürümü, geçmiş | eksiksiz AI sistem yaşam döngüsü platformu |
| PROV-DM | ATTRIBUTE referansları | Artifact/Execution/Event/Agent, gerçek kullanım | Tozer RELATIONSHIP'i provenance ile değiştirmek |
| XSD 1.0 | namespace, tip, root ve key/keyref | import ve bütünleşik referans kontrolleri | XSD ile tüm iş kurallarının çözülebileceği varsayımı |

Ek açıklama: Tozer Appendix A, dar bağlamın genel veri modeliyle çelişmemesini esas alır. Bir ML kalite kuralı global DOMAIN'i daraltabilir; örneğin global 0 ve üzeri harcama, eğitimde 0–100000. Negatif harcamaya izin vermek aynı anlam altında genel kuralla çelişir. Ancak farklı semantik (ör. iade tutarı) ayrı nitelik gerektirebilir. Bu kontrol DMMM v0.4.1'de otomatik değildir.

## 6. Mimari karar kayıtları (ADR)

### ADR-01 — Kaynak çekirdeği sabitle

DMMM_Core.xsd sekiz entity ile kalır. XSD dosyasının version niteliği şema sürümüdür; veri/metadata kayıt sürümü değildir. Yeni sınıf sadece DMMM'nin genel sorumluluğuna ait ise ve örnek gereksinimle kanıtlanırsa eklenir. Şimdilik v0.5 yapısal genişletmesi gerekli görülmedi. Küçük hardening maddeleri ayrı bakım değişikliği olarak önerilir (v0.4.2 aday sürüm; oluşturulmadı).

### ADR-02 — Sürüm ve tarihsel referans

İlk domain tasarımında değişmez DMMM snapshot'ı kullanılmalı. Öneri: domain tarafında `DMMMSnapshotIdentifier` ile paketlenen tek DMMMMetadata belgesi veya dış dosya manifesti; kaynak kayıtların kimliği snapshot + mevcut bileşik anahtarla yorumlanır. Her ML dataset sürümü belirli snapshot'a sabitlenir. Snapshot içeriğinin değiştirilmemesi Git/ayrı dosya/hash gibi süreçlerle veya Python ile denetlenir; salt XSD bunu garanti etmez. Tek birleşik XML her snapshot için bir DMMMMetadata içerirse çapraz snapshot analizinde önceki belgeler ayrıca yüklenir. Birden fazla snapshot aynı XML'e alınacaksa key kapsamı ve referans hedefi yeniden tasarlanmalı. Bu mekanizma tam ISO registry sürüm yönetimi değildir. Aşama 3/4'te kesinleşecek.

### ADR-03 — Anlam ve somut temsil ayrımı

Aday kayıt yapısı (sınıf isimleri kesin değil): dataset alanı, kaynak DATA MODEL ATTRIBUTE referansı, alan adı, datatype scheme + type name, varsa precision/scale/unit, null politikası. DMMM DOMAIN ve ATTRIBUTE TYPE kaynak anlamı ve genel kategori olarak kalır. Bir özellik farklı datasetlerde farklı fiziksel temsillerle yer alabilir. Dönüşüm varsa tanımla. Etki analizi, değişen temsili ve kullanımın beklediği tipi ayrı değerlendirmeli; tür değişimi kesin model bozulması kanıtı değildir.

### ADR-04 — Metadata kayıt yönetimi sınırlı kapsam

Tam registry, her entity'ye RegistrationStatus vb. eklemek veya ortak kalıtım oluşturmak şimdilik gereksiz. Domain seviyesinde seçilmiş kayıtlar için version, durum, sorumlu ve gerekiyorsa tarih bilgileri tanımlanacak. Aday `MetadataRegistration` ancak farklı kayıt türlerinde ortak ihtiyaç ve referans bütünlüğü gösterilirse seçilecek. Yerel kayıt durumları ISO'nun resmî durum listesi olarak sunulmayacak. DataModelOwner metamodeldeki mevcut rolünü koruyacak.

### ADR-05 — Import ve bütünlük

`MLDG_MM.xsd` ayrı namespace (`https://example.org/mldg-mm` önerisi) kullanıp `xs:import namespace="https://example.org/dmmm" schemaLocation="DMMM_Core.xsd"` ile mevcut şemayı yeniden kullanmalı. Sadece ortak `IdentifierType` kullanımı referans varlığını kanıtlamaz. Birleşik belge root'unda gerekirse ortak scope'a uygun key/keyref kurulmalı; iç içe ATTRIBUTE'ın üst kimliği XSD 1.0 XPath kısıtı nedeniyle Python ile çözülebilir. Dış belgeler ve snapshot referansları Python ile kontrol edilmeli. Her referans tipinin hedef kapsamı (global, bağlamsal, artifact, işlem) açık olmalı.

### ADR-06 — Kalite ve yönetişim ayrımı

Kalite kuralı ile ölçüm sonucunu ayrı sakla. Hedef dataset sürümü ve gerekirse alan temsili; sadece global ATTRIBUTE yeterli değil. Eşik, ölçüm birimi ve metot yerel tasarım kararı. Yönetim sonuçları üretir; politika bu sonuçları değerlendirir. Başarısız kalite sonucu otomatik olarak XML'in geçersiz olduğu anlamına gelmez: doğru kaydedilmiş FAIL geçerli metadata olabilir. İzin verilmemesi gereken eğitime APPROVED kararı verilmesi ayrı semantik kural ihlalidir.

## 7. Aşama 1 gereksinimlerinin güncellenmiş matrisi

Aşağıdaki durumlar **mevcut v0.4.1** açısından verilmiştir. 'Mevcut' yerel belirli kapsamda, 'Kısmi' bazı mekanizmalar var, 'Domain' henüz uygulanmadı. DQ-04'ün Aşama 1 açıklamasındaki sürüm bazlı kalite sonucu ve matrisindeki tekrar değerlendirme ihtiyacı birlikte korunur.

| ID | Kaynak | Durum | Kanıt / boşluk | Tasarım kararı ve kabul testi |
|---|---|---|---|---|
| MDR-01 | 11179-3 §7 | Mevcut (belge içi), kısmi geniş kapsam | 7 key, 1 unique, token tip; Python boşluk farkı | Koru; yinelenen kimlik reddi, normalizasyon testi, snapshot kapsamı |
| MDR-02 | 11179-3 §8 | Kısmi | açıklamalar var; zorunlu string boş olabilir | İyileştir: boş global tanım reddi |
| MDR-03 | 11179-31 | Kısmi | ENTITY/ATTRIBUTE anlamı, DOMAIN genel temsil | Domain: aynı anlamın iki fiziksel temsili ayırt edilir |
| MDR-04 | 11179-31 | Kısmi | DOMAIN→TYPE ve ATTRIBUTE→DOMAIN keyref | Koru; gerçek değer uygunluğu için ayrı kalite testi |
| MDR-05 | 11179-3/-6 | Eksik | şema version kayıt sürümü değil | Domain: snapshot ve eski metadata sürümüne erişim |
| MDR-06 | 11179-3/-6 | Kısmi | DataModelOwner var, durum ve kayıtlı taraf denetimi yok | Domain: durum ve geçerli sorumlu bağlantısı |
| MDR-07 | 11179-33 | Domain | DATA MODEL dataset değil | dataset artifact ve sürüm kimliği |
| DQ-01 | 5259-2 | Domain | DOMAIN tanımı ölçüt değil | kalite özelliği + metot, bilinmeyen ölçüt reddi |
| DQ-02 | 5259-2 | Domain | veri kuralları doğal dil | hedef + eşik + operatör; oran için [0,1] |
| DQ-03 | 5259-2 | Domain | ölçüm sonucu yok | 0.98 / 0.99 karşılaştırması FAIL, FAIL kaydı geçerli olabilir |
| DQ-04 | 5259-3/-4 | Domain | kalite geçmişi yok | iki ölçüm ve iki dataset sürümü ayrı tutulur |
| GOV-01 | 38505 / 5259-5 | Kısmi | DataModelOwner | politikaya ve kayıtlı sorumluya referans |
| GOV-02 | 38505 / 5259-5 | Domain | karar kaydı yok | yerel politikaya aykırı APPROVED reddi |
| LC-01 | 8183 | Domain | veri işlem kaydı yok | execution türü ve başlangıç <= bitiş |
| LC-02 | 8183 / 11179-33 | Domain | artifact geçmişi yok | yeni dataset sürümü eski eğitim hedefini değiştirmez |
| PR-01 | PROV-DM | Domain | iş RELATIONSHIP'i provenance değil | geçerli artifact/execution input/output referansları |
| PR-02 | PROV-DM | Domain | owner, işlem sorumlusu değil | execution sorumlusu sorgulanır |
| PR-03 | PROV + yerel DMMM | Kısmi temel, domain eksik | model attribute var; gerçek kullanım yok | mapping + kullanım; kullanılmayan alan doğrudan etki listesinde yok |
| IA-01 | Yerel proje / PROV | Domain | değişiklik karşılaştırması yok | total_spending temsil değişiminde potansiyel model etkisi |
| XSD-01 | W3C XSD 1.0 | Domain | import edilebilir global tip/root mevcut | birleşik XML ile import testi |
| XSD-02 | W3C XSD 1.0 + yerel | Kısmi | DMMM içi keyrefs/Python var | var olmayan domainler arası hedef reddedilir |

## 8. Gerçekleştirilen teknik testler

Mevcut `validate.py` dosyası, orijinal beklenen klasör yapısı (`tests/validate.py` ve üstte XSD/XML) geçici dizinde kurularak doğrudan import edildi; `validate_file()` çağrıldı. XSD ve kaynak XML'ler değiştirilmedi. İki orijinal geçerli XML ile 13 geçici mutasyon denendi. Orijinal `tests/Invalid_*.xml`, test_results.txt ve UML çizim dosyaları bu yüklemede yok; eski test paketinin tamamı çalıştırılmış sayılmaz. Aşağıdaki test adları yerel inceleme için oluşturulmuştur. Sonuçlar bu çalışmada gözlemlendi.

| Test | Girdi/değişiklik | Beklenen davranış (mevcut veya hedef) | Gerçek sonuç |
|---|---|---|---|
| T01 | DMMM_Valid.xml | kabul | OK |
| T02 | DMMM_Valid_With_ValueCheck.xml | kabul | OK |
| T03 | CUSTOMER içinde ATTRIBUTE kopyası | ret | XSD ret |
| T04 | ATTRIBUTE DomainIdentifier=UNKNOWN | ret | XSD ret |
| T05 | DOMAIN AttributeTypeIdentifier=UNKNOWN | ret | XSD ret |
| T06 | DATA MODEL ATTRIBUTE EntityIdentifier=ORDER (üyelik yok) | ret | XSD ret |
| T07 | DATA MODEL ATTRIBUTE AttributeIdentifier=UNKNOWN | ret | SEMANTIC ret |
| T08 | dependent min=101, max=100 | ret | SEMANTIC ret |
| T09 | ValueCheckingAttributeIdentifier=UNKNOWN | ret | SEMANTIC ret |
| T10 | value-check çiftinin attribute alanı kaldırıldı | ret | XSD ret |
| T11 | GlobalEntityDescription yalnız boşluk | hedef: ret | OK — boşluk |
| T12 | EntityIdentifier yalnız boşluk | ret | XSD ret |
| T13 | DATA MODEL ATTRIBUTE ref='  total_spending  ' | hedef: xs:token ile tutarlı kabul | SEMANTIC ret — uyumsuzluk |
| T14 | DataModelOwner=UNKNOWN_OWNER | bugün serbest token; hedef kayıtlı taraf ise ret | OK — gelecekteki yönetişim ihtiyacı |
| T15 | NONNEGATIVE_DECIMAL açıklaması='negative only' | bugün doğal dil; otomatik anlam kontrolü yok | OK — kapsam sınırı |

**Özet:** 2 geçerli kabul; 9 yapısal/semantik negatif örnek beklenen şekilde reddedildi (T03–T10 ve T12); 4 teşhis testi mevcut davranışın sınırlarını gösterdi. Bunları 15/15 başarı diye raporlamıyoruz. T11 ve T13 küçük bakım ihtiyaçları; T14 ve T15 henüz tasarlanmamış işlevlerin sınırları. XML'deki açıklamanın anlamsal doğruluğunu otomatik olarak garanti etmek mümkün değildir.

## 9. Küçük bakım önerileri (henüz uygulanmadı)

1. Zorunlu açıklama/verbal phrase alanları için `NonBlankDescriptionType` (ör. xs:token + minLength=1) veya orijinal whitespace'i korumak isteniyorsa Python `strip()` kontrolü. Opsiyonel bağlamsal açıklamalar için absent ve boş değer politikası belirle. xs:token whitespace normalizasyonu açıklama biçimini değiştirebileceğinden Python seçeneği de uygundur. Regresyon: T11 ve mevcut geçerli örnekler.
2. Python'da bütün kimlik okuma noktalarında XSD token ile aynı normalizasyon. Örnek: `re.sub(r'[ \t\r\n]+', ' ', value).strip(' ') if value is not None else None`. Python `split()` XML whitespace dışındaki karakterleri de ayırabilir; bu nedenle XML whitespace kümesini açıkça kullan. ENTITY, ATTRIBUTE, DATA MODEL ATTRIBUTE, DOMAIN value-check ve gelecekteki referanslarda aynı yordam. Regresyon: T13 kabul; T07/T09 ret.
3. `ID_DOMAIN` açıklaması ve örnek value-check semantiğini netleştir. `NUMBER` ile somut DECIMAL farkını örnek ve dokümantasyonda açık yaz. Bu örnek düzeltmesi zorunlu yeni entity gerektirmez.
4. `Tasarim_Kararlari_ve_Tests.md` v0.4 dönemindeki value-check çift kontrolünü güncel duruma göre düzelt: birlikte bulunma XSD'de, var olan attribute denetimi Python'da; value-check entity ref XSD'de. README test dosyalarının sayısını güncel test paketine göre kontrol et.
5. Test runner'da beklenen ret katmanı ve hata türünü ayrı doğrula; hiç negatif test bulunmadığında bunu bildir; eski testler erişilebilir olduğunda tekrar çalıştır. Kayıt sürüm değişikliği yapmadan önce test setini genişlet.

Bu doküman tek başına XSD/Python değişikliklerini uygulamaz. `DMMM_Core.xsd` ve eski isimli kopyası değiştirilmedi. Aday v0.4.2 ancak bakım uygulandıktan ve testler tekrar çalıştıktan sonra etiketlenmelidir. Aşama 3 kavramsal tasarımı buna paralel başlayabilir; birleşik doğrulama öncesi T11/T13 giderilmelidir.

## 10. Örnek uçtan uca domain hedefi (henüz uygulanmadı)

```mermaid
flowchart TD
    E[ENTITY CUSTOMER] --> A[ATTRIBUTE total_spending]
    A --> D[DOMAIN NONNEGATIVE_DECIMAL]
    D --> T[ATTRIBUTE TYPE NUMBER]
    M[DATA MODEL ML_PURCHASE_DATA] --> ME[DATA MODEL ENTITY CUSTOMER]
    ME --> MA[DATA MODEL ATTRIBUTE total_spending]
    MA --> A
    S[DMMM snapshot v1] --> M
    DS[Dataset v1] --> F[Dataset field decimal 12,2]
    F --> MA
    F --> U[AttributeUsage]
    U --> X[Training execution 001]
    DS -->|input| X
    X -->|output| ML[Purchase Model v1]
    Q[Quality assessment] --> F
    P[Governance policy] --> Q
```

Diyagramda oklar anlatım amaçlı yönlendirmedir; UML çoklukları/gerçek sınıf ilişkileri Aşama 4'te çizilecektir. Dataset alanı somut tip olarak DECIMAL(12,2) ile tutulabilir. Yeni dataset v2 STRING temsil kullanırsa eski training kaydı v1'e sabit kalır. Etki analizi yalnız kullanım ve dönüşüm kayıtlarına dayanarak potansiyel etkilenen modelleri bulur; kesin model performans düşüşü sonucu üretmez. Veri kalitesi ölçümü örneğinde 1000 beklenen değerden 980'i dolu ise 0.98; yerel minimum 0.99 ise FAIL. Bu eşik ISO zorunluluğu değildir.

## 11. Türkiye'deki standart karşılığı ve kaynak kontrolü

Ticaret Bakanlığının 2024 tarihli Ulusal Veri Sözlüğü Projesi s. 7, ISO/IEC 11179 ailesinin TS ISO/IEC 11179 olarak ulusal standartlara kazandırıldığını ve ilgili portal uygulamasını doğrular. Bu kanıt her 2023 bölüm/baskının TSE yürürlük durumunu ayrı ayrı doğrulamaz. Aşama 1'deki 5259 ve 8183 ulusal karşılık adayları için TSE teyidi açık kalır. Standart ailesinin kamu dokümanındaki kullanımı ile projenin TS/ISO uygunluk iddiası ayrıdır.

## 12. Aşama 2 sonucu ve Aşama 3'e aktarım

- [x] Sekiz entity için kaynak, mevcut yapı, standart eşleştirmesi ve boşluk analizi.
- [x] Aşama 1'deki 21 gereksinim için kapsam ve uygulama kararı.
- [x] Mevcut iki geçerli örnek ve ilave negatif/teşhis testleri.
- [x] Genel çekirdek/domain sorumlulukları ve değişiklik kararları.
- [x] Markdown dokümanı.
- [ ] Küçük bakım değişikliklerinin uygulanması ve orijinal test paketinin yeniden çalıştırılması.
- [ ] ISO normatif tam metinleri ve TSE bölüm/baskı teyidi (uygunluk iddiası için gerekli; kavramsal tasarıma engel değil).

**Aşama 3 — MLDG-MM Domain Entity Selection** girdileri:

| Grup | Adaylar | Öncelik / karar |
|---|---|---|
| ML metadata | MLArtifact, MLExecution, MLEvent, MLContext | çekirdek; MLMD kavram analizi |
| Kaynak ve temsil | DatasetMapping / DatasetField, AttributeUsage, snapshot referansı | sütun düzeyindeki izlenebilirlik için birincil |
| Kalite | QualityCharacteristic (enum veya entity), QualityMetric, QualityRule, QualityAssessment | ölçülebilir ve sürüme bağlı kalite |
| Yönetişim | ResponsibleParty, ResponsibilityAssignment, GovernancePolicy, PolicyDecision | DataModelOwner tekrarını önle |
| Yaşam döngüsü | ExecutionType, artifact version/status | öncelikle attribute/enum, gereksiz entity oluşturma |
| Köken ve etki | MLEvent, açık derivation, impact sorgusu/ImpactAssessment | ayrı entity ancak saklama ihtiyacı varsa |
| Kayıt yönetimi | MetadataRegistration veya seçilmiş alanlar | ortak kullanım ihtiyacı kanıtlanırsa |

Aşama 3'te her aday için Definition, Basic Relationships, Basic Attributes, Business Rules, kaynak, gereksinim ID'si ve kabul testi çıkarılacak. Aşama 4'te kardinaliteler ve UML; Aşama 5'te ayrı domain XSD; Aşama 6'da bütünleşik XML/Python testleri. Bir kavramın aday olarak listelenmesi, uygulanmış veya nihai entity olduğu anlamına gelmez.

**Akademik ifade:** Çalışma, Tozer'ın DMMM çekirdeğinin seçilmiş alt kümesini temel alır; ISO/IEC 11179'un metadata tanımlama ve kayıt yaklaşımlarını karşılaştırmalı olarak değerlendirir. Diğer standartlardan türetilen kalite, yaşam döngüsü, yönetişim ve köken gereksinimleri MLDG-MM domain tasarımına aktarılır. Tam ISO/TS uygunluğu veya sertifikasyonu ileri sürülmez.

## 13. Kaynakça ve izlenebilirlik

- Guy V. Tozer, *Metadata Management for Information Control and Business Success*, Artech House, 1999, ISBN 0-89006-280-3. Appendix A s. 213–215; Appendix B s. 217–245; Chapter 9 s. 199–211; Appendix D s. 269–282. Kullanıcının yüklediği PDF.
- [ISO/IEC 11179-1:2023](https://www.iso.org/standard/78914.html), [11179-3:2023](https://www.iso.org/standard/78915.html) §6–11, [2026 Amd 1](https://www.iso.org/standard/89914.html), [11179-30:2023](https://www.iso.org/standard/81743.html), [11179-6:2023](https://www.iso.org/standard/78916.html).
- [ISO/IEC 11179-31:2023](https://www.iso.org/standard/78925.html); [erişilebilir ön izleme](https://cdn.standards.iteh.ai/samples/78925/45944f6f4d0a4b22950d9043eb5309ac/ISO-IEC-11179-31-2023.pdf), özellikle §3.13, §3.21, §3.23, §3.25. Tanımlar özgün Türkçe yorumla özetlenmiştir.
- [ISO/IEC 11179-33:2023](https://www.iso.org/standard/81725.html), [11179-35:2023](https://www.iso.org/standard/81727.html) (model kaydı için destekleyici kaynak).
- ISO/IEC 5259: [Part 1](https://www.iso.org/standard/81088.html), [Part 2](https://www.iso.org/standard/81860.html), [Part 3](https://www.iso.org/standard/81092.html), [Part 4](https://www.iso.org/standard/81093.html), [Part 5](https://www.iso.org/standard/5259-5). Part 2 Annex B tam UML içeriği henüz doğrulanmadı.
- [ISO/IEC 8183:2023](https://www.iso.org/standard/83002.html), [ISO/IEC 38505-1:2026](https://www.iso.org/standard/87195.html) (güncel baskı katalog kaydı; tam metin erişilmedi).
- W3C, [PROV-DM](https://www.w3.org/TR/prov-dm/), [PROV-CONSTRAINTS](https://www.w3.org/TR/prov-constraints/), [PROV-XML](https://www.w3.org/TR/prov-xml/), [XML Schema 1.0 Structures](https://www.w3.org/TR/xmlschema-1/), [Datatypes](https://www.w3.org/TR/xmlschema-2/).
- [T.C. Ticaret Bakanlığı, Ulusal Veri Sözlüğü Projesi, 2024, s. 7](https://strateji.ticaret.gov.tr/data/663dfc6f13b876b26075b596/Ulusal%20Veri%20S%C3%B6zl%C3%BC%C4%9F%C3%BC%20Projesi%2010.05.2024.pdf#page=7); [TSE standart arama](https://intweb.tse.org.tr/).
- [Google ML Metadata](https://www.tensorflow.org/tfx/guide/mlmd) (teknik kaynak, standart değildir; detaylı entity analizi Aşama 3).
- Proje kaynakları: `Standards_Analysis.md`, `DMMM_Core.xsd`, `DMMM_Valid.xml`, `DMMM_Valid_With_ValueCheck.xml`, `validate.py` ve mevcut tasarım dokümanları.

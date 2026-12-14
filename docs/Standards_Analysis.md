# MLDG-MM — Aşama 1: International Standards Analysis

**Tarih:** 11 Aralık 2026 | **Sürüm:** 1.0 (araştırma ve tasarım girdisi)  
**Temel:** Guy Tozer (1999), Appendix B; DMMM Core v0.4.1.  
**Kapsam:** Metadata kayıtları, ML veri kalitesi, veri yaşam döngüsü, yönetişim, köken ve XML doğrulaması.

## 1. Yöntem ve sınırlar

Resmî ISO katalog açıklamaları, erişilebilir ön izlemeler, W3C teknik dokümanları ve Türkiye'deki kamu kaynakları incelendi. ISO standartlarının bütün normatif metinleri okunmuş değildir. Aşağıdaki gereksinimler MLDG-MM için türetilmiş tasarım önerileridir; ISO madde numarası veya belgelendirme kriteri değildir. Ulusal kabul, uluslararası baskı ve EN kabulü birbirinden ayrılır. Bu aşamada mevcut XSD değiştirilmez, testlerin geçtiği iddia edilmez. DMMM–standart boşluk analizi Aşama 2'de tamamlanacaktır.

## 2. Kaynak ve kapsam analizi

| Kaynak | İncelenecek bölüm / konu | Kullanım kararı |
|---|---|---|
| [ISO/IEC 11179-1:2023](https://www.iso.org/standard/78914.html) | Metadata registry genel çerçevesi | Teorik temel |
| [ISO/IEC 11179-3:2023](https://www.iso.org/standard/78915.html) | 6 çekirdek; 7 kimlik; 8 adlandırma ve tanım; 9 kayıt; 10 sınıflandırma; 11 eşleştirme | Ortak kayıt nitelikleri; 2026 eşleştirme eki kapsam dışında |
| [ISO/IEC 11179-30:2023](https://www.iso.org/standard/81743.html) | Tam registry gerekmeyen durumlarda temel metadata nitelikleri | Minimal kayıt yapısı |
| [ISO/IEC 11179-31:2023](https://www.iso.org/standard/78925.html) | Veri elemanı, kavramsal alan, değer alanı | DMMM ile kavramsal eşleştirme |
| [ISO/IEC 11179-33:2023](https://www.iso.org/standard/81725.html) | Dataset kaydı; köken, kalite, kullanım amacına uygunluk ve risk | Dataset metadata tasarımı |
| [ISO/IEC 11179-6:2023](https://committee.iso.org/standard/78916.html) | Kayıt işlemleri | Sürüm, durum ve sorumluluk tasarımına referans |
| [ISO/IEC 5259-1:2024](https://www.iso.org/standard/81088.html) | Terminoloji ve çerçeve | Ortak dil |
| [ISO/IEC 5259-2:2024](https://www.iso.org/standard/81860.html) | Kalite modeli ve ölçümler; 6 kalite özellikleri, 7 uygulama, 8 raporlama; bilgilendirici Ek B UML modeli | Kalite alt modeli için birincil kaynak |
| [ISO/IEC 5259-3:2024](https://www.iso.org/standard/81092.html) | Kalite yönetimi | Ölçüm planı ve düzeltici faaliyetler |
| [ISO/IEC 5259-4:2024](https://www.iso.org/standard/81093.html) | Kalite süreç çerçevesi | İşlem aşamalarında kalite kontrolleri |
| [ISO/IEC 5259-5:2025](https://www.iso.org/standard/5259-5) | Kalite yönetişimi | Politika ve sorumluluk |
| [ISO/IEC 8183:2023](https://www.iso.org/standard/83002.html) | 5 genel görünüm, 6 çerçeve, 7 süreçler | Veri yaşam döngüsü |
| [ISO/IEC 38505-1:2026](https://www.iso.org/standard/87195.html) | Organizasyonel veri yönetişimi; 2017 baskısının yerine | Politika ve hesap verebilirlik |
| [W3C PROV-DM (2013)](https://www.w3.org/TR/prov-dm/) | Entity, Activity, Agent, köken ilişkileri | Lineage ve sorumluluk |
| [W3C PROV-CONSTRAINTS](https://www.w3.org/TR/prov-constraints/) | Köken tutarlılığı | Semantik testlere referans |
| [W3C PROV-XML](https://www.w3.org/TR/prov-xml/) | XML gösterimi, Working Group Note | İsteğe bağlı dışa aktarım; doğrudan import zorunlu değil |
| [W3C XSD 1.0 Structures](https://www.w3.org/TR/xmlschema-1/) / [Datatypes](https://www.w3.org/TR/xmlschema-2/) | Şema, namespace, tip ve kimlik kısıtları | Zorunlu teknik temel |
| [Google MLMD](https://www.tensorflow.org/tfx/guide/mlmd) | Artifact, Execution, Event, Context | ML teknik referansı; standart değil |

## 3. ISO/IEC 11179: kavramsal eşleştirme

| DMMM | İlişkili ISO kavramı | Tasarım notu |
|---|---|---|
| ENTITY | Object Class | Benzer soyutlama; birebir eşdeğerlik yok |
| ATTRIBUTE | Property / Data Element | Global anlam ve temsil ayrımı değerlendirilecek |
| ENTITY + ATTRIBUTE | Data Element Concept | Temsilden bağımsız anlam |
| DOMAIN | Value Domain / Conceptual Domain | İzin verilen değer ile değer anlamı farklıdır |
| ATTRIBUTE TYPE | Datatype | NUMBER gibi kategoriler kesin fiziksel tip değildir |
| DATA MODEL ailesi | Model kapsamı ve kayıt ilişkileri | Doğrudan eşdeğer sınıf varsayılmaz |
| RELATIONSHIP | Kavramsal ilişkiler | Mevcut Tozer ilişkisi korunur |

Öneri: ortak MetadataRegistration yapısını (kimlik, sürüm, durum, tanım, sorumlu) yalnız ihtiyaç duyulan kayıt tipleri için değerlendir. DATA MODEL, fiziksel dataset ve eğitilmiş ML modeli ayrı kavramlar olmalıdır. Dataset kayıtlarında kimlik, sürüm, kaynak eşleştirmesi ve kalite değerlendirmelerine referans bulunması önerilir.

## 4. ISO/IEC 5259: veri kalitesi

5259-2'nin erişilebilir içindekiler bölümü, doğruluk (6.2.1), eksiksizlik (6.2.2), tutarlılık (6.2.3), izlenebilirlik (6.3.5), temsil edicilik (6.5.7) ve zamanında olma (6.5.9) konularını gösterir. Bilgilendirici Ek B bir kalite ölçümü UML çerçevesi içerir; tam diyagram henüz incelenmemiştir. Ön izleme: [ANSI](https://webstore.ansi.org/preview-pages/ISO/preview_ISO%2BIEC%2B5259-2-2024.pdf). 'Validity' projenin domain uygunluk kontrolü olarak kullanılabilir; 5259-2'nin bağımsız resmi kalite başlığı olarak sunulmaz.

| Özellik | Yerel örnek ölçüt | Veri ihtiyacı |
|---|---|---|
| Completeness | Dolu değer sayısı / beklenen değer sayısı | Örnek dataset |
| Accuracy | Güvenilir referansla uyuşan değer oranı | Referans veri |
| Consistency | Belirlenmiş çapraz alan kurallarına uygunluk | Karşılaştırılabilir kayıtlar |
| Traceability | Kaynağı kayıtlı seçili alanların oranı | Lineage metadata |
| Representativeness | Hedef popülasyonla seçilmiş dağılımların karşılaştırılması | Hedef popülasyon bilgisi |
| Timeliness | Belirlenen teslim/gecikme eşiğine uygunluk | Zaman kayıtları |

İlk kapsam: completeness ve domain uygunluğu hesaplanır; lineage referansları denetlenir. Accuracy ve representativeness için veri yoksa sonuç NOT_EVALUATED olmalıdır. Örnek tasarım: QualityCharacteristic → QualityMetric → QualityRule → QualityAssessment. Kuralların hedefi dataset sürümü ve gerekirse attribute eşleştirmesi olmalıdır. Ölçüm zamanı, birim, ölçülen değer, eşik, operatör ve sonuç saklanır. 1000 kayıttan 980 dolu ise 0.98; proje eşiği 0.99 ise FAIL. Sıfır payda için NOT_EVALUATED. Bunlar yerel örnek formül/eşiklerdir; ISO'nun zorunlu eşikleri değildir. XSD metadata yapısını, Python hesaplama ve tutarlılığı denetler.

## 5. ISO/IEC 8183: veri yaşam döngüsü

Standart veri işlemlerini AI sistemi yaşam döngüsü boyunca ele alır; teknoloji dayatmaz. MLDG-MM için yerel işlem kategorileri: ACQUISITION, PREPARATION, VALIDATION, TRAINING, EVALUATION, MONITORING, RETIREMENT. Bunlar standardın birebir enum listesi değildir. MLExecution ile işlemin kimliği, türü, başlangıç/bitiş zamanı ve durumu; MLArtifact ile girdi/çıktı sürümleri; MLEvent ile bağlar temsil edilir. Eski dataset sürümleri korunur. Yaşam döngüsünün zorunlu doğrusal akış olduğu varsayılmaz; tekrar eğitim ve paralel işlemler mümkündür.

## 6. ISO/IEC 38505-1 ve 5259-5: yönetişim

Yönetişim karar ve sorumlulukların belirlenmesi; yönetim ise bunların operasyonel uygulanmasıdır. 38505-1 genel veri yönetişimi, 5259-5 ML/analitik veri kalitesinin yönetişimi için referanstır. Tozer Appendix D'deki JOB ROLE ve RESPONSIBILITY ile birlikte değerlendirilecek adaylar: ResponsibleParty, ResponsibilityAssignment, GovernancePolicy. DMMM DataModelOwner zaten mevcuttur; farklı sorumluluk türleri gerekmiyorsa kopyalanmaz. Örnek: DATA_SCIENCE_TEAM eğitim veri kümesinden sorumlu, kalite politikası minimum completeness 0.99 ister, kalite değerlendirmesi FAIL ise yeniden eğitim için onay verilmez. Son kural proje politikasıdır, ISO'nun doğrudan zorunluluğu değildir. Gerçek erişim kontrolü veya kurumsal uygunluk belgelendirmesi kapsam dışında.

## 7. W3C PROV: köken ve izlenebilirlik

| PROV | MLDG-MM taslak karşılığı |
|---|---|
| Entity | MLArtifact (dataset veya eğitilmiş model sürümü) |
| Activity | MLExecution |
| Agent | ResponsibleParty |
| used(activity, entity) | INPUT MLEvent |
| wasGeneratedBy(entity, activity) | OUTPUT MLEvent |
| wasAssociatedWith(activity, agent) | İşlem sorumluluğu |
| wasDerivedFrom(new, old) | Açıkça bilinen türetme ilişkisi |

Her input-output yolu otomatik olarak gerçek türetme kanıtı sayılmaz. AttributeUsage ve DatasetMapping yerel genişletmelerdir; PROV kendiliğinden sütun bağımlılıklarını çıkarmaz. Eski sürümleri ve gerçekleşmiş eğitim geçmişini değiştirmeden potansiyel yeniden eğitim etkisi hesaplanır. PROV uyumlu dışa aktarım opsiyonel; ilk sürüm kendi XSD yapısında kavramsal eşleştirme yapar.

## 8. Ulusal standart araştırması

[Ticaret Bakanlığı, Ulusal Veri Sözlüğü Projesi (2024), s. 7](https://strateji.ticaret.gov.tr/data/663dfc6f13b876b26075b596/Ulusal%20Veri%20S%C3%B6zl%C3%BC%C4%9F%C3%BC%20Projesi%2010.05.2024.pdf#page=7) TS ISO/IEC 11179 kabulünü ve veri sözlüğü uygulamasını doğrular. [Devlet Arşivleri rehberi, s. 20](https://www.devletarsivleri.gov.tr/varliklar/goruntuler/haberler/image/bilgibelgevear%C5%9Fivy%C3%B6netimiileilgilid%C3%BCzenlemelerrehberi.pdf#page=20) 1–6, 33 ve 35 bölümlerini listeler; bu, 2023 baskılarının tümünün güncel kabulünü kanıtlamaz.

| Uluslararası standart | Türkiye karşılığı / kanıt düzeyi |
|---|---|
| 11179 | TS ISO/IEC 11179 ailesi resmî kamu kaynağında doğrulandı; bölüm/baskı bazında TSE teyidi gerekli |
| 5259-2/-3/-4 | TS EN ISO/IEC 5259-2/-3/-4:2025 olarak ikincil katalog kayıtları var; TSE teyidi bekliyor |
| 8183 | TS EN ISO/IEC 8183:2024 olarak ikincil katalog kaydı var; TSE teyidi bekliyor |
| 5259-1/-5, 38505-1:2026 | Ulusal kabul kesinleştirilemedi; ISO kaynakları kullanılacak |
| W3C PROV / XSD | W3C teknik referansları; TS kabulü varsayılmaz |

İkincil katalog örnekleri: [5259-2](https://kpt-bj.com/ts-en-iso-iec-5259-2-2025-artificial-intelligence-data-quality-for-analytics-and-machine-learning-ml-part-2-data-quality-metrics-2119350951.html), [5259-3](https://kpt-bj.com/ts-en-iso-iec-5259-3-2025-artificial-intelligence-data-quality-for-analytics-and-machine-learning-ml-part-3-data-quality-management-requirements-and-guidelines-1964022486.html), [5259-4](https://kpt-bj.com/ts-en-iso-iec-5259-4-2025-artificial-intelligence-data-quality-for-analytics-and-machine-learning-ml-part-4-data-quality-process-framework-1649332995.html), [8183](https://normenportal.org/sp/1026947.html). [TSE](https://intweb.tse.org.tr/) üzerinden baskı, yürürlük durumu, kaynak ISO numarası kontrol edilecek.

## 9. Standartlardan türetilen proje gereksinimleri matrisi

Tüm satırlar tasarım girdisidir. Durum, önceki DMMM dokümantasyonuna göre ön değerlendirmedir; doğrulama sütunu gelecekteki kabul testlerini gösterir.

| ID | Kaynak | Proje gereksinimi | Aday karşılık | Durum | Kabul testi |
|---|---|---|---|---|---|
| MDR-01 | 11179-3 §7 | Benzersiz ve tutarlı kimlik | Mevcut DMMM anahtarları | Kısmen mevcut | Yinelenen kimlik reddedilir |
| MDR-02 | 11179-3 §8 | Açık anlamsal tanım | GlobalAttributeDescription, diğer açıklamalar | Kısmen mevcut | Boş zorunlu tanım reddedilir |
| MDR-03 | 11179-31 | Anlam ve temsil ayrımı | ENTITY/ATTRIBUTE, DOMAIN | Kısmen mevcut | Aynı anlamın farklı temsilleri ayırt edilir |
| MDR-04 | 11179-31 | Değer alanı ve tip bağlantısı | DOMAIN, ATTRIBUTE TYPE | Kısmen mevcut | Bilinmeyen domain reddedilir |
| MDR-05 | 11179-3/-6 | Gerekli kayıtların sürümü | MetadataRegistration veya version | Tasarlanacak | Eski sürüme erişilebilir |
| MDR-06 | 11179-3/-6 | Kayıt durumu ve sorumlu | Status, ResponsibleParty | Kısmen mevcut | Olmayan sorumlu reddedilir |
| MDR-07 | 11179-33 | Dataset kayıtları ve sürümü | MLArtifact/Dataset | Tasarlanacak | Dataset sürümü tanımlanabilir |
| DQ-01 | 5259-2 §6 | Kalite özelliği ve ölçüm ayrımı | QualityCharacteristic, QualityMetric | Tasarlanacak | Bilinmeyen ölçüt reddedilir |
| DQ-02 | 5259-2 §7 | Hedef ve eşik belirleme | QualityRule | Tasarlanacak | 0–1 aralığı dışı oran eşiği reddedilir |
| DQ-03 | 5259-2 §8 | Sonuçların kayıt altına alınması | QualityAssessment | Tasarlanacak | 0.98 < 0.99 ise FAIL |
| DQ-04 | 5259-3/-4 | Kalite kontrolü ve yeniden değerlendirme | MLExecution, QualityAssessment | Tasarlanacak | İki değerlendirme ayrı kaydedilir |
| GOV-01 | 5259-5 / 38505-1 | Politika ve sorumluluk bağlantısı | GovernancePolicy, ResponsibilityAssignment | Kısmen mevcut | Olmayan politika/sorumlu reddedilir |
| GOV-02 | 5259-5 / 38505-1 | Yerel politika kararının izlenmesi | PolicyDecision veya assessment | Tasarlanacak | FAIL veri için izin verilmez (yerel kural) |
| LC-01 | 8183 | Veri işlem türü ve zamanı | MLExecution | Tasarlanacak | Bitiş başlangıçtan önce olamaz |
| LC-02 | 8183 / 11179-33 | Sürüm ve geçmişin korunması | MLArtifact | Tasarlanacak | Yeni sürüm eski eğitimi değiştirmez |
| PR-01 | PROV-DM | Girdi-çıktı ilişkileri | MLEvent | Tasarlanacak | Olmayan Artifact/Execution reddedilir |
| PR-02 | PROV-DM | İşlem sorumluluğu | ResponsibleParty | Tasarlanacak | İşlemden sorumlu taraf sorgulanabilir |
| PR-03 | PROV-DM + yerel | Sütun düzeyinde izlenebilirlik | DatasetMapping, AttributeUsage | Tasarlanacak | Kullanılmayan sütun doğrudan etki listesinde yok |
| IA-01 | Yerel proje / PROV | Potansiyel değişiklik etkisi | ImpactAssessment veya sorgu çıktısı | Tasarlanacak | total_spending değişimi ilgili eğitim/modeli bulur |
| XSD-01 | W3C XSD 1.0 | DMMM tiplerinin yeniden kullanımı | xs:import | Tasarlanacak | Geçerli birleşik XML kabul edilir |
| XSD-02 | W3C XSD 1.0 + yerel | Domainler arası bütünlük | xs:keyref, Python | Tasarlanacak | Olmayan DMMM kaydı reddedilir |

## 10. Aşama 2 için kararlar ve çıkış koşulları

- DMMM Core v0.4.1 sabit başlangıç noktası; sekiz entity korunur. MetadataRegistration gibi eklemeler ancak boşluk analizi ile gerekçelendirilir.
- Öncelik: 11179-30/-31/-33 ve 5259-2. 5259-2 Ek B'nin tam UML içeriği ve ISO maddeleri lisanslı erişimle doğrulanmalıdır. ISO kataloğunda 11179-3/-31/-33 ücretsiz görünüyorsa erişim denenebilir; tam metin erişimi garanti değildir.
- DMMM'deki NUMBER/TEXT gibi genel tipler ile DECIMAL/STRING gibi somut temsil ayrımı değerlendirilir.
- MLDG-MM tarafında dataset, execution, event, context; ardından kaynak eşleştirmesi ve kalite/yönetişim eklenir. Entity/attribute/enum ayrımı tasarım sırasında kesinleşir.
- Birleşik XML'de referans kapsamı, XSD 1.0 ve Python doğrulaması tasarlanır. Standart numarası eklemek tek başına uyum kanıtı değildir.
- Aşama 1 açık kaynak araştırması ve aday gereksinimler hazır. TSE baskı teyidi ve tam normatif metinlerin incelenmesi açık işlerdir. Aşama 2 çıktısı DMMM_Standards_Alignment.md olacaktır; gerekçesiz v0.5 değişikliği yapılmaz.

## 11. Akademik rapor için özet

MLDG-MM tasarımında Tozer'ın DMMM'si kaynak metamodel olarak korunur. ISO/IEC 11179 metadata kayıt ve veri tanımı, ISO/IEC 5259 kalite yönetimi, ISO/IEC 8183 yaşam döngüsü, ISO/IEC 38505-1 yönetişim, W3C PROV ise köken ilişkileri için referans alınır. Seçilen kavramlar proje gereksinimlerine dönüştürülerek UML, XSD ve Python ile temsil ve doğrulama için tasarım girdisi oluşturur. Çalışma seçilmiş standart yaklaşımlarından yararlanır; tam normatif uygunluk veya sertifikasyon iddiasında bulunmaz.

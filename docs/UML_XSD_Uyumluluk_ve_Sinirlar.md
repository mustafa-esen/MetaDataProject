# DMMM Çekirdek Alt Model — UML/XSD uyumluluk ve sınırlılıklar

## Amaç
DMMM çekirdek alt modelinin domain XSD import öncesindeki tutarlılık değerlendirmesi. **Metamodel sekiz varlıktan oluşur; Appendix B’nin tam bir kopyası değildir.**

## Uygulanan temel bağlantılar
| İlişki | UML anlamı | Denetim |
|---|---|---|
| ENTITY → ATTRIBUTE | ENTITY 1..* ATTRIBUTE; ATTRIBUTE tek ENTITY | XSD iç içe öğeler + `minOccurs=1` |
| ATTRIBUTE → DOMAIN | Her ATTRIBUTE bir DOMAIN'e bağlanır | XSD `xs:keyref` |
| DOMAIN → ATTRIBUTE_TYPE | Her DOMAIN bir ATTRIBUTE TYPE'a bağlanır | XSD `xs:keyref` |
| DATA_MODEL → DATA_MODEL_ENTITY | Bir modelde 0..* varlık kullanımı olabilir | `xs:keyref` ile model ve entity referansları |
| DATA_MODEL → DATA_MODEL_ATTRIBUTE | Bir modelde 0..* nitelik kullanımı olabilir | Model-entity bileşik keyref + Python ile gerçek `(ENTITY,ATTRIBUTE)` eşleşmesi |
| RELATIONSHIP → ENTITY | dominant ve dependent olmak üzere iki uç, her biri tam bir ENTITY | XSD `xs:keyref` |
| DOMAIN → value-check ATTRIBUTE | Referans opsiyonel, varsa tek ENTITY.ATTRIBUTE | XSD iki kimliği birlikte zorunlu yapar; Python gerçek niteliği denetler |
| ATTRIBUTE_TYPE → ATTRIBUTE | Kitapta doğrudan semantik tür ilişkisi | XSD'de `ATTRIBUTE → DOMAIN → ATTRIBUTE_TYPE` üzerinden *türetiliyor*, ayrı alan veya bağımsız keyref oluşturulmadı |

## Son değişiklikler
1. DOMAIN value-check için `ValueCheckingEntityIdentifier` ile `ValueCheckingAttributeIdentifier` artık birlikte **opsiyonel bir grup**. Tek alan sağlanması XSD seviyesinde reddedilir.
2. Python semantik doğrulayıcı DATA_MODEL_ATTRIBUTE'in gerçek `ENTITY.ATTRIBUTE` kaydına bağlanmasını, opsiyonel DOMAIN value-check referansını ve dependent min ≤ dependent max kuralını denetler.
3. Diyagramdaki `ATTRIBUTE_TYPE → ATTRIBUTE` çizgisi 'DOMAIN üzerinden türetilen tür' olarak etiketlendi; bağımsız XSD alanı varmış izlenimi kaldırıldı.
4. `DMMM_Core.xsd` yeni domain XSD için sabit import adı olarak eklendi, `DMMM_Core_v0_4.xsd` aynı içeriği koruyan eski ad.
5. Örnek XML `xsi:schemaLocation` yeni dosya ismiyle eşleşiyor.

## Bilinçli sınırlamalar
- `RELATIONSHIP → FOREIGN IDENTIFIER` **kaynakta zorunlu**; bu alt modelde bulunmuyor. `RELATIONSHIP` sadece kısmi olarak uygulanmıştır.
- `IDENTIFIER`, `KEY ATTRIBUTE`, `FOREIGN IDENTIFIER`, `FOREIGN IDENTIFIER ATTRIBUTE`, `SUBTYPING`, `DATA MODEL RELATIONSHIP` kapsam dışında.
- XSD 1.0, bu XML serileştirmesi içinde iç içe `ENTITY/ATTRIBUTE` çiftini global `DATA_MODEL_ATTRIBUTE` ile kolayca bileşik keyref üzerinden bağlamıyor; Python kontrolü kullanılır.
- `ATTRIBUTE_TYPE → ATTRIBUTE` kitapta ayrı bir kavramsal ilişki olsa da doğrudan saklanmaz, DOMAIN tipi üzerinden türetilir.
- Doğal dildeki DOMAIN kısıtlarının (`NONNEGATIVE_DECIMAL` gibi) iş verisine uygulanması burada test edilmez.
- Kardinalite değerleri metadata'dır; gerçek CUSTOMER/ORDER kayıtları arasında ilişki çokluğu doğrulanmaz.
- XSD tek doküman kapsamındadır. İleride import eden MLDG-MM örneğinde dosyalar arası referanslar için ek doğrulama tasarlanabilir.

## Akademik referans
Guy Tozer, *Metadata Management for Information Control and Business Success* (1999), Appendix B: The Data Management Metamodel, özellikle s. 217–239; Appendix A: Data Model Compatibility.

# DMMM Core v0.4 — Tasarım kararları, sınırlılıklar ve doğrulama

## 1. Geliştirme aşamaları

- v0.1: ENTITY + ATTRIBUTE; çocuk ATTRIBUTE'nin üst ENTITY'ye ait olması `xs:sequence` ile uygulanır.
- v0.2: ATTRIBUTE TYPE + DOMAIN; DOMAIN → ATTRIBUTE TYPE ve ATTRIBUTE → DOMAIN `xs:keyref` ile doğrulanır.
- v0.3: DATA MODEL + DATA MODEL ENTITY + DATA MODEL ATTRIBUTE; iş bağlamına özgü varlık ve nitelik üyelikleri tanımlanır.
- v0.4: RELATIONSHIP; dominant/dependent entity referansları ve kardinalite metadata alanları eklenir.

## 2. XML serileştirme kararları

- `ENTITY` altında `ATTRIBUTE` iç içedir. Bu, Appendix B'deki ATTRIBUTE→tam 1 ENTITY bağlantısını yapısal yolla sağlar; kaynak `EntityIdentifier` alanı çocukta tekrar edilmez.
- DATA MODEL ENTITY ve DATA MODEL ATTRIBUTE, global koleksiyonda tanımlanır. Bileşik anahtarları kitapta açıklanan `DataModelIdentifier + EntityIdentifier (+ AttributeIdentifier)` esas alınarak kurulur.
- DOMAIN `ValueCheckingAttribute` kitapta tek bir referanstır; seçilen XML'de `ValueCheckingEntityIdentifier` ve `ValueCheckingAttributeIdentifier` olarak açıldı. Birlikte bulunma ve gerçek nitelik üyeliği Python doğrulayıcıda kontrol edilir.
- RELATIONSHIP üçlü kimliği (dominant entity + dependent entity + relationship identifier) ile benzersizleştirilir. Kardinalite alanları metadata'dır; bu paket gerçek müşteri/sipariş kayıtlarının kardinalitesini denetlemez.
- `xs:positiveInteger` ile temsil edilen `DependentCardinalityMaximum` sınırsız durumu göstermek için eksik bırakılabilir. Kitap 'sınırsız' için zorunlu bir sayısal kod belirtmediğinden bu bir proje serileştirme kararıdır.
- Namespace: `https://example.org/dmmm`. Domain tarafı farklı bir namespace kullanıp `xs:import` edecektir.

## 3. XSD 1.0 ile denetlenenler

- Zorunlu alanlar, sıralama, tipler, 1..* ENTITY/ATTRIBUTE yapısı
- ENTITY / DOMAIN / TYPE / DATA MODEL / MODEL ENTITY anahtarları
- DOMAIN → TYPE, ATTRIBUTE → DOMAIN
- DATA MODEL ENTITY → DATA MODEL, ENTITY
- DATA MODEL ATTRIBUTE → DATA MODEL ENTITY (bileşik anahtar)
- RELATIONSHIP → her iki uç ENTITY
- ENTITY altında ATTRIBUTE adlarının benzersizliği

## 4. Ek doğrulayıcı ile denetlenenler

- DATA MODEL ATTRIBUTE içindeki `(EntityIdentifier, AttributeIdentifier)` çiftinin gerçekten mevcut olması; XSD 1.0 XPath alan alt kümesi ve iç içe XML yapımız nedeniyle kolay bir bileşik keyref tasarlamadık.
- DOMAIN value-check ilişkisinin iki alanının birlikte mevcut olması ve mevcut bir ENTITY.ATTRIBUTE'a işaret etmesi.
- DependentCardinalityMinimum ≤ DependentCardinalityMaximum (maksimum varsa).

## 5. Bilinçli olarak ertelenenler

- `RELATIONSHIP -> FOREIGN IDENTIFIER` kitabın **zorunlu** ilişkisi. FOREIGN IDENTIFIER henüz seçilmediği için sadece kısmi RELATIONSHIP temsili var.
- ENTITY'nin IDENTIFIER ile ilişkisi ve KEY ATTRIBUTE; bu alt model iş tanımlayıcılarının tamamını henüz temsil etmez.
- Subtyping ailesi, DATA MODEL RELATIONSHIP, DATA MODEL SUBTYPING, ENTITY OCCURRENCE.
- Her DATA MODEL ATTRIBUTE'ın ilgili ENTITY'nin üyeliğiyle ve kullanılabilir domain değerleriyle ilgili ileri düzey bağlamsal kurallar.
- DOMAIN tanımındaki doğal dil kurallarının gerçek satır/sütun verilerine uygulanması.
- Tek XML dokümanı dışındaki çapraz belge referansları.

## 6. Test seti

Geçerli bir örnek ile `Invalid_` önekli 11 hatalı örnek bulunur. Test script'i her örneğin beklenen biçimde kabul veya ret görmesini denetler. `Invalid_UnknownAttributeSemantic`, `Invalid_CardinalitySemantic`, `Invalid_DomainValueCheckSemantic` XML Schema'yı geçebilecek fakat ek semantik doğrulayıcıdan geçemeyecek örneklerdir. Diğer hatalar XSD'nin zorunlu alan, benzersizlik veya `keyref` kurallarıyla yakalanır.

Bu çıktılar otomatik test yürütülerek doğrulanmıştır; rapora sonuç dosyası ve test kanıtları eklenebilir.

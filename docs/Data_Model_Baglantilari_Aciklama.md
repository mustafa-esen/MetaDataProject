# DATA MODEL bağlantılarının açıklaması

## Üç kavramın farkı

- `DATA MODEL`: Belirli bir bakış açısını/iş bağlamını tanımlar. Örn. `ML_PURCHASE_DATA`.
- `DATA MODEL ENTITY`: Hangi global `ENTITY` türünün o veri modelinde temsil edildiğini söyler. Örn. `ML_PURCHASE_DATA` → `CUSTOMER`.
- `DATA MODEL ATTRIBUTE`: Hangi global `ATTRIBUTE` tanımının o veri modelinde temsil edildiğini ve bağlamsal açıklamasını söyler. Örn. `ML_PURCHASE_DATA` → `CUSTOMER.total_spending`.

## Örnek

Genel modelde `CUSTOMER` adlı bir `ENTITY` vardır ve `customer_id`, `age`, `total_spending`, `purchase_count` gibi `ATTRIBUTE` tanımları vardır.

**ML_PURCHASE_DATA veri modeli** yalnızca `CUSTOMER`ı kullanıyor olsun:

1. `DataModel(DataModelIdentifier = ML_PURCHASE_DATA)` bir bağlam oluşturur.
2. `DataModelEntity(DataModelIdentifier = ML_PURCHASE_DATA, EntityIdentifier = CUSTOMER)` bu bağlamda CUSTOMER'ın temsil edildiğini kaydeder.
3. `DataModelAttribute(DataModelIdentifier = ML_PURCHASE_DATA, EntityIdentifier = CUSTOMER, AttributeIdentifier = total_spending)` bu bağlamda ilgili niteliğin temsil edildiğini kaydeder.

`CUSTOMER` tanımının kendisi veya `total_spending` adlı genel nitelik kopyalanmaz. Sadece bağlama üyelik/kullanım ve gerekirse bağlamsal açıklama kaydedilir.

## İlişki ve çokluklar

- `DATA MODEL` → `DATA MODEL ENTITY`: Bir veri modeli sıfır veya çok sayıda Data Model Entity kaydıyla ilişkili olabilir; her Data Model Entity tam bir Data Model'e aittir.
- `DATA MODEL ENTITY` → `ENTITY`: Her Data Model Entity tam bir genel Entity'yi temsil eder; bir genel Entity çok sayıda veri modelinde bulunabilir.
- `DATA MODEL` → `DATA MODEL ATTRIBUTE`: Bir veri modeli sıfır veya çok sayıda Data Model Attribute kaydına sahip olabilir; her Data Model Attribute tam bir Data Model bağlamındadır.
- `DATA MODEL ATTRIBUTE` → `ATTRIBUTE`: Her Data Model Attribute bir global Attribute'a referans verir; aynı global Attribute farklı model bağlamlarında yer alabilir.

DMMM Core v0.4'te `DATA MODEL ATTRIBUTE`, var olan `(DataModelIdentifier, EntityIdentifier)` çiftine bağlanmak için bileşik `xs:keyref` kullanır. `(EntityIdentifier, AttributeIdentifier)` çiftinin global ENTITY içindeki gerçek ATTRIBUTE tanımıyla eşleşmesi ise ek Python doğrulayıcısındadır.

**Önemli:** Bir `DATA MODEL ATTRIBUTE` kaydının bulunması tek başına o sütunun bir eğitim işlemi tarafından kesinlikle kullanıldığını göstermez; bunu MLDG-MM domaininin `MLExecution`/`AttributeUsage` ilişkisiyle ayrıca belirleyeceğiz.

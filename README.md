# DMMM Çekirdek Alt Model — sabitlenmiş XSD paketi (v0.4.1)

Bu paket, **Guy Tozer (1999), Appendix B** çerçevesindeki seçilmiş sekiz DMMM varlığının XML Schema 1.0 gösterimidir. MLDG-MM domain modeline ayrı bir namespace ile `xs:import` edilmek üzere tasarlandı.

## Dosyalar
- `DMMM_Core.xsd`: Domain'in `xs:import` edeceği sabit dosya adı.
- `DMMM_Core_v0_4.xsd`: Eski referansları koruyan, aynı içeriğe sahip sürüm adı.
- `DMMM_Valid.xml`: DMMM örnek metadata; `xsi:schemaLocation` güncel.
- `DMMM_Valid_With_ValueCheck.xml`: Opsiyonel VALUE CHECKING alanlarının birlikte kullanımına örnek.
- `tests/Invalid_*.xml`: Beklenen hataları gösteren örnekler.
- `tests/validate.py`: XSD ve ek iş kurallarını kontrol eder.
- `tests/test_results.txt`: Çalıştırılmış test raporu.
- `diagrams/MLDG_MM_UML_Overview.png`: Bütünleşik metamodel genel görünümü; ayrı ayrıntılı DMMM diyagramı final dokümantasyon aşamasında eklenecek.
- `docs/UML_XSD_Uyumluluk_ve_Sinirlar.md`: Uygulanan/ertelenen ilişkiler ve gerekçeler.

## RC1 bakım notu

Şema v0.4.1 olarak korunur. Ortak XML parser ve semantik kurallar `tests/xml_common.py` içinde bulunur. `ORDER_ID_DOMAIN` standalone örneklerde sipariş kimliklerini müşteri kimliği değer alanından ayırır. Geçerli örnek XML'ler güncellenmiştir; önceki 13 negatif fixture korunmuştur. Detaylar: `docs/MLDG_MM_v1.0_RC1_Hardening.md`.

## Kullanım

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install lxml
python tests/validate.py
```

macOS üzerinde `xmllint` mevcutsa yalnız XSD kontrolü:

```bash
xmllint --noout --schema DMMM_Core.xsd DMMM_Valid.xml
```

> XSD'nin geçmesi, Python ile denetlediğimiz bütün iş kurallarının sağlandığı anlamına gelmez.

## Sınırlar
`RELATIONSHIP → FOREIGN IDENTIFIER` kitapta zorunlu fakat mevcut sekiz varlıklı kapsamda **uygulanmıyor**. ENTITY IDENTIFIER ailesi, SUBTYPING ve DATA MODEL RELATIONSHIP de kapsam dışındadır. XSD'deki XML öğesi kimlikleri, kitaptaki IDENTIFIER entity ile eşdeğer kabul edilmemelidir.

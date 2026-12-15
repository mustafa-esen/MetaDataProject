# MLDG-MM v1.0-rc1 — Final Hardening

23 entity (8 DMMM + 15 domain) ve v0.6 etki analizi korunur. Bu final sürüm adayıdır; v1.0 final teslimi henüz değildir. DMMM XSD version 0.4.1, MLDG XSD version 0.5 ve ana MLDG XML değişmedi. Yeni semantik doğrulama profili RC1'dir. Önceki sürüm belgeleri tarihsel kayıt olarak korunmuştur.

## Mevcut DMMM_Core klasörüne güncelleme

Yedek veya Git commit aldıktan sonra RC1 patch paketindeki dosyaları kendi konumlarına kopyala. İki standalone DMMM örneği, impact_analysis.py, iki README, tests/validate.py, tests/validate_mldg.py, tests/run_tests.py ve tests/test_impact_analysis.py güncellenir. tests/xml_common.py, tests/test_hardening.py ve docs/MLDG_MM_v1.0_RC1_Hardening.md yenidir. 13 eski negatif XML dosyasını, ana MLDG XML'i ve iki XSD'yi koru. fixtures/ geri eklenmez. .venv ve .git yerel çalışma klasöründe kalabilir.

## Çalıştırma

```bash
# Mevcut sanal ortam varsa yeniden kurma:
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/test_impact_analysis.py
python tests/check_core_import.py
python tests/validate.py
python tests/test_hardening.py
```

Yeni ortam gerekirse `python3 -m venv .venv` ve aktifleştirdikten sonra `python -m pip install -r requirements-mldg.txt`. Beklenen sonuçlar: ana XML `OK: XSD and v1.0-rc1 semantic checks passed`; 276/276 domain, 43/43 impact, 3/3 import, 15/15 standalone DMMM, 23/23 hardening testi. 360 test/kontrol toplamı (bazıları örtüşür). Bu arşiv orijinal 13 negatif DMMM fixture'ını içerir.

## Etki analizi

```bash
python impact_analysis.py dataset DS_V1 DS_V2
python impact_analysis.py snapshot S1 S2 ML_PURCHASE_DATA CUSTOMER total_spending
python impact_analysis.py --json impact_report_rc1.json dataset DS_V1 DS_V2
```

`--xml path.xml` ile farklı uygun XML seçilebilir. JSON mevcut bir dosyanın üzerine yazmaz. Sonuçlar belgelenmiş/eksik/kaba potansiyel kanıtları ayırır. Mevcut raporlar tekrar üretilebilir; metadata beyanları gerçek model performansı veya pipeline enforcement değildir.

## Kalan final çalışmaları

Orijinal 13 negatif DMMM fixture'ının dinamik testlere dönüştürülmesi, ayrı UML diyagramları, gereksinim izlenebilirlik matrisi, iki README'nin finalde birleştirilmesi ve teslim paketinin son sadeleştirilmesi. Aktif politika yoksa onay zorunlu değildir; DIRECT nullability farkı ve yalnız mapping dönüşüm değişikliği mevcut kapsam sınırlarıdır. Gerçek CSV kalite sayımı ve tam ISO/TSE uygunluğu iddia edilmez. Ayrıntılar: `docs/MLDG_MM_v1.0_RC1_Hardening.md`.

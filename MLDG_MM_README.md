# MLDG-MM v0.6 — Automated Impact Analysis

23 entity (8 DMMM + 15 domain) korunur. v0.5 XSD ve XML değişmedi. v0.6 Python analiz sürümüdür; 276/276 domain doğrulama, 43/43 impact analysis testi, 3/3 DMMM/import kontrolü başarılı. Yeni dependency yok. Potansiyel etki raporu salt okunur; gerçek model eğitimi, pipeline enforcement ve tam ISO uygunluğu değildir.

## Mevcut DMMM_Core klasörüne geçiş

1. Mevcut v0.5 yedeğini veya Git commit'ini koru.
2. Kökte `impact_analysis.py` ekle, `MLDG_MM_README.md` güncelle.
3. `tests/test_impact_analysis.py` ekle; mevcut testleri ve eski DMMM `Invalid_*.xml` dosyalarını koru. `fixtures/` geri ekleme.
4. `docs/MLDG_MM_v0.6_Implementation.md` ekle; `docs/MLDG_MM_v0.6_Example_Impact.json` örnek rapor, isteğe bağlı.
5. XSD, ana XML, validator ve run_tests.py değiştirilmedi; yeniden kopyalamana gerek yok.

## Çalıştırma

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/test_impact_analysis.py
python tests/check_core_import.py
# Kullanıcının eski DMMM_Core klasöründe ayrıca:
python tests/validate.py
```

Bağımsız paket için gerekirse `python3 -m venv .venv` ve `python -m pip install -r requirements-mldg.txt`. Beklenen ana doğrulama mesajı `OK: XSD and v0.5 semantic checks passed`; schema/validator sürümü 0.5 olarak kalır. Orijinal 13 negatif DMMM testi bu ZIP'te bulunmuyor.

## Etki analizi

```bash
python impact_analysis.py dataset DS_V1 DS_V2
python impact_analysis.py --json impact_report.json dataset DS_V1 DS_V2
python impact_analysis.py snapshot S1 S2 ML_PURCHASE_DATA CUSTOMER total_spending
```

`--xml path.xml` ile başka uygun XML seçilebilir; genel seçenekler alt komuttan önce yazılır. JSON mevcut dosyanın üzerine yazmaz. Sonuçlar belgelenmiş/eksik/kaba potansiyel kanıtlar olarak ayrılır. Ayrıntı ve sınırlılıklar `docs/MLDG_MM_v0.6_Implementation.md`.

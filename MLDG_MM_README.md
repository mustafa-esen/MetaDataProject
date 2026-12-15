# MLDG-MM v0.4 — Data Quality Management

Aşama 5.4: 11 domain + 8 DMMM entity. E09–E11 QualityMetric, QualityRule, QualityAssessment eklendi. DMMM v0.4.1 ve önceki domain kuralları korundu. Sentetik kalite değerlendirmeleri; gerçek CSV veya ML eğitimi yok. ISO/IEC 5259'dan yararlanılan yerel profil.

## Mevcut DMMM_Core klasörüne geçiş

1. v0.3 yedeği al veya Git commit oluştur.
2. Kökte MLDG_MM.xsd, MLDG_MM_Example.xml, MLDG_MM_README.md değiştir. DMMM dosyaları, requirements-mldg.txt aynı kalır.
3. docs/MLDG_MM_v0.4_Implementation.md ekle. Önceki belgeleri koru.
4. tests/validate_mldg.py, tests/run_tests.py, tests/mldg_test_results.txt, tests/mldg_test_results.json değiştir. check_core_import.py aynı; core_import_checks.txt yeniden üretilebilir.
5. tests/fixtures/ geri ekleme. Eski tests/Invalid_*.xml, tests/validate.py, tests/test_results.txt DMMM'ye aittir; koru. UML overview aynı.

## Çalıştırma

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/check_core_import.py
# Mevcut orijinal DMMM_Core projesinde:
python tests/validate.py
```

Bağımsız paket için gerekirse `python3 -m venv .venv` ve `python -m pip install -r requirements-mldg.txt`. Beklenen domain sonucu `OK: XSD and v0.4 semantic checks passed`; testler 47/47 + 58/58 + 30/30 + 64/64 = 199/199; ek kontroller 3/3. Orijinal 13 negatif DMMM dosyası bağımsız ZIP'te bulunmaz.

Test XML'leri geçici klasörde üretilir; `--keep-failures` beklenmedik hataları tests/failures altında saklayabilir. Ana XML snapshot'larını rastgele formatlama; hash etkilenebilir.

Kalite FAIL doğru kayıt ise geçerli XML'dir. Kesin oran ile karar, altı basamaklı yuvarlanmış oran ile gösterim. v0.5 yönetişim katmanı, v0.6 impact analysis. Ayrıntı: docs/MLDG_MM_v0.4_Implementation.md.

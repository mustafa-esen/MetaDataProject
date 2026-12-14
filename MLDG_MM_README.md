# MLDG-MM v0.3 — Lifecycle & Provenance

Aşama 5.3; 8 domain entity, 8 DMMM entity; 16/23 hedef kavram. DMMM v0.4.1 değişmedi. XSD 1.0 yapısı v0.2 ile aynı; v0.3 yaşam döngüsü kuralları Python'da eklenmiştir. Ana XML, önceki kayıtları koruyarak preparation → training → evaluation zincirini örnekler. Bütün kayıtlar sentetiktir.

## Mevcut DMMM_Core klasörüne geçiş

1. v0.2 yedeği al veya Git commit oluştur.
2. Kökte `MLDG_MM.xsd`, `MLDG_MM_Example.xml`, `MLDG_MM_README.md` dosyalarını değiştir. DMMM dosyaları ve `requirements-mldg.txt` aynı kalır.
3. `docs/MLDG_MM_v0.3_Implementation.md` ekle; diğer belgeleri koru.
4. `tests/validate_mldg.py`, `tests/run_tests.py`, `tests/mldg_test_results.txt`, `tests/mldg_test_results.json` dosyalarını değiştir. `check_core_import.py` aynı; core_import_checks.txt yeniden üretilebilir.
5. `tests/fixtures/` geri ekleme. Eski `tests/Invalid_*.xml`, `tests/validate.py`, `tests/test_results.txt` DMMM'ye aittir, koru. UML Overview değişmedi.

## Çalıştırma

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/check_core_import.py
# Mevcut eski DMMM_Core klasörüne birleştirildikten sonra:
python tests/validate.py
```

Bağımsız ZIP için gerekirse `python3 -m venv .venv` ve `python -m pip install -r requirements-mldg.txt`. Ana doğrulama mesajı `OK: XSD and v0.3 semantic checks passed`. Testler `47/47`, `58/58`, `30/30` → `135/135 tests passed`; ek core/import `3/3 ancillary checks passed`.

`--keep-failures` beklenmedik test sonuçlarını `tests/failures/` altında saklar. Varsayılan testler geçici XML üretir ve temizler. `fixtures/` klasörü oluşturulmaz. Ana XML içindeki DMMM snapshot'larını rastgele formatter ile değiştirme; canonical hash whitespace/prefix değişikliklerinden etkilenebilir.

Ayrıntı: `docs/MLDG_MM_v0.3_Implementation.md`. v0.4 kalite, v0.5 yönetişim, v0.6 impact analysis. ISO normatif uyum, gerçek ML işlemi ve DMMM'nin eski negatif test paketinin burada eksiksiz yürütümü iddia edilmez.

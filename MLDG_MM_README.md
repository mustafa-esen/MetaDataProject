# MLDG-MM v0.5 — Data Governance Management

Aşama 5.5: 15 domain + 8 DMMM entity. E12–E15 ResponsibleParty, ResponsibilityAssignment, GovernancePolicy, PolicyDecision eklendi. 276/276 domain testi, 3/3 ek kontrol başarılı. DMMM v0.4.1 ve önceki kayıtlar korundu. Yerel metadata yönetişim profili; gerçek pipeline enforcement veya normatif ISO uygunluğu değil.

## Mevcut DMMM_Core klasörüne geçiş

1. v0.4 yedeği al veya Git commit oluştur.
2. Kökte MLDG_MM.xsd, MLDG_MM_Example.xml, MLDG_MM_README.md değiştir. XSD ve XML birlikte güncellenmeli: v0.5 yeni zorunlu owner/operator koşulları getirir. DMMM dosyaları ve requirements-mldg.txt korunur.
3. docs/MLDG_MM_v0.5_Implementation.md ekle. Önceki belgeleri koru.
4. tests/validate_mldg.py, tests/run_tests.py, tests/mldg_test_results.txt, tests/mldg_test_results.json değiştir. check_core_import.py aynı; core_import_checks.txt yeniden üretilebilir.
5. tests/fixtures/ geri ekleme. Orijinal tests/Invalid_*.xml, tests/validate.py, tests/test_results.txt DMMM'ye aittir; koru. UML overview aynı.

## Çalıştırma

```bash
source .venv/bin/activate
python tests/validate_mldg.py
python tests/run_tests.py
python tests/check_core_import.py
# Mevcut orijinal DMMM_Core projesinde:
python tests/validate.py
```

Bağımsız ZIP için gerekirse `python3 -m venv .venv` ve `python -m pip install -r requirements-mldg.txt`. Beklenen sonuç `OK: XSD and v0.5 semantic checks passed`; domain testleri 47+58+30+64+77=276/276; ek kontroller 3/3. Orijinal 13 negatif DMMM dosyası bağımsız pakette yoktur. Önceki regresyon fixture'larına yeni zorunlu roller otomatik eklenir, politikalar eklenmez; v0.5 testleri tam yönetişim örneğini kullanır. XML'ler geçici klasörde üretilir, `--keep-failures` beklenmedik hataları tests/failures altında saklayabilir. Snapshot içeriğini rastgele formatlama, hash etkilenebilir.

Ana örnek: DS_V1 APPROVED, DS_V2 REJECTED (TRAIN_RAW_003 PLANNED), DS_PREP_V1 APPROVED. v0.6 impact analysis; ayrıntılar docs/MLDG_MM_v0.5_Implementation.md.

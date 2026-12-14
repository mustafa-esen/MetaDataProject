# MLDG-MM — Aşama 3: Domain Entity Selection

**Sürüm:** 1.0 — 12.12.2026  
**Durum:** Kavramsal kapsam seçimi tamamlandı; UML/XSD implementasyonu henüz yapılmadı.  
**Girdi:** `Standards_Analysis.md`, `DMMM_Standards_Alignment.md`, `DMMM_Core.xsd` v0.4.1, örnek XML'ler ve `validate.py`.

## 1. Amaç, yöntem ve kapsam

Machine Learning Data Governance Management Metamodel (MLDG-MM), Tozer'ın Appendix B'den seçilmiş sekiz entity'li DMMM altyapısını yeniden kullanarak ML verilerinin tanımı, sürümü, kullanımı, kalite ölçümü ve yönetişim geçmişini temsil eder. Hedef bir ML eğitim platformu, tam metadata registry veya üretim erişim kontrol sistemi değil, metadata metamodeli ve doğrulanabilir XML gösterimidir.

Seçim ölçütleri: proje gereksinimini karşılama, kaynak dayanağı, DMMM ile tekrar oluşturmama, bağımsız kimlik/yaşam döngüsü, ilişki ihtiyacı, doğrulanabilirlik ve dönem projesi ölçeği. Bir kavramın kaynakta bulunması tek başına bağımsız entity olması için yeterli değildir. Aşağıdaki alan ve çokluklar Aşama 4 için başlangıç sözleşmesidir; teknik XML serileştirmesi o aşamada kesinleşir.

Kaynakların statüsü: ISO katalog ve erişilebilir ön izleme düzeyi, W3C açık önerileri, Google MLMD ve OpenLineage teknik dokümantasyonu, Tozer kaynak kitabı. ISO'nun tam normatif hükümleri ve TSE'nin tüm baskı teyitleri açık kalmaktadır. Buradaki sınıf adları, çokluklar, eşikler ve kurallar yerel seçimlerdir; ISO sınıf diyagramlarının birebir aktarımı veya tam uygunluk iddiası değildir.

## 2. Temel mimari kararlar

- DMMM Core v0.4.1 korunur: ENTITY, ATTRIBUTE, ATTRIBUTE TYPE, DOMAIN, DATA MODEL, DATA MODEL ENTITY, DATA MODEL ATTRIBUTE, RELATIONSHIP. `RELATIONSHIP -> FOREIGN IDENTIFIER` eksikliği bilinçli kapsam sınırlamasıdır.
- MLDG-MM ayrı namespace kullanır (`https://example.org/mldg-mm` önerisi); `xs:import` ile DMMM namespace (`https://example.org/dmmm`) ve `DMMM_Core.xsd` yeniden kullanılır. Ortak `IdentifierType` kullanımı tek başına referans varlığına kanıt değildir.
- Kimlikler proje paketi kapsamında benzersiz; DMMM kimlikleri snapshot kapsamında çözümlenir. Dataset/model sürümleri yeni artifact kimliği alır, aynı mantıksal artifact ailesinin kimliği korunur.
- Snapshot: ilk sürümde her snapshot ayrı, değişmez DMMM XML belgesi; domain XML'de snapshot manifesti (göreli konum + SHA-256) bulunur. Entegrasyon örneğinde en az bir DMMMMetadata öğesi import edilen global element olarak birleşik XML içinde kullanılabilir; Aşama 4'te manifestin inline/external gösterimi kesinleştirilir. Dış belgelerde XSD 1.0 keyref yeterli değildir; Python dosya/hash ve referans çözümlemesi gerekir. Hash değişmezliği kontrol eder, güvenilir kaynağı tek başına kanıtlamaz. DMMM XSD ve validator da her snapshot'a uygulanır.
- DATA MODEL iş bağlamıdır; MLContext deney/proje bağlamıdır; MLArtifact veri kümesinin veya modelin belirli sürümüdür. Bunlar ayrı sorumluluklar taşır.
- İlk sürümde her artifact ve execution tek MLContext'e aittir. Çoklu bağlam üyeliği sonraya bırakılır. MLMD'nin tüm tip, context-association ve attribution sistemini kopyalamıyoruz.
- Somut alan tipi DatasetField'dadır; DMMM ATTRIBUTE TYPE genel sınıflandırma, DOMAIN mantıksal değer alanıdır. Salt fiziksel tip değişiminde DMMM snapshot'ı değişmek zorunda değildir. Mantıksal tanım değiştiğinde yeni snapshot gerekir.
- Kalite sonucu (PASS/FAIL) ile metadata geçerliliği farklıdır. Doğru kaydedilmiş FAIL geçerli XML olabilir. Yönetişim kararının yerel politikayla çelişmesi ayrı semantik hatadır.

## 3. Seçim matrisi

| ID | Entity | Kaynak dayanağı | İhtiyaç | Sürüm |
|---|---|---|---|---|
| E01 | MLArtifact | MLMD, PROV Entity, 11179-33 | Dataset/model sürümü | 0.1 |
| E02 | MLExecution | MLMD, PROV Activity, 8183 | İşlem geçmişi | 0.1 |
| E03 | MLEvent | MLMD, PROV Usage/Generation | Girdi/çıktı kökeni | 0.1 |
| E04 | MLContext | MLMD Context | Deney/proje bağlamı | 0.1 |
| E05 | DMMMSnapshot | 11179 kayıt/sürüm yaklaşımı + yerel ADR-02 | Tarihsel veri tanımı | 0.2 |
| E06 | DatasetField | 11179-31, OpenLineage + yerel | Somut alan ve veri tipi | 0.2 |
| E07 | DatasetMapping | DMMM, OpenLineage, PROV + yerel | Kaynak ve türetilen alan bağlantısı | 0.2–0.3 |
| E08 | AttributeUsage | DMMM, MLMD, OpenLineage + yerel | Gerçek sütun kullanımı | 0.2 |
| E09 | QualityMetric | 5259-2 | Ölçüm yöntemi | 0.4 |
| E10 | QualityRule | 5259-2/-3/-4 + yerel eşikler | Kalite hedefi | 0.4 |
| E11 | QualityAssessment | 5259-2/-3/-4 | Ölçüm geçmişi | 0.4 |
| E12 | ResponsibleParty | PROV Agent, 38505, Tozer Appendix D | Sorumlu taraf | 0.5 |
| E13 | ResponsibilityAssignment | PROV Association, Tozer Appendix D, 38505 | Hedefe özgü rol | 0.5 |
| E14 | GovernancePolicy | 38505, 5259-5 | Politika | 0.5 |
| E15 | PolicyDecision | 5259-5, 38505 + yerel | Karar ve kanıt | 0.5 |

15 yeni entity + 8 mevcut DMMM entity = 23 kavramsal entity hedefi. XSD simpleType, kompleks referans tipi, enum, koleksiyon, XML root veya ilişki alanları bu sayıya dahil değildir. MLEvent, DatasetMapping, AttributeUsage ve ResponsibilityAssignment ilişkiyi kayıtlaştıran entity'lerdir. Impact Analysis v0.6'da hesaplanan çıktı olarak geliştirilir, ilk sürümde entity değildir.

## 4. Entity tanımları (Tozer biçimine uyarlanmış)

**Gösterim:** 1 zorunlu tek, 0..1 opsiyonel tek, 0..* opsiyonel çok, 1..* zorunlu çok. Nitelik isimleri öneridir. `Ref` hedef kayıt kimliğine işaret eder; DMMM referansları bileşik olabilir. Tüm entity kimlikleri zorunlu, açıklama/ad alanları gerektiğinde boş olmayan metindir. XSD = yapısal/yerel referans denetimi; PY = semantik/dış belge denetimi.

### E01 — MLArtifact
- **Definition:** Bir ML sürecinde kullanılan veya üretilen belirli sürüme ait veri kümesi, eğitilmiş model ya da değerlendirme çıktısının metadata kaydıdır. Dosyanın kendisi değildir.
- **Basic Relationships:** 1 MLContext; 0..* MLEvent; DATASET türü için 1 DMMMSnapshot ve 1 DataModelRef (snapshot içinde), 1..* DatasetField (v0.2 sonrası); diğer türlerde dataset alanları yok. 0..* ResponsibilityAssignment.
- **Basic Attributes:** ArtifactIdentifier, LogicalArtifactIdentifier, Version, ArtifactKind (DATASET/TRAINED_MODEL/EVALUATION_RESULT), Name, URI (0..1), CreatedAt, LifecycleStatus, ContextRef; dataset için SnapshotRef ve DataModelRef. Kayıt durumu yerel enum (REGISTERED/RETIRED) veya yaşam döngüsünden ayrı tutulabilen alan; Aşama 4'te adlandırılacak.
- **Business Rules:** (LogicalArtifactIdentifier, Version) benzersiz; sürüm ailesinde tür değişmez; geçmiş artifact içeriği üzerine yazılmaz; kayıtlı dış kaynak dataset için üretim olayı şart değil, yerel üretilen model için gerçek OUTPUT olayı zorunlu (v0.3). URI varlığı içerik doğruluğunu kanıtlamaz.
- **Academic Reference:** MLMD Artifact/ArtifactType; PROV Entity; 11179-33 dataset metadata kapsamı. Tip kaydı burada enum ile sadeleştirildi.
- **Design Rationale:** DATA MODEL ile dataset/model örneğini karıştırmadan lineage ve sürüm izleme sağlar.
- **Validation:** XSD kimlik, enum ve referans; PY türe bağlı alanlar, sürüm tutarlılığı, üretim olayları ve snapshot referansı. Pozitif: DS1/DS2 ayrı kayıt. Negatif: aynı aile/sürüm tekrar.

### E02 — MLExecution
- **Definition:** Veri edinme, hazırlama, doğrulama, eğitim veya değerlendirme gibi ML faaliyetinin belirli çalıştırma kaydıdır; yeniden çalıştırma yeni kimlik alır.
- **Basic Relationships:** 1 MLContext; 0..* MLEvent; 0..* AttributeUsage (input field kullanımı); 0..* QualityAssessment (kalite kontrol çalıştırması); 0..* ResponsibilityAssignment ve PolicyDecision.
- **Basic Attributes:** ExecutionIdentifier, ContextRef, ExecutionType (DATA_ACQUISITION, DATA_PREPARATION, DATA_VALIDATION, MODEL_TRAINING, MODEL_EVALUATION, MONITORING), Status (PLANNED/RUNNING/COMPLETED/FAILED), StartTime, EndTime (duruma bağlı), Description.
- **Business Rules:** Başlangıç <= bitiş; PLANNED gerçek input/output kullanım kaydı içermez; COMPLETED çalıştırmada bitiş olmalı, tamamlanmış eğitimde en az bir dataset INPUT ve model OUTPUT olmalı. Failed execution kısmi gerçek olay taşıyabilir; başarı iddia edilmez. Tarihler timezone içeren ISO 8601.
- **Academic Reference:** MLMD Execution, PROV Activity, 8183 yaşam döngüsü kapsamı. Enum ISO'nun resmî aşama listesi değildir.
- **Design Rationale:** Birden çok işlem türü tek entity ile temsil edilir; ayrı TrainingExecution sınıfı gerekli değildir.
- **Validation:** XSD enum/tip; PY durum/zaman/olay kombinasyonu. Negatif: bitiş başlangıçtan önce.

### E03 — MLEvent
- **Definition:** Gerçekleşmiş bir execution'ın bir artifact sürümünü kullanması veya üretmesi ile ilgili kayıt. İş süreci BUSINESS EVENT'i veya DMMM RELATIONSHIP'i değildir.
- **Basic Relationships:** 1 MLArtifact ve 1 MLExecution; her biri 0..* event ile bağlanabilir.
- **Basic Attributes:** EventIdentifier, ArtifactRef, ExecutionRef, Direction (INPUT/OUTPUT), EventTime (biliniyorsa), Port/Role (0..1).
- **Business Rules:** Referanslar mevcut olmalı; yalnız gerçekleşmiş kullanım/üretim; aynı immutable artifact hem aynı execution'ın INPUT hem OUTPUT'u olamaz (yerel kısıt); yerel üretilen artifact için en fazla bir üretici execution. Bilinen zamanlar tutarlı olmalı. Girdi ve çıktı birlikteliği tek başına doğrudan türetme kanıtı değildir.
- **Academic Reference:** MLMD Event; PROV-DM §5.1 Usage ve Generation; PROV-CONSTRAINTS zaman sırası yaklaşımı.
- **Design Rationale:** Artifact-execution çoktan çoğa bağıntısını ve olay bilgisini tekrar kullanılabilir hale getirir.
- **Validation:** XSD keyref/enum; PY bağlam, durum, üretici ve zaman kuralları. Negatif: olmayan artifact.

### E04 — MLContext
- **Definition:** Artifact ve execution kayıtlarını bir ML projesi veya deney kapsamında gruplandıran bağlamdır.
- **Basic Relationships:** 0..* MLArtifact, 0..* MLExecution; ilk sürümde her kayıt tek context'e bağlanır. DATA MODEL ile özdeş değildir.
- **Basic Attributes:** ContextIdentifier, Name, ContextKind (PROJECT/EXPERIMENT), Description, CreatedAt (0..1).
- **Business Rules:** Kimlik benzersiz; ilk sürümde execution ve event artifact bağlamları aynı olmalı. Projeler arası reuse ve hiyerarşik context sonraya bırakılır.
- **Academic Reference:** MLMD Context (MLMD daha genel ilişki kayıtlarını da destekler).
- **Design Rationale:** Deneyler ve çalışma paketleri birbirinden ayrılır; DMMM iş veri görünümüyle karışmaz.
- **Validation:** XSD key/keyref; PY aynı bağlam kuralı.

### E05 — DMMMSnapshot
- **Definition:** DMMM metadata kayıtlarının belirli zamandaki değişmez sürümüne referans veren paket kaydıdır. XSD schema version ile aynı şey değildir.
- **Basic Relationships:** 1 DMMMMetadata belgesi (manifest yoluyla); 0..* dataset MLArtifact; 0..* DatasetMapping kaynak referansı; 0..* ResponsibilityAssignment.
- **Basic Attributes:** SnapshotIdentifier, LogicalSnapshotSeriesIdentifier, Version, CreatedAt, SchemaVersion, DocumentLocation, SHA256, RegistrationStatus (yerel durum).
- **Business Rules:** Aynı seri/sürüm tekrar edilemez; kayıtlı belge doğrulanmalı; hash eşleşmeli; geçmiş snapshot kimliği farklı içeriğe bağlanmamalı. Dataset bağlı olduğu snapshot ile yorumlanır. DMMM referansı = SnapshotIdentifier + mevcut bileşik anahtar.
- **Academic Reference:** 11179-3/-6 kayıt ve yönetim yaklaşımı; Aşama 2 ADR-02. Snapshot yerel çözüm, ISO'nun zorunlu sınıfı değil.
- **Design Rationale:** Her DMMM entity'sine ayrı version eklemeden geçmiş metadata tanımlarını korur.
- **Validation:** XSD tipler; PY güvenli paket içi dosya yolu, SHA256, XSD + mevcut semantik doğrulayıcı ve snapshot referansları. Negatif: hash uyuşmazlığı/olmayan snapshot.

### E06 — DatasetField
- **Definition:** Belirli bir dataset artifact sürümündeki gerçek sütun/özellik temsilinin metadata tanımıdır; DMMM ATTRIBUTE global anlamsal tanımdır.
- **Basic Relationships:** 1 DATASET türündeki MLArtifact; 0..* DatasetMapping hedefi veya kaynağı; 0..* AttributeUsage; 0..* QualityRule hedefi.
- **Basic Attributes:** FieldIdentifier, DatasetArtifactRef, FieldName, LogicalFieldIdentifier (aynı artifact ailesinde sürümler arası eşleştirme için), DatatypeScheme, DatatypeName, Precision/Scale/Length (0..1), Unit (0..1), Nullable.
- **Business Rules:** Dataset içinde alan adı ve logical field kimliği benzersiz; datatype scheme/name açık; precision >= scale >= 0 (uygulanabilir tipte). Alan kimliği bir sürüme aittir; aynı logical field yeni sürümde yeni FieldIdentifier alır. Tip uyumluluğu dönüşüm bağlamında değerlendirilir.
- **Academic Reference:** 11179-31 anlam/temsil ayrımı, OpenLineage field düzeyi; yerel ADR-03.
- **Design Rationale:** Aynı global ATTRIBUTE iki farklı fiziksel gösterime sahip olabilir.
- **Validation:** XSD tip, anahtar ve dataset ref; PY dataset türü ve tip parametreleri. Örnek: F_SPEND_V1 DECIMAL(12,2), F_SPEND_V2 STRING.

### E07 — DatasetMapping
- **Definition:** Bir hedef DatasetField'ın DMMM bağlamsal niteliğinden ya da önceki dataset alanından beslenme ilişkisini kaydeder. Çok kaynaklı türetme için birden fazla mapping kaydı kullanılır.
- **Basic Relationships:** 1 hedef DatasetField; tam 1 kaynak çeşidi: DMMM referansı (SnapshotRef + DataModelIdentifier + EntityIdentifier + AttributeIdentifier) veya kaynak DatasetFieldRef; alan dönüşümünde 1 MLExecutionRef, doğrudan kaynak eşleştirmesinde 0..1.
- **Basic Attributes:** MappingIdentifier, TargetFieldRef, SourceKind (DMMM_ATTRIBUTE/DATASET_FIELD), ilgili kaynak referansı, TransformationKind (DIRECT/CAST/DERIVED), TransformationDescription (gerektiğinde), ExecutionRef.
- **Business Rules:** DMMM kaynak ref ilgili snapshot'ta gerçek DataModelAttribute'a ve global ATTRIBUTE'a çözülmeli. Doğrudan DMMM mapping hedef dataset'in bağlı snapshot/model bağlamına uymalı. Alanlar arası dönüşümde execution, kaynak dataset'i INPUT ve hedef dataset'i OUTPUT olarak kaydetmiş olmalı. Kendine referans/döngü yok. Dönüşüm açıklaması semantik doğruluğun otomatik kanıtı değildir. Mapping olmayan alanın kaynağı bilinmiyor olabilir; tam izlenebilirlik iddiası yapılmaz.
- **Academic Reference:** DMMM DataModelAttribute, PROV Derivation, OpenLineage field lineage; eşleştirme yerel entegrasyon.
- **Design Rationale:** Bir dataset alanının birden çok kaynağı ve farklı dönüşümleri olabilir; tek AttributeRef yetersizdir.
- **Validation:** XSD choice ve local keyref; PY snapshot/üçlü anahtar, input/output üyeliği, döngü. Negatif: var olmayan DMMM niteliği.

### E08 — AttributeUsage
- **Definition:** Bir MLExecution'ın belirli dataset alanını gerçekten kullandığının kaydıdır. Veri kümesine üyelik gerçek kullanımın kanıtı değildir.
- **Basic Relationships:** 1 DatasetField, 1 MLExecution; kullanımın ait olduğu 1 INPUT MLEvent.
- **Basic Attributes:** UsageIdentifier, FieldRef, ExecutionRef, InputEventRef, UsageRole (FEATURE/LABEL/FILTER/OTHER), ExpectedDatatypeScheme/ExpectedDatatypeName (gerektiğinde).
- **Business Rules:** INPUT event aynı execution'a ve alanın dataset sürümüne ait olmalı. Gerçek kullanım için PLANNED yeterli değildir. Aynı event/field/role tekrar edilmez. İlk senaryoda eğitim için en az bir FEATURE kaydı bulunur. Kullanım kaydının bulunmaması sadece kayıtlı kapsamda kullanımı belirsiz bırakır; örnek testte kayıtların tam olduğu varsayılır.
- **Academic Reference:** MLMD Event, PROV Usage, OpenLineage ve DMMM; alan düzeyi ilişki MLDG-MM yerel uzantısıdır.
- **Design Rationale:** Input dataset içindeki kullanılmayan alanın doğrudan eğitim bağımlılığı sayılmasını önler.
- **Validation:** XSD keyref/enum; PY event-field-execution uyumu. Negatif: başka dataset'in alanı veya OUTPUT olayı.

### E09 — QualityMetric
- **Definition:** Bir kalite özelliğinin nasıl ve hangi birimle ölçüleceğini belirleyen yeniden kullanılabilir tanım.
- **Basic Relationships:** 0..* QualityRule; değerlendirme ölçütü rule üzerinden belirlenir.
- **Basic Attributes:** MetricIdentifier, Name, QualityCharacteristic (COMPLETENESS, DOMAIN_CONFORMANCE; genişletilebilir), MeasurementMethod, Unit (RATIO başlangıç), MethodVersion.
- **Business Rules:** İlk ölçütlerde değer aralığı [0,1]; eksiksizlik = dolu/beklenen değer; domain uygunluğu = uygun/değerlendirilen değer, payda sıfır ise ölçüm belirsiz, PASS sayılamaz. Eksik değerin sayım politikası açıklanmalı.
- **Academic Reference:** ISO/IEC 5259-2 ölçülebilir kalite yaklaşımı; domain uygunluğu yerel kontrol.
- **Design Rationale:** QualityCharacteristic ilk sürümde kontrollü nitelik; bağımsız kayıt gerektirmiyor. Ölçüm yöntemi ise ayrı sürümlenebilir ve kurallarca paylaşılabilir.
- **Validation:** XSD enum ve tip; PY tanınan metot, birim/hesap. Negatif: bilinmeyen ölçüt.

### E10 — QualityRule
- **Definition:** Belirli bir dataset sürümü veya alanına uygulanacak ölçüt ve kabul koşulu.
- **Basic Relationships:** 1 QualityMetric; 1 hedef DATASET artifact, opsiyonel 1 FieldRef (aynı dataset'te); 0..* QualityAssessment; 0..* GovernancePolicy.
- **Basic Attributes:** RuleIdentifier, MetricRef, DatasetRef, FieldRef (0..1), Operator (GE/LE/EQ), Threshold, Description.
- **Business Rules:** Ölçüt birimine uygun eşik; oran için 0–1. Alan bazlı metot için FieldRef zorunlu. Dataset sürümü değiştiğinde yeni hedef kural kaydı oluşturulur; eski kural değiştirilmez.
- **Academic Reference:** 5259-2/-3/-4; eşik ve operatör yerel iş kuralı.
- **Design Rationale:** DOMAIN genel değer alanı, QualityRule belirli ML verisine uygulanacak ölçüm koşuludur; tekrar değil.
- **Validation:** XSD enum, keyref ve decimal; PY birim/target tutarlılığı. Negatif: oran eşiği 1.5.

### E11 — QualityAssessment
- **Definition:** Belirli kuralın belirli zamanda gerçekleşen ölçümünün kanıt ve sonucudur.
- **Basic Relationships:** 1 QualityRule; 1 DATA_VALIDATION türü MLExecution; 0..* PolicyDecision tarafından kanıt olarak kullanılabilir.
- **Basic Attributes:** AssessmentIdentifier, RuleRef, ExecutionRef, AssessedAt, Numerator/Denominator (ölçüt uygun olduğunda), MeasuredValue (belirsizse yok), Result (PASS/FAIL/NOT_EVALUABLE), EvidenceRef (0..1).
- **Business Rules:** Rule hedef dataset'i doğrulama execution'ının INPUT'u olmalı; payda >0 ise 0<=pay<=payda; hesap ve karşılaştırma tutarlı; sıfır payda NOT_EVALUABLE. İlk senaryoda decimal hassasiyet/tolerans Aşama 4'te sabitlenir. Aynı kuralın tekrar değerlendirmeleri yeni kayıt alır.
- **Academic Reference:** 5259-2 ölçüm, 5259-3/-4 yönetim ve süreç.
- **Design Rationale:** Ölçüm sonucu kuraldan bağımsız tarihsel kayıt olmalı. Ayrı QualityResult entity'si gerekmez.
- **Validation:** XSD tip/refs; PY hesap, durum, hedef ve zaman. 980/1000=0.98, eşik 0.99 => FAIL geçerli; PASS yazılması hatalı.

### E12 — ResponsibleParty
- **Definition:** Veri, metadata veya işlem sorumluluğunun atanabileceği kişi, takım veya organizasyonun kaydı.
- **Basic Relationships:** 0..* ResponsibilityAssignment; 0..* PolicyDecision karar vereni.
- **Basic Attributes:** PartyIdentifier, PartyKind (PERSON/TEAM/ORGANIZATION), Name, Description (0..1).
- **Business Rules:** Kimlik benzersiz; gerçek kişi hassas verisi gerekli değildir, örnek takım kimlikleri kullanılır.
- **Academic Reference:** PROV Agent; Tozer Appendix D JOB ROLE/IT EMPLOYEE/RESPONSIBILITY; 38505 yönetişim. Kaynaktaki sınıfların birebir kopyası değil.
- **Design Rationale:** DataModelOwner metin alanı genel veri modeli sahipliğini korur; farklı hedeflerde aynı tarafın farklı sorumlulukları ayrıca kayıtlaştırılır. Gerekiyorsa DataModelOwner kodu party ile eşleştirilir, her mevcut owner için zorunlu party olduğu varsayılmaz.
- **Validation:** XSD key/enum; PY hedef kapsamı ve politika kararı yetkisi.

### E13 — ResponsibilityAssignment
- **Definition:** Bir sorumlu tarafın belirli bir metadata kaydı, artifact, execution veya politika için üstlendiği rolün kaydı.
- **Basic Relationships:** 1 ResponsibleParty; tam 1 hedef (SnapshotRef, ArtifactRef, ExecutionRef veya PolicyRef); hedef başına 0..* atama.
- **Basic Attributes:** AssignmentIdentifier, PartyRef, TargetKind, TargetRef, Role (OWNER/STEWARD/OPERATOR/APPROVER), ValidFrom, ValidTo (0..1).
- **Business Rules:** Hedef türü ve ref uyumlu; zaman aralığı geçerli. Karar yetkisi için ilgili politika üzerinde APPROVER rolü karar tarihinde etkin olmalı. V1 tek owner kuralı zorunlu değil; tamamlanmış eğitimde en az bir OPERATOR kaydı hedeflenir (governance modülü eklendiğinde).
- **Academic Reference:** Tozer Appendix D ASSIGNMENT/RESPONSIBILITY; PROV Activity association ve artifact attribution; 38505.
- **Design Rationale:** DataOwner/DataSteward/ML Engineer gibi rol başına ayrı entity üretmemek; rol hedefe göre değişebilir.
- **Validation:** XSD choice ve keyref; PY zaman ve hedefe uygun rol, karar veren yetkisi.

### E14 — GovernancePolicy
- **Definition:** ML verisinin belirli bir kullanımına ilişkin yönetişim koşullarını ve uygulanacak kalite kurallarını tanımlayan yerel politika kaydı.
- **Basic Relationships:** 1 hedef dataset artifact sürümü; 1..* QualityRule; 0..* ResponsibilityAssignment; 0..* PolicyDecision.
- **Basic Attributes:** PolicyIdentifier, Name, Version, DatasetRef, ApplicableExecutionType (ilk sürüm MODEL_TRAINING), RuleRefs, DecisionMode (ALL_RULES_PASS başlangıç), EffectiveFrom, EffectiveTo (0..1), Description.
- **Business Rules:** Kurallar aynı dataset sürümünü hedeflemeli. İlk sürümde aynı dataset + işlem türü + zaman için çelişen/örtüşen aktif politika yok; bir eğitim veri girdisine en çok bir etkin politika. Yeni dataset sürümüne ayrı policy/rule kaydı. Politika tarihi geçerli olmalı. Gerçek erişim kontrolü veya otomatik eğitim durdurma sistemi kapsam dışı.
- **Academic Reference:** 5259-5 kalite yönetişimi, 38505-1 genel yönetişim; ALL_RULES_PASS yerel kural.
- **Design Rationale:** Kaliteyi ölçmek ile veriyi kullanmaya izin vermek ayrı sorumluluklar.
- **Validation:** XSD refs/enum; PY kapsam ve etkinlik dönemi, kural hedefleri. Negatif: başka dataset'e ait kural.

### E15 — PolicyDecision
- **Definition:** Bir politika kapsamında planlanan veya gerçekleşecek belirli eğitim ve dataset için, kalite kanıtlarına dayanılarak verilen karar kaydıdır.
- **Basic Relationships:** 1 GovernancePolicy, 1 hedef MLExecution, 1 DatasetRef (policy hedefiyle aynı), 1 ResponsibleParty; 0..* QualityAssessment kanıtı (APPROVED için tüm zorunlu kuralların geçerli kanıtı).
- **Basic Attributes:** DecisionIdentifier, PolicyRef, ExecutionRef, DatasetRef, DecidedByRef, DecidedAt, AssessmentRefs, Decision (APPROVED/REJECTED), Reason.
- **Business Rules:** Karar politikaya, dataset sürümüne ve işlem türüne uymalı; yetkili APPROVER; kanıtlar karar öncesine ait, hedef kurallarla eşleşmeli; her kural için en güncel uygun değerlendirme esas alınır. ALL_RULES_PASS için eksik/FAIL/NOT_EVALUABLE kanıtla APPROVED yasak. Yerel aktif politika kapsamındaki gerçekleşmiş eğitim INPUT'u için başlangıçtan önce geçerli APPROVED kararı gerekir; planlanan execution REJECTED ile kayıtlı kalabilir ama gerçekleşmiş kullanım iddia edemez. Kararlar tarihsel kayıttır; yeni karar yeni kimlik. Aşama 4'te çelişen kararlar için deterministik son karar ve etkinlik kuralları kesinleşir.
- **Academic Reference:** 5259-5, 38505; karar kayıt modeli yerel tasarım.
- **Design Rationale:** Politika uygulanmasının kanıtını saklar; FAIL metadata kaydını silmek yerine denetlenebilir karar üretir.
- **Validation:** XSD refs/enum; PY kanıt tamlığı, yetki, zaman ve durum. Negatif: %98 sonucu ile %99 eşikli policy APPROVED.

## 5. Seçilmeyen veya sadeleştirilen kavramlar

| Aday | Karar | Gerekçe |
|---|---|---|
| DataEntity, DataAttribute, ValueDomain, ObjectClass | DMMM yeniden kullan | Aynı global anlamı kopyalama; tam ISO eşdeğerliği iddia edilmez |
| DataModel | DMMM yeniden kullan | İş görünümü ile dataset ayrımı |
| Dataset, TrainedModel, EvaluationResult | MLArtifact.ArtifactKind | Başlangıçta ortak kimlik/sürüm yeterli; türe özgü kurallar PY |
| ArtifactType, ExecutionType, ContextType, LifecycleStage | Enum/attribute | Dinamik tür registry ve tam MLMD uyumluluğu kapsam dışı |
| DatasetVersion | MLArtifact Version + LogicalArtifactIdentifier | Sürüm başına ayrı artifact |
| MetadataRegistration | Ertele | Snapshot ve seçili artifact kayıtlarında yerel durum/tarih/sorumluluk yeterli; genel ISO registry değil |
| FieldRepresentation | DatasetField alanları | Bağımsız kimlik gerekmedi |
| ArtifactDerivation, ModelDependency | Sorgulanan olası ilişki; doğrudan kanıt gerekirse genişlet | Event bağlantısı potansiyel bağımlılığı verir, kesin türetme eşitliği değildir; DatasetMapping açık dönüşüm kanıtı sağlar |
| QualityCharacteristic | QualityMetric kontrollü niteliği | İlk kapsamda ayrı yaşam döngüsü yok |
| QualityResult | QualityAssessment.Result | Ölçümün sonucu tek alan |
| DataOwner, DataSteward, JobRole | ResponsibleParty + ResponsibilityAssignment.Role | Hedefe göre değişen roller; Tozer DataModelOwner korunur |
| AccessPolicy, ComplianceAssessment | Ertele | Genel erişim kontrolü ve dış mevzuat uyumu dönem projesinin ilk sürümü dışında |
| ImpactAssessment | Analiz çıktısı, v0.6 | Bağımsız geçmiş kayıt ihtiyacı gösterilirse entity yapılabilir |
| FOREIGN IDENTIFIER, IDENTIFIER, SUBTYPING, diğer Appendix B entity'leri | DMMM genişletme adayı | Mevcut örnek için zorunlu değil; kaynak sınırlaması devam ediyor |

## 6. Kavramsal ilişki taslağı (Aşama 4 UML'ünün girdisi)

```mermaid
flowchart TD
    C[MLContext] --> A[MLArtifact]
    C --> X[MLExecution]
    A --> E[MLEvent]
    X --> E
    S[DMMMSnapshot] --> D[DMMMMetadata: 8 entity]
    A -->|dataset refers to| S
    A --> F[DatasetField]
    M[DatasetMapping] -->|target or source field| F
    M -->|source reference| D
    U[AttributeUsage] --> F
    U --> E
    U --> X
    Q[QualityMetric] --> R[QualityRule]
    R --> F
    R --> A
    R --> QA[QualityAssessment]
    QA --> X
    P[GovernancePolicy] --> R
    P --> A
    P --> PD[PolicyDecision]
    PD --> QA
    PD --> X
    RP[ResponsibleParty] --> RA[ResponsibilityAssignment]
    RA --> X
    RA --> A
    RA --> S
    RA --> P
    RP --> PD
```

Oklar kavramsal bağlantıyı gösterir; kalıtım, yönlü UML cardinality veya her bağlantının aynı anda zorunlu olduğu anlamına gelmez. E07 ve E13 hedef/kaynak seçimleri alternatiflerdir. Ayrıntılı çokluk ve XML scope tasarımı Aşama 4'te yapılacaktır.

## 7. 21 gereksinim için izlenebilirlik ve kabul testleri

Aşama 1 ve 2 kodları korunmuştur; DQ-04 hem tekrar ölçümü hem dataset sürümü bazlı geçmişi kapsar. Bu testler planlanmış kabul ölçütleridir, çalıştırılmış testler değildir.

| ID | Seçilen karşılık | Kabul testi |
|---|---|---|
| MDR-01 | DMMM keys, tüm domain IDs, snapshot scope | Aynı kimlik reddedilir; snapshotlar arası aynı DMMM kimliği ayrı çözülür; token normalize edilir |
| MDR-02 | DMMM açıklamaları, domain Name/Description | Zorunlu boş tanım reddedilir (DMMM bakım işi) |
| MDR-03 | ATTRIBUTE + DatasetField | Aynı anlamın DECIMAL ve STRING gösterimleri ayrılır |
| MDR-04 | DOMAIN/ATTRIBUTE TYPE + QualityRule | Var olmayan domain reddedilir; gerçek değer uygunluğu ölçülür |
| MDR-05 | DMMMSnapshot, MLArtifact | Eski sürüm korunur; hash uyuşmazlığı reddedilir |
| MDR-06 | Snapshot/artifact durumları, ResponsibleParty, Assignment | Olmayan sorumlu ve geçersiz durum reddedilir; tam registry kapsam dışı |
| MDR-07 | MLArtifact DATASET | Dataset sürümü ve alanları kayıtlıdır |
| DQ-01 | QualityMetric | Bilinmeyen ölçüt reddedilir; hesap yöntemi kayıtlıdır |
| DQ-02 | QualityRule | Hedef, operatör, eşik uyumu; 1.5 oran eşiği reddedilir |
| DQ-03 | QualityAssessment | 0.98 < 0.99 => FAIL; yanlış PASS reddedilir |
| DQ-04 | QualityAssessment, MLExecution, artifact version | V1/V2 ve tekrar ölçümleri ayrı kayıt |
| GOV-01 | GovernancePolicy, ResponsibleParty, Assignment | Olmayan party/policy reddedilir; yetki sorgulanır |
| GOV-02 | PolicyDecision | FAIL/eksik kanıt ile APPROVED reddedilir; REJECTED geçerli kayıt |
| LC-01 | MLExecution | Başlangıçtan önce bitiş reddedilir |
| LC-02 | MLArtifact, Snapshot | V2 eski execution'ı değiştirmez |
| PR-01 | MLEvent | Olmayan artifact/execution reddedilir; gerçek input/output izlenir |
| PR-02 | ResponsibleParty, Assignment | Eğitim operatörü sorgulanabilir |
| PR-03 | DatasetMapping, DatasetField, AttributeUsage | Başka dataset alanının kullanımı reddedilir; kullanılmayan sütun doğrudan etki listesine girmez (tam kayıt varsayımı) |
| IA-01 | Mapping + Usage + Event, impact_analysis.py | Tip değişiminden etkilenen eski training/model adayları bulunur; kesin performans sonucu çıkarılmaz |
| XSD-01 | xs:import, dmmm global element/type | Birleşik XML geçer; yalnız import satırı yeterli değildir |
| XSD-02 | key/keyref + Python | Olmayan snapshot/DMMM üçlü anahtar ve yanlış dataset referansı reddedilir |

## 8. Uçtan uca örnek senaryo ve etki analizi

Mevcut DMMM_Valid.xml'de CUSTOMER.customer_id ve CUSTOMER.total_spending vardır; ML_PURCHASE_DATA bağlamında total_spending üyeliği kayıtlıdır. Aşağıdaki senaryo yeni domain test verisi taslağıdır, mevcut XML'in birebir içeriği değildir. Kullanılmayan alanı test etmek için örnek snapshot kopyasında customer_id için DataModelAttribute üyeliği eklenir. İleride age/purchase_count da örnek kapsamına eklenebilir.

1. S1 snapshot'ı DMMM metadata tanımlarını korur. DS_V1 (logical CUSTOMER_TRAINING_DATA, v1) S1 ve ML_PURCHASE_DATA'ya bağlanır. F_SPEND_V1 DECIMAL(12,2), F_ID_V1 STRING alanları; her ikisi ilgili DMMM bağlamsal niteliğine mapping ile bağlanır. ID alanı feature değildir.
2. MET_COMPLETENESS ölçütü ile R_V1 (DS_V1 / F_SPEND_V1, GE 0.99) oluşturulur. VALIDATE_001 input DS_V1; 1000 değerden 1000'i dolu => 1.00, PASS. DATA_SCIENCE_TEAM operator, DATA_STEWARD approver olarak atanır; P_V1 etkin politika, DECISION_001 APPROVED (training başlangıcından önce).
3. TRAIN_001, DS_V1 INPUT, MODEL_V1 OUTPUT. AttributeUsage F_SPEND_V1 FEATURE, F_ID_V1 için kullanım kaydı yok (test fixture tam kayıt varsayar). MLContext EXP_PURCHASE_PREDICTION. Eski eğitim ve model kayıtları sabitlenir.
4. DS_V2 aynı logical dataset ailesinde yeni sürüm. F_SPEND_V2 STRING, logical field id SPEND aynıdır. Fiziksel tip değişimi tek başına DMMM anlamını değiştirmediği için S1 tekrar kullanılabilir; mantıksal domain değişirse ayrı S2 gerekir. Yeni dataset kaydı eskiye yazılmaz. Yeni değerlendirme VALIDATE_002 ile 980/1000 = 0.98 FAIL. P_V2/R_V2 yeni sürüme özgüdür. TRAIN_002 PLANNED, DECISION_002 REJECTED; gerçek INPUT/OUTPUT olayı yok. APPROVED yazılması semantik hata.
5. Impact algoritması eski/yeni sürümde logical artifact ve logical field kimliğini eşleştirir, temsil veya kaynak metadata değişimini saptar. Eski alanın gerçek AttributeUsage kayıtları, ilgili execution ve OUTPUT artifact'ları izlenir. Alan dönüşümü varsa mapping üzerinden daha ileri bağımlılıklar izlenir. Sonuçta TRAIN_001/MODEL_V1 potansiyel etkilenen olarak raporlanır. F_ID değişikliği bu tam kayıt fixture'ında doğrudan feature etkisi oluşturmaz. Bilinmeyen lineage varsa `UNKNOWN/INCOMPLETE` notu verilir; bağımlılık yokluğu iddiası yapılmaz. Dönüşümün tipi güvenle uyarladığı kanıtlanmadan kesin bozulma veya performans düşüşü söylenmez.

Örnek çıktı (henüz çalıştırılmadı):

```text
Change: CUSTOMER_TRAINING_DATA / SPEND : DECIMAL(12,2) -> STRING
Historical usage: TRAIN_001 / FEATURE
Potentially affected artifact: MODEL_V1
Risk: possible representation incompatibility; review conversion/expected type
Quality of proposed DS_V2: 0.98 < 0.99 => FAIL
Policy decision: REJECTED (TRAIN_002 remains PLANNED)
```

Bu örnekte kalite ve tip değişimi ayrı bulgulardır. Eksiksizlik sonucu tip uyumluluğunu tek başına göstermez.

## 9. Geliştirme planı ve çıkış koşulları

| Aşama 5 sürümü | Kapsam | Çıkış ölçütü |
|---|---|---|
| v0.1 | E01–E04 ML metadata core, minimal import | Artifact, execution, context ve input/output örnekleri |
| v0.2 | E05–E08 DMMM entegrasyonu | Snapshot, field, mapping ve kullanım; bileşik referans kontrolü |
| v0.3 | Lifecycle + provenance kurallarının genişletilmesi | Dönüşüm, zaman, sürüm, üretim ve döngü kontrolleri; yeni entity şart değil |
| v0.4 | E09–E11 kalite | Ölçüm, kural, PASS/FAIL ve tekrar ölçümü |
| v0.5 | E12–E15 governance | Atama, politika, karar ve yetki/kanıt denetimi |
| v0.6 | Impact analysis | Sürüm farkı ve potansiyel bağımlılık sorgusu; yeni entity şart değil |
| v1.0 | Bütünleşik paket | Tüm kabul testleri, UML/XSD uyumluluğu, dokümantasyon |

Aşama 4'te: kesin çokluklar, zorunlu/opsiyonel alanlar, enum listeleri, birleşik XML root ve snapshot serileştirmesi, XSD key/keyref scope, target choice tipleri, kimlik normalizasyonu, zaman ve ölçüm hesap toleransları, governance karar sırası; modül bazlı UML ve veri sözlüğü. Birleşik doğrulama öncesinde Aşama 2'deki v0.4.2 bakım maddeleri (nonblank açıklamalar, xs:token uyumlu Python normalizasyonu, örnek ve test düzeltmeleri) tamamlanmalı. Yeni şema veya mevcut dosya değişikliği bu aşamada yapılmadı.

Aşama 3 çıkış durumu: 15 entity seçimi, alternatif aday kararları, tanım/ilişki/nitelik/iş kuralı/akademik dayanak/doğrulama taslakları, 21 gereksinimin eşleştirmesi, örnek senaryo ve geliştirme planı tamamlandı. Aşama 4 nihai model sözleşmesi ve Aşama 5 teknik uygulama bekliyor.

## 10. Kaynakça ve kaynak kullanım sınırları

1. Tozer, G. (1999). *Metadata Management for Information Control and Business Success*. Artech House. Appendix A s. 213–216; Appendix B s. 217–245; Appendix D s. 269–282. ISBN 0-89006-280-3. Projede mevcut kitap.
2. TensorFlow, [ML Metadata guide](https://www.tensorflow.org/tfx/guide/mlmd). Artifact, Execution, Event, Context ve ilişkileri; teknik kaynak, ISO standardı değil.
3. W3C (2013), [PROV-DM](https://www.w3.org/TR/prov-dm/), özellikle §5.1–5.3; [PROV-CONSTRAINTS](https://www.w3.org/TR/prov-constraints/). Açık Recommendation; yerel subset, tam PROV uyumluluğu iddiası yok.
4. OpenLineage, [Column Level Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/) ve [Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/lineage/). Teknik referans; sütun düzeyi lineage zaten bilinen bir yaklaşımdır, MLDG-MM'nin katkısı Tozer, ML metadata ve governance kavramlarının yerel bütünleştirilmesidir. Yeni facet önceki facet'in kapsadığı ilişkileri devralır; format implementasyonu hedeflenmiyor.
5. ISO/IEC 11179-3:2023 [common registry metamodel](https://www.iso.org/standard/78915.html), [-30:2023 basic attributes](https://www.iso.org/standard/81743.html), [-31:2023 data description](https://www.iso.org/standard/78925.html), [-33:2023 data set registration](https://www.iso.org/standard/81725.html), [-6:2023 registration](https://www.iso.org/standard/78916.html). Katalog ve önceki analiz; yerel Snapshot ve DatasetField birebir ISO sınıfı değil.
6. ISO/IEC 5259-2:2024 [data quality measures](https://www.iso.org/standard/81860.html), [-3:2024](https://www.iso.org/standard/81092.html), [-4:2024](https://www.iso.org/standard/81093.html), [-5:2025 governance](https://www.iso.org/standard/5259-5). Annex B tam UML erişimi henüz yok; burada yerel kalite alt modeli önerildi.
7. ISO/IEC 8183:2023 [AI data life cycle framework](https://www.iso.org/standard/83002.html). Yaşam döngüsü faaliyetlerine dayanak; yerel execution enum birebir aktarım değil.
8. ISO/IEC 38505-1:2026 [Governance of data](https://www.iso.org/standard/87195.html). Organizasyonel çerçeve; yerel policy ve decision sınıfları standardın zorunlu modeli değil.
9. W3C [XML Schema 1.0 Structures](https://www.w3.org/TR/xmlschema-1/) ve [Datatypes](https://www.w3.org/TR/xmlschema-2/).
10. T.C. Ticaret Bakanlığı, [Ulusal Veri Sözlüğü Projesi](https://strateji.ticaret.gov.tr/data/663dfc6f13b876b26075b596/Ulusal%20Veri%20S%C3%B6zl%C3%BC%C4%9F%C3%BC%20Projesi%2010.05.2024.pdf), 2024, s.7. TS ISO/IEC 11179 ailesinin ulusal kullanımına kanıt; tüm baskılar ve diğer TSE karşılıkları teyit edilmedi.
11. Proje içi dokümanlar: `Standards_Analysis.md` (21 gereksinim); `DMMM_Standards_Alignment.md` (ADR-01–06); `Data_Model_Baglantilari_Aciklama.md`; `UML_XSD_Uyumluluk_ve_Sinirlar.md`; `DMMM_Core.xsd` v0.4.1.

**Sonuç:** Bu metamodel seçimi kaynaklardan yararlanılarak oluşturulmuş yerel kapsamdır. Tam ISO/TS, MLMD, OpenLineage veya PROV uygunluğu, gerçek pipeline gözlemlenmesi ve kurumsal politika yaptırımı iddia edilmez. Seçim gerekçeleri ve doğrulama hedefleri açık; teknik kanıt sonraki aşamalarda üretilecektir.

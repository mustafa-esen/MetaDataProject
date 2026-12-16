# MLDG-MM — Machine Learning Data Governance Management Metamodel

**Release:** v1.0-RC2 (Project & Test Refactoring). DMMM Core XSD v0.4.1, MLDG-MM XSD v0.5, RC1 semantic validation profile and v0.6 impact analysis are unchanged. This is a release candidate, not the final academic submission.

## Purpose and scope

The project extends a selected eight-entity subset of Guy Tozer's Data Management Metamodel (1999, Appendix B) with 15 ML data-governance entities. It uses separate namespaces and `xs:import` to combine the two models. The example contains synthetic metadata, not actual trained models or customer data.

The three primary submission files are:

| File | Purpose |
|---|---|
| `DMMM_Core.xsd` | General data-management metamodel (8 entities) |
| `MLDG_MM.xsd` | Domain schema (15 entities), imports DMMM |
| `MLDG_MM_Example.xml` | Integrated example metadata |

Keep the XSD files together. `DMMM_Valid.xml` and `DMMM_Valid_With_ValueCheck.xml` are standalone examples; the latter demonstrates the paired value-check fields. RC1 separates the customer and order identifier domains in these standalone examples.

## Installation

Python 3.10+ is required by the source syntax; tested here on Python 3.13.5 / lxml 6.1.1. Use your existing `.venv` if available, otherwise:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-mldg.txt
```

## All validation and regression tests

From the project directory:

```bash
source .venv/bin/activate
python tests/run_all.py
```

Expected: 360/360 tests and controls (plus main XML validation). The counts overlap in part; this is not a claim of 360 independent requirements. The runner uses the current interpreter, checks each subprocess exit status and expected count, and writes `tests/final_test_results.txt`. It returns nonzero if any suite fails or its expected summary is missing.

| Individual command | Expected |
|---|---|
| `python tests/validate_mldg.py` | Main XML valid; RC1 semantic profile |
| `python tests/run_tests.py` | 276 domain tests |
| `python tests/test_impact_analysis.py` | 43 tests |
| `python tests/check_core_import.py` | 3 import checks |
| `python tests/validate.py` | 15 DMMM tests (2 valid + 13 generated negative) |
| `python tests/test_hardening.py` | 23 tests |

`python tests/test_dmmm.py` is an alternative entry point to the same 15 DMMM tests, not an additional suite. Both DMMM and domain negative fixtures are generated in temporary directories. No persistent `Invalid_*.xml` or `fixtures/` folder is required. Individual scripts also regenerate `test_results.txt`, `mldg_test_results.txt`, `mldg_test_results.json`, and `core_import_checks.txt` under `tests/`. Those reports are excluded from the clean distribution; the aggregate report is included. Running the domain suite with `--keep-failures` is an explicit diagnostic option.

For XSD-only validation, if `xmllint` is installed:

```bash
xmllint --noout --schema DMMM_Core.xsd DMMM_Valid.xml
xmllint --noout --schema MLDG_MM.xsd MLDG_MM_Example.xml
```

XSD-only validation does not prove that semantic business rules pass. Shared safe XML parsing and DMMM checks are implemented in `tests/xml_common.py`.

## Impact analysis

```bash
python impact_analysis.py dataset DS_V1 DS_V2
python impact_analysis.py snapshot S1 S2 ML_PURCHASE_DATA CUSTOMER total_spending
python impact_analysis.py --json impact_report_rc2.json dataset DS_V1 DS_V2
```

`--xml path.xml` selects another compatible document. JSON output refuses to overwrite an existing file. The canonical example report is `docs/MLDG_MM_v0.6_Example_Impact.json`. The analyzer reports documented dependencies and potential risks, not proven performance degradation, notification delivery, or runtime policy enforcement.

## Project documentation

- `docs/Standards_Analysis.md`, `docs/DMMM_Standards_Alignment.md`: standards-derived requirements and design alignment.
- `docs/MLDG_MM_Entity_Selection.md`, `docs/MLDG_MM_Metamodel_Design.md`: selection, conceptual design and implementation contract.
- `docs/MLDG_MM_v0.*_Implementation.md`: historical releases.
- `docs/MLDG_MM_v1.0_RC1_Hardening.md`: corrections and semantic-profile decisions.
- `docs/MLDG_MM_v1.0_RC2_Refactoring.md`: current file layout, test migration and safe update instructions.
- `diagrams/MLDG_MM_UML_Overview.png`: existing architecture overview; detailed final UML remains pending.

Historical documents describe the state at their respective releases, including filenames no longer present in RC2. This README supersedes their setup and file-copy instructions.

## Boundaries and next steps

The selected DMMM subset deliberately omits IDENTIFIER, FOREIGN IDENTIFIER, SUBTYPING and other concepts; XML keys are not Tozer's business IDENTIFIER entity. The original RELATIONSHIP–FOREIGN IDENTIFIER requirement is not implemented. The metadata model uses selected standard-derived principles, not certified ISO/TSE conformity. Quality ratios are validated against recorded counts; no actual CSV measurement is performed. Policy approval is required where an active policy applies. DIRECT nullability differences and mapping-only changes remain outside current impact comparison rules. Snapshot history is represented, not cryptographically authenticated or proven immutable.

Final UML, 21-requirement traceability, final release validation and academic report/presentation remain next. Do not include `.venv`, `.git`, caches or macOS archive metadata in a submission. Keep local Git history and backups outside the clean delivery archive.

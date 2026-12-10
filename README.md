# Group 67 — Renewable-Energy Installation Inspection and Commissioning Assistant

**Course:** BITS Pilani WILP, Conversational AI (AIMLCZG521)  
**Assessment:** Assignment 1 — Phase I  
**Status:** Runnable academic prototype; execution evidence must be captured in BITS Prayogshala.
**Repository:** https://github.com/aryanjain17/ConvAPI_Assignment_1

## Purpose
A context-aware conversational workflow that tracks mandatory renewable-energy installation checks and prevents a site from being marked commissioned while any mandatory check is pending, failed, or lacks evidence. The current demonstration dataset is synthetic.

## Architecture
```mermaid
flowchart TD
 U[Inspector / Engineer] --> UI[Streamlit Chat + Forms]
 UI --> DM[Dialogue Manager / Session Context]
 DM --> BL[Application & Validation Logic]
 BL --> DB[(SQLite: Sites and Checks)]
 BL --> RESP[Status / Clarification / Gate Decision]
 RESP --> UI
```

## Modules
- `app.py`: Streamlit interface, chat history, forms, status dashboard.
- `src/assistant.py`: dialogue manager, SQLite persistence, checklist validation and commissioning gate.
- `src/utils.py`: shared validation and SQLite connection helpers.
- `src/seeding.py`: opt-in synthetic inspection data seeder; existing sites are never changed.
- `tests/test_assistant.py`: automated functional and negative tests.

## Prerequisites and setup
Python 3.10+ recommended. Streamlit 1.54+ is required for the current full-width layout API.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```
The local SQLite database `inspection.db` is created automatically beside the project root on first use. Do not commit the database if it contains non-synthetic site data.

Use **Load synthetic demo scenarios** in the sidebar to add the passed, failed, and pending examples. The operation adds only missing demo site IDs and never overwrites existing site records. The dashboard shows their check counts and details. The same operation is available programmatically through `seed_demo_data()` in `src.seeding`.

## Tests
```bash
pytest -q
```
The tests cover site creation, mandatory-check validation, commissioning gates, synthetic-data seeding, multi-turn context, and recovery after a missing-site clarification. Record the actual terminal output and environment versions from BITS Prayogshala in the report/evidence package; local tests do not establish that environment requirement.

## Demonstration workflow
1. Register site `SOLAR-001` / `North Ridge Solar`.
2. Ask `show checks for SOLAR-001`.
3. In the sidebar, update each check. A `PASS` requires an evidence reference.
4. Attempt commissioning before completing checks; it must be blocked.
5. Mark every mandatory check `PASS` with evidence and retry with an approval identity. The UI explicitly calls this a **simulated** commissioning action.

## Conversational examples
- `Create site for SOLAR-001 North Ridge Solar`
- `Show checks for SOLAR-001`
- `Commission SOLAR-001`
- `Approve by Demo Supervisor` (after the approval prompt)

## Safety and scope limitations
This software is a coursework prototype, not a certified electrical inspection tool. It does not interpret electrical measurements, verify the authenticity of uploaded evidence, provide engineering advice, or issue a legally valid commissioning certificate. The six checklist items are illustrative and must be reviewed by a qualified domain expert against the applicable approved project specifications and standards before any real-world use. Commissioning is explicitly labelled simulated. No external tools or physical equipment are actuated.

## Reproducibility record
Fill this table from the actual BITS Prayogshala run; do not infer values.
| Item | Record |
|---|---|
| Python version | [capture] |
| OS / Prayogshala environment | [capture] |
| Streamlit / pandas / pytest versions | [capture with `pip show`] |
| Model identifier / quantization | Not applicable — deterministic rule-based Phase I; no LLM model |
| Inference framework / batch size | Not applicable |
| Test command and date | [capture] |
| Test output | [paste actual output] |

Evaluation metrics and their Phase I acceptance thresholds are defined in [`docs/architecture.md`](docs/architecture.md#evaluation-metrics-and-acceptance-thresholds).

## Team identity
| Member | Registration number |
|---|---|
| Aryan Jain | 2025AB05273 |
| Ravi Singh Bhadauria | 2025AB05247 |
| HARISHANKAR JALAN | 2025AA05904 |
| Khan Nabeel Aijazullah | 2025AA05942 |

Development environment required by the assignment: **BITS Prayogshala**. The group has not yet supplied a confirmed coordinator designation or verified individual module ownership. See `CONTRIBUTIONS.md`; complete it using actual work, commits and video timestamps. Do not treat the current starter-code layout as proof that every member has completed an individual contribution.

## Phase II continuity plan
Extend the same repository with standards-based RAG using approved documents, passage-level citations, image-assisted inspection support, defect prioritisation, and approval-controlled commissioning. Preserve the Phase I baseline with Git tag `assignment-1`.

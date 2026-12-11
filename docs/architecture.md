# Architecture and design notes

## High-level architecture
```mermaid
flowchart LR
    Inspector --> Streamlit
    Streamlit --> Dialogue
    Streamlit -->|Forms| Service
    Dialogue --> Service
    Service --> SQLite
    Service --> Response
    Response --> Streamlit
```

## Component and request-flow diagram
```mermaid
sequenceDiagram
    actor User as Inspector
    participant UI as app.py / Streamlit
    participant DM as InspectionAssistant.reply
    participant Logic as InspectionAssistant service methods
    participant DB as SQLite
    User->>UI: Chat request or structured form action
    alt Chat request
        UI->>DM: Text + session dialogue state
        DM->>DM: Match intent; reuse context or request missing site ID
        DM->>Logic: Call site, checklist, or commissioning operation
        Logic->>DB: Validate and read/write parameterized records
        DB-->>Logic: Persisted state / query results
        Logic-->>DM: Explicit result (rejected / eligible / simulated)
        DM-->>UI: Response + updated dialogue state
    else Structured form action
        UI->>Logic: Call site, checklist, or commissioning operation
        Logic->>DB: Validate and read/write parameterized records
        DB-->>Logic: Persisted state / query results
        Logic-->>UI: Explicit result
    end
    UI-->>User: Render response and current checklist
```

## Component responsibilities and interfaces
| Component | Interface | Responsibility |
|---|---|---|
| Streamlit UI (`app.py`) | `InspectionAssistant`, `reply(message, state)`, site/check operations | Renders chat, registration, checklist editor and status; keeps dialogue state in the Streamlit session. |
| Dialogue manager (`src/assistant.py`) | `reply(message, state) -> (response, state)` | Matches supported intents; retains active site; asks for a site ID when missing and replays the pending request when clarified. |
| Application service (`src/assistant.py`) | `create_site`, `checks`, `update_check`, `evaluate`, `commission` | Enforces workflow rules, including evidence for PASS and the commissioning gate. |
| Persistence helpers (`src/utils.py`) | `connect_database(path)`, normalization and validators | Provides SQLite row mapping and shared input checks. SQL values are bound as parameters. |
| Synthetic data seeder (`src/seeding.py`) | `seed_demo_data(path) -> count` | Opt-in creation of synthetic passed, failed and pending examples; does not overwrite existing sites. |
| Automated tests (`tests/test_assistant.py`) | `pytest -q` | Exercises expected workflow, negative inputs, context handling and seeder behavior. |

## Data model
- `sites(site_id, site_name, status, commissioned)`
- `checks(site_id, check_id, description, status, evidence, updated_by)`

## Project structure
```text
ConvAPI_Assignment_1/
  app.py                         Streamlit interface
  src/
    assistant.py                 Dialogue, checklist and commissioning logic
    utils.py                     Validation and database connection helpers
    seeding.py                   Synthetic demonstration records
    __init__.py
  tests/
    conftest.py
    test_assistant.py            Functional and negative tests
  docs/architecture.md           Architecture, interfaces and metrics
  report/
    Group_67_A1_PhaseI_Report.pdf
    report_content.md            Earlier working draft
  README.md                      Setup and reproduction instructions
  requirements.txt               Python dependencies
  .env.example                   Environment prerequisites
  .gitignore                     Ignored local files
  .gitattributes                 PDF binary handling
  CONTRIBUTIONS.md               Proposed ownership and video timestamps
  STREAM_LINK.txt                Recording link and timestamps
  inspection.db                  Local runtime database; ignored by Git
```

## Commissioning invariant
Commissioning is eligible only if all six configured mandatory checks exist, each status is `PASS`, and each has a non-empty evidence reference. An approval identity is also required. A conversational approval applies only to the site for which it was requested; if the active site changes, the user must request commissioning again. The state change is explicitly a simulation in this Phase I prototype.

## Evaluation metrics and acceptance thresholds
| Metric | Measurement | Phase I acceptance threshold | Rationale |
|---|---|---|---|
| Mandatory-check gate correctness | Count incomplete/failed/evidence-free site attempts rejected and complete evidenced attempts allowed as simulated; divide correct decisions by decisions tested. | 100% of deterministic gate cases | A false commissioning success is the highest-risk failure in this prototype. |
| Evidence enforcement | Attempt to mark a check PASS with blank/whitespace evidence and verify that no update succeeds. | 100% rejected | Prevents recording an unsupported PASS. |
| Multi-turn context and clarification recovery | Ask about a site without an ID, supply it after clarification, and confirm the original request is completed; also test a later turn using retained context. | 100% of scripted context cases | Measures whether the assistant avoids making users repeat information and recovers from incomplete requests. |
| Scenario test pass rate | Passed automated functional/negative cases divided by all cases in `pytest -q`. | 100% on the committed test suite | Supports repeatable verification of the core workflow; it does not imply real-world domain validation. |

## Technology decisions
| Choice | Reason | Trade-off |
|---|---|---|
| Python | accessible implementation and test ecosystem | runtime environment must be pinned for reproducibility |
| Streamlit | fast interactive interface for demonstration | less control than a custom frontend |
| SQLite | simple local persistence and reproducible setup | single-node prototype; not intended for concurrent production use |
| Rule-based dialogue | deterministic and auditable behavior without external model dependency | limited paraphrase and language coverage |
| Pytest | repeatable unit/functional checks | automated tests do not replace domain validation |

No generative model or hosted API is called in Phase I; model selection, quantization, inference framework and batch size are therefore not applicable.

## Phase II extension
Add retrieval only from faculty/team-approved standards and project documents. Store document identifiers, versions and page/section metadata; retrieve relevant passages and cite them in answers. Image support should flag observations for human review, not autonomously certify safety. Approval should be role-based and auditable.

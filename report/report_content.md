# BITS Pilani WILP — Conversational AI (AIMLCZG521)
## Assignment 1 — Phase I: System Design and Core Implementation
### Group 67: Renewable-Energy Installation Inspection and Commissioning Assistant

**Report source note:** This Markdown is an earlier working draft. The current ordered submission report, including its architecture diagram, screenshot pages, contribution timestamps and clickable links, is `Group_67_A1_PhaseI_Report.pdf`. Do not regenerate the PDF from this draft without incorporating those updates.

**Group members:**
1. Aryan Jain — 2025AB05273
2. Ravi Singh Bhadauria — 2025AB05247
3. HARISHANKAR JALAN — 2025AA05904
4. Khan Nabeel Aijazullah — 2025AA05942

**GitHub repository:** https://github.com/aryanjain17/ConvAPI_Assignment_1
**Streamlit application:** https://conversationaiassignmentgroup67.streamlit.app/
**Microsoft Stream recording:** [Open the group recording][recording].

[recording]: https://wilpbitspilaniacin0-my.sharepoint.com/:v:/g/personal/2025ab05273_wilp_bits-pilani_ac_in/IQCYC0cElM7iQ5feqt6SuXyDAXvXSaEs9_UKeiVMBonLWEs?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJTdHJlYW1XZWJBcHAiLCJyZWZlcnJhbFZpZXciOiJTaGFyZURpYWxvZy1MaW5rIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXcifX0%3D&e=afoVhw&isSPOFile=1&xsdata=MDV8MDJ8fDI4YWE5Y2YxYzNlZjQ3NzQxZWMyMDhkZjU3OTkxNGE3fGUyNGFjMDk0ZWZkODRhNmI5OGQ1YTEyOWIzMmE4YzlhfDB8MHw2MzkzMjU5ODcwOTgwMDkyODJ8VW5rbm93bnxWR1ZoYlhOVFpXTjFjbWwwZVZObGNuWnBZMlY4ZXlKRFFTSTZJbFJsWVcxelgwRlVWRk5sY25acFkyVmZVMUJQVEU5R0lpd2lWaUk2SWpBdU1DNHdNREF3SWl3aVVDSTZJbGRwYmpNeUlpd2lRVTRpT2lKUGRHaGxjaUlzSWxkVUlqb3hNWDA9fDF8TDJOb1lYUnpMekU1T2pSaU9HRmlOelZrTjJNMk5EUmxaVFpoWXpSa01USXdaVGhtWXpsaE1UYzVRSFJvY21WaFpDNTJNaTl0WlhOellXZGxjeTh4TnprM01EQXhPVEEzTnpVeHxkMGFlNjVjYTUyYjg0Y2VkMWVjMjA4ZGY1Nzk5MTRhN3w2M2IzZThlOTM2MTU0Y2ZjODVlN2VhNzIyYWQ4YzU5ZQ%3D%3D&sdata=UVd5YVRUWk8vRDBIREpnQ3JqZVZaSmU5VHNEd0krc01ZMHJ1clgwMzFSZz0%3D&ovuser=e24ac094-efd8-4a6b-98d5-a129b32a8c9a%2C2025ab05247%40wilp.bits-pilani.ac.in

**Commit references:** Aryan / `aryanjain17`: `a34bc27`; Ravi / `BhadauriaR`: `9ac65b5`, `05631c5`, `3122bbd`, `46499e2`; Harishankar / `2025aa05904`: `1f05811`; Khan / `2025AA05942`: `cb7911e`.

**Development environment specified by the group:** BITS Prayogshala. Prayogshala execution, screenshots and logs remain to be captured. **Coordinator:** Aryan Jain.

**Submission status:** Draft technical report and runnable prototype. Complete the marked team, Prayogshala, repository and recording evidence before LMS submission.

## Abstract
This project implements a conversational workflow assistant for renewable-energy installation inspections. It maintains a site-specific checklist, records PASS/FAIL/PENDING results and evidence references, retains the active site context across conversational turns, and applies a deterministic commissioning gate. A site is eligible only when all configured mandatory checks are PASS and have evidence references, and an approval identity is supplied. The commissioning operation is explicitly simulated; the prototype does not certify electrical safety or operate real equipment.

## 1. Problem definition and scope
Installation and commissioning workflows depend on complete inspection records, component checks and commissioning evidence. Missing mandatory verification can result in premature commissioning. The proposed assistant helps inspectors and commissioning engineers track the record and understand why a site is or is not eligible.

**Target users:** solar installation engineers, site inspectors, commissioning engineers and project supervisors.

**Measurable objectives:** create exactly six configured mandatory checks for each new site; reject every PASS update without non-blank evidence; reject every commissioning attempt with an incomplete or failed check; and pass all committed scripted context/gate tests (target 100%). These thresholds apply to the prototype test workload, not real-world inspection accuracy.

**Boundaries:** synthetic data only; no external actions; no real electrical measurement or image interpretation; no standards certification; no real commissioning approval.

## 2. Five conversational use cases
| # | User input | Expected assistant behavior | Expected output | Success criterion |
|---|---|---|---|---|
| 1 | “Create site for SOLAR-001 North Ridge Solar” | Creates a site and six mandatory checks | “Created inspection record for SOLAR-001 with 6 mandatory checks.” | Site and all six checks appear in SQLite |
| 2 | “Show checks for SOLAR-001” | Displays status and evidence for each check | “SOLAR-001: 0/6 checks complete” followed by the checklist | All configured checks are listed |
| 3 | “Show missing checks” after a previous site turn | Reuses active site context | Site ID and outstanding mandatory checks are shown without asking for the ID again | Context test passes without repeating site ID |
| 4 | “Commission SOLAR-001” while checks are incomplete | Blocks the action and explains missing requirements | “NOT eligible: mandatory checks or evidence remain incomplete.” | No commissioned state is written |
| 5 | “Approve by Demo Supervisor” after completing all checks and requesting commissioning | Requires approval identity and records simulated commissioning | “SIMULATED commissioning recorded for SOLAR-001…” | Success message explicitly says SIMULATED; no real action is performed |

## 3. Requirements
**Functional:** site registration; six mandatory checks; status updates; evidence reference required for PASS; progress and missing-check view; context retention; commissioning eligibility evaluation; explicit approval identity; graceful invalid-input handling.

**Non-functional:** local reproducibility; parameterised SQL; transparent deterministic gate; no secrets; clear simulation labeling; unit tests for core rules.

### Evaluation metrics
| Metric | Measurement and Phase I threshold |
|---|---|
| Commissioning-gate correctness | Correct decisions / deterministic incomplete and complete cases; target 100%. Incomplete, failed or evidence-free checks must never result in commissioning success. |
| PASS evidence enforcement | Blank/whitespace evidence attempts rejected; target 100%. |
| Context and clarification recovery | Scripted follow-up and context tests successfully use the supplied site without asking for it again; target 100%. |
| Test pass rate | Passed automated cases / all committed pytest cases; target 100%. A passing suite is not a substitute for domain approval or Prayogshala evidence. |

## 4. Architecture and design
The Streamlit interface calls a Python dialogue manager and application service. The service validates inputs and persists site/check state in SQLite. The dialogue manager stores active site ID and pending clarification state in the Streamlit session. Responses show the result or request missing information. See `docs/architecture.md` and `README.md` for component responsibilities and the data model.

**Data flow:** user text/form → input validation and intent handling → active conversation context → application rule → SQLite read/write → response generation → interface. High-level architecture, component responsibilities, and a user-to-response sequence are documented in `docs/architecture.md`.

**Commissioning invariant:** every configured mandatory check must exist, be PASS and contain a non-empty evidence reference; an approval identity is required. Otherwise the request is rejected without changing the commissioned flag.

## 5. Technology decisions
| Component | Selection | Rationale / trade-off |
|---|---|---|
| Language | Python | accessible and testable; environment must be recorded |
| UI | Streamlit | rapid interactive demonstration; less frontend flexibility |
| Persistence | SQLite | zero-service local DB; not a production concurrent database |
| Dialogue | deterministic rules + session state | auditable and reproducible; limited language coverage |
| Tests | Pytest | repeatable checks; cannot replace domain review |
| LLM / quantization | Not used in Phase I | workflow correctness is deterministic; no model identifier, inference framework or quantization applies |

## 6. Implementation
Source files: `app.py`, `src/assistant.py`, and `tests/test_assistant.py`. The assistant creates the schema automatically. User-supplied values are passed through parameterised SQL. The interface provides a chat, site registration, check update form, status view and simulated commissioning action. Run using `streamlit run app.py`.

## 7. Conversation transcripts (expected demonstrations)
**Transcript A — site registration**
- User: Create site for SOLAR-001 North Ridge Solar
- Assistant: Created inspection record for SOLAR-001 with 6 mandatory checks.

**Transcript B — context retention**
- User: Show checks for SOLAR-001
- Assistant: Shows six check statuses and indicates incomplete requirements.
- User: Show missing checks
- Assistant: Reuses SOLAR-001 context and shows the same site's outstanding requirements.

**Transcript C — negative commissioning gate**
- User: Commission SOLAR-001
- Assistant: Requests explicit approval identity.
- User: Approve by Demo Supervisor
- Assistant: SOLAR-001 is NOT eligible; mandatory checks or evidence remain incomplete. No commissioning action is performed.

**Transcript D — completed demonstration**
- Inspector marks all six checks PASS with evidence references.
- User: Commission SOLAR-001
- Assistant: Requests approval identity.
- User: Approve by Demo Supervisor
- Assistant: SIMULATED commissioning recorded. This is a demo workflow, not a real-world electrical approval.

Capture actual application transcripts in Prayogshala; the above are designed demonstration scripts, not claimed screenshots.

## 8. Initial testing
Local development test command: `pytest -q`. The local run recorded during this repository review completed **14 tests passed**. Tests cover site creation, duplicate rejection, evidence-required PASS, incomplete commissioning rejection, complete-check commissioning simulation, invalid status, unknown site, multi-turn context retention, missing-site clarification recovery, approval follow-up context, validation helpers, synthetic seeding and failed-check blocking. This local run does not satisfy the required BITS Prayogshala execution evidence.

| Test | Expected | Local actual |
|---|---|---|
| Create site | Site and six checks created | PASS |
| Duplicate site | Reject duplicate | PASS |
| PASS without evidence | Reject update | PASS |
| Commission incomplete site | Block | PASS |
| All checks PASS with evidence + approver | Simulated commissioning | PASS |
| Invalid status | Reject status | PASS |
| Unknown site | Graceful error | PASS |
| Multi-turn context | Reuse prior site | PASS |
| Missing-site clarification | Request and then use site ID; replay original request | PASS |
| Approval follow-up | Preserve site context | PASS |

**Evidence qualification:** these results are from the available local development environment, not BITS Prayogshala. Re-run in Prayogshala and attach terminal output/screenshots before claiming compliance with the assignment's environment requirement. Record Python and package versions from the actual environment.

## 9. Limitations and risks
The mandatory checks are illustrative and require domain-expert validation against approved project specifications and applicable standards. Evidence references are text fields; authenticity is not verified. There is no image model, RAG, role-based authentication, audit log, notification, concurrency control or external system integration in Phase I. The dialogue manager supports a limited set of command patterns. SQLite is suitable for a prototype, not production multi-user use. The system must not be used as an engineering or safety certification tool.

## 10. Phase II extension
Use approved standards and installation documents as a controlled RAG corpus. Preserve source title, revision, page/section and retrieval citations. Add image-assisted defect observations with human review, defect prioritisation, role-based approval, immutable audit events and a controlled commissioning workflow. Maintain this repository and tag the Phase I baseline `assignment-1`.

## 11. Four-member contribution matrix
| Member | Registration no. | Proposed technical module / tasks | Files / commit references | Video timestamp |
|---|---|---|---|---|
| Aryan Jain | 2025AB05273 | Streamlit interface | `app.py`; `a34bc27` | 00:00–02:35 |
| Ravi Singh Bhadauria | 2025AB05247 | Dialogue management | `src/assistant.py`; `9ac65b5`, `05631c5`, `3122bbd`, `46499e2` | 02:36–05:57 |
| HARISHANKAR JALAN | 2025AA05904 | SQLite and validation | `src/assistant.py`, `src/utils.py`; `1f05811` | 05:58–09:00 |
| Khan Nabeel Aijazullah | 2025AA05942 | Checklist and commissioning rules | `src/assistant.py`, `src/seeding.py`; `cb7911e` | 09:01–14:01 |

## 12. Reproduction and submission checklist
- [ ] Run `pip install -r requirements.txt` in BITS Prayogshala and record the environment details.
- [ ] Run `pytest -q`; save actual output and screenshots.
- [ ] Run `streamlit run app.py`; capture startup and five use cases plus two negative cases.
- [ ] Record Python, Streamlit, pandas and pytest versions.
- [x] Add the four member names and registration numbers supplied by the group.
- [ ] Record each member’s actual owned files/tasks, commits and signatures.
- [ ] Push source to GitHub, verify commit history and create tag `assignment-1`.
- [ ] Record 12–20 minute screen-and-voice demonstration; test Stream access.
- [ ] Add working GitHub and Stream URLs.
- [ ] Export final PDF using required filename `Group_[ID]_A1_PhaseI_Report.pdf`.

## References
1. BITS Pilani WILP, *Assignment 1 — Phase I: Conversational AI System Design and Core Implementation*, AIMLCZG521, S1-26, especially pages 1–7.
2. Streamlit documentation: https://docs.streamlit.io/
3. Python documentation: https://docs.python.org/3/
4. SQLite documentation: https://www.sqlite.org/docs.html
5. Pytest documentation: https://docs.pytest.org/

## AI assistance disclosure
OpenAI ChatGPT was used to assist with initial project structuring, drafting, code generation and test-case design. The team must review, understand, execute and validate every generated component, make its own documented contributions, and update this disclosure to accurately reflect actual use and any subsequent modifications.

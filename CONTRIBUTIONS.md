# Individual contribution declaration — Group 67

**Project:** Renewable-Energy Installation Inspection and Commissioning Assistant  
**Course:** BITS Pilani WILP — Conversational AI (AIMLCZG521)  
**Coordinator:** Aryan Jain  
**Development environment:** BITS Prayogshala (execution evidence still to be captured)

The assignment requires exactly four members, demonstrable technical ownership, repository evidence and an individual video demonstration. Names and registration numbers below were supplied by the group.

## Proposed equal technical allocation

The following is a balanced work plan, not a claim that the work has already been completed by these members. Each member should implement and understand their assigned module, add or maintain its focused tests, make their own traceable commits, and demonstrate it in the recording. Update the table with actual ownership and outcomes after the team confirms and completes the work.

The challenge accounts below were supplied or confirmed by the group.

| Member | Registration number | Planned module and files/functions | Focused validation/evidence | Challenge and resolution |
|---|---|---|---|---|
| Aryan Jain | 2025AB05273 | Streamlit interface: `app.py` site registration, checklist editor, status view and chat UI | Demonstrate site registration, status display and check update through the running interface; record UI evidence | Port 8501 was in use and a mistyped `--server.headless` flag produced an invalid port error. The resolution was to diagnose the command and run `python -m streamlit run app.py` on an available port. |
| Ravi Singh Bhadauria | 2025AB05247 | Dialogue management: `InspectionAssistant.reply` in `src/assistant.py`, including intent routing, conversation context and clarification | Run multi-turn, missing-site clarification and approval-follow-up tests; explain state handling | An incomplete site-creation request lacked a name. The assistant asks for both ID and name and retains the pending state until the next message. |
| HARISHANKAR JALAN | 2025AA05904 | Persistence and input validation: database initialization/connection in `src/assistant.py` and helpers in `src/utils.py` | Demonstrate record creation, duplicate/invalid input handling and persistence tests | Malformed IDs and duplicates must not create records. Shared validation checks and normalizes IDs; `src/assistant.py` uses parameterized SQL and handles duplicates. |
| Khan Nabeel Aijazullah | 2025AA05942 | Inspection workflow rules and synthetic scenarios: `create_site`, `update_check`, `evaluate`, `commission` in `src/assistant.py`, plus `src/seeding.py` | Demonstrate evidence enforcement, blocked/eligible commissioning and synthetic seeder tests; explain simulation boundary | A check marked PASS without evidence, or a site with a failed check, must not be ready for commissioning. `update_check` rejects PASS without evidence; `evaluate` requires all six checks to PASS with evidence. `seeding.py` skips existing demo IDs without overwriting existing records. |

Each member should add their own focused test/evidence for the assigned module. The work split is approximately equal by module responsibility; the team should adjust it if actual implementation effort differs.

## Individual evidence to complete

The timestamps and commit references were supplied by the group. The components below are planned demonstrations; actual ownership and recording content have not been independently verified. Commit references alone do not establish ownership. `cb7911e` was supplied in a screenshot but was not found in the local Git history reviewed.

| Member | Proposed files/tasks | Supplied commit reference(s) | Video timestamp | Demonstrated component (planned) | Repository evidence |
|---|---|---|---|---|---|
| Aryan Jain | `app.py`: Streamlit site registration, checklist editor, status view and chat UI | `a34bc27` | 00:00–02:35 | Site registration, checklist update and status display | `app.py` |
| Ravi Singh Bhadauria | `src/assistant.py`: `InspectionAssistant.reply`, intent routing, conversation context and clarification | `9ac65b5`, `05631c5`, `3122bbd`, `46499e2` | 02:36–05:57 | Multi-turn conversation and missing-site clarification | `src/assistant.py`, `tests/test_assistant.py` |
| HARISHANKAR JALAN | `src/assistant.py` and `src/utils.py`: database initialization, connection and input validation | `1f05811` | 05:58–09:00 | Record creation, input validation and persistence | `src/assistant.py`, `src/utils.py` |
| Khan Nabeel Aijazullah | `src/assistant.py`: checklist and commissioning rules; `src/seeding.py`: synthetic scenarios | `cb7911e` | 09:00–14:01 | Evidence enforcement and blocked or eligible commissioning | `src/assistant.py`, `src/seeding.py` |

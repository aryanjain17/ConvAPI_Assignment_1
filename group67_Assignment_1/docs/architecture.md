# Architecture and design notes

## Component responsibilities
1. **Presentation:** Streamlit chat, registration form, checklist editor and progress view.
2. **Dialogue management:** deterministic intent patterns and a per-session state dictionary. The active site ID is retained between turns; missing site details trigger clarification.
3. **Application logic:** validates IDs, statuses, evidence requirements, mandatory checklist completeness and approval identity.
4. **Persistence:** SQLite `sites` and `checks` tables. Parameterised SQL is used for user-provided values.
5. **Response generation:** transparent status and gate messages; actions are distinguished as rejected, completed, or simulated.

## Data model
- `sites(site_id, site_name, status, commissioned)`
- `checks(site_id, check_id, description, status, evidence, updated_by)`

## Commissioning invariant
Commissioning is eligible only if all six configured mandatory checks exist, each status is `PASS`, and each has a non-empty evidence reference. An approval identity is also required. The state change is explicitly a simulation in this Phase I prototype.

## Technology decisions
| Choice | Reason | Trade-off |
|---|---|---|
| Python | accessible implementation and test ecosystem | runtime environment must be pinned for reproducibility |
| Streamlit | fast interactive interface for demonstration | less control than a custom frontend |
| SQLite | simple local persistence and reproducible setup | single-node prototype; not intended for concurrent production use |
| Rule-based dialogue | deterministic and auditable behavior without external model dependency | limited paraphrase and language coverage |
| Pytest | repeatable unit/functional checks | automated tests do not replace domain validation |

## Phase II extension
Add retrieval only from faculty/team-approved standards and project documents. Store document identifiers, versions and page/section metadata; retrieve relevant passages and cite them in answers. Image support should flag observations for human review, not autonomously certify safety. Approval should be role-based and auditable.

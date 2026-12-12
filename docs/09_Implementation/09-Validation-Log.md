# Validation Log

Status: Draft
Evidence basis: carried forward from the earlier Frontend Integration Guide and Project Status as committed on the `draft` branch, the commit message of f5b9d36, command output supplied by the owner on 2026-12-12, and the code review recorded below. Earlier entries were not re-run for this document. Frontend source and test source were not read in full.
Owner: Project maintainer

## Authority statement

This document is the single source for dated test, check and acceptance results and for the evidence level of each.

It does not own how to run checks (see the Development Guide), application behavior (see the Prototype Reference and Frontend Behavior) or current status (see Project Status).

## How to read this log

Evidence labels are defined in Documentation Governance. No command output or screenshots are stored in the repository. Entries are Reported or Read unless marked Verified, which means the owner supplied the command output in the working session.

- Browser acceptance results were reported by the owner.
- Local check results are reported passes of commands. The output was not retained.

Do not rewrite earlier entries. Correct an entry by adding a dated entry.

## Entries

### 2026-10-20 Failure and recovery, non-streaming interface (Reported)

- A baseline request returned the expected marker text.
- With Ollama quit, the next request showed an Ollama request-failed message that advised refreshing to check saved history before resending.
- After Ollama restarted, a recovery request succeeded. The failed message disappeared when the recovery message was submitted, and the conversation was unchanged after a browser refresh. No frontend or backend restart was needed.
- Ollama was also stopped during a long response. The same message appeared, no partial answer remained, a recovery request succeeded after restart, and a refresh left the conversation unchanged.
- The same checkpoint covered localhost browser chat and explicit memory save, retrieval, correction and persistence across a restart.

Boundaries: these tests predate streaming. Stopping Ollama is an interruption test, not a cancellation test.

### 2026-10-20 Targeted code review (Read)

A read-only review of `main.py`, `memory.py` and `storage.py` found no direct path from model output to durable-memory writes or command execution. Memory writes use the explicit application endpoint, and the reviewed SQL used parameterized queries. This was a targeted inspection, not a security audit.

### 2026-10-27 Streaming acceptance (Reported)

Reported by the owner and supported by conversation and screenshots. It was not newly performed when recorded.

- Progressive response display passed at the React address.
- A completed exchange remained after a browser refresh.
- An explicit memory was saved and selected, and a new conversation returned its value.
- The memory provenance panel contents were not separately confirmed.
- Ollama was stopped during a visible streaming response. The interface showed a request-failed message and labelled the partial exchange as unconfirmed.
- After Ollama restarted and saved history was refreshed, the interrupted request and its partial answer were absent.
- A recovery request succeeded and survived a refresh.

Limits: the recovery answer included unsolicited memory commentary, so exact-output adherence did not pass. Some longer answers ended mid-sentence. The `num_predict` limit is a suspected cause and has not been diagnosed. Explicit cancellation was not part of this test.

### 2026-10-28 Terminal event defect and fix (Reported)

Live cancellation testing found that the request registry returned terminal outcomes that included the request ID, but the streaming generator emitted a local outcome without it. The frontend rejected those events. The generator now emits the outcome returned by the registry after connection cleanup and release of the chat lock. Regression tests parse emitted event frames and compare them with the request ID and the status endpoint.

Reported local checks: frontend build passed with a nonfatal bundle-size warning (579.48 kB), lint passed, all 14 isolated backend unittests passed, Python compilation of `main.py` and the streaming test passed, and `git diff --check` passed. These were not a live browser retest.

### 2026-10-28 Explicit cancellation acceptance (Reported)

Reported by the owner and supported by conversation. It was not newly performed when recorded.

- Stop during a streamed response was acknowledged, and the interface reported the exchange as cancelled and not saved.
- A following request succeeded without restarting services.
- The first attempt exposed the defect above. Checking request status resolved that outcome.
- After the fix, Stop, recovery and refresh passed. The cancelled exchange did not remain after refresh. This last point was an interpretation of the owner's final clarification.
- No database inspection was performed during this sequence.

Boundaries: this was an acceptance sequence, not exhaustive cancellation testing. Commit-versus-cancel races, save outcomes, cancellation while waiting for the chat lock, duplicate requests and lost acknowledgment have isolated test coverage only where the backend suite includes them. They were not validated live. Cancellation closes the upstream connection but does not guarantee that Ollama stopped computing.

### 2026-10-29 Blank-chat startup (Reported)

- Browser acceptance confirmed that a refresh opens a blank conversation, no memory is selected on startup, a normal message completes, and New conversation works.
- The owner separately inspected the database read-only and confirmed that the test exchange's user and assistant messages were stored together under one conversation ID.
- Reported local checks: frontend build passed with a nonfatal warning (579.38 kB), lint passed and `git diff --check` passed. No automated frontend tests were added.

### 2026-11-02 Navigation and reconciliation correction (Reported)

Reported local checks only: five Node built-in navigation-guard tests, 14 isolated backend streaming and cancellation tests, frontend build and type check, and lint passed. The build warning was 579.79 kB. No browser acceptance was run. The guard tests do not replace component-level or browser validation.

### 2026-11-02 Project grouping and saved-conversation navigation (Reported)

Reported local checks only: 23 isolated backend tests (14 streaming and cancellation regressions and nine project API and storage tests), five Node navigation-guard tests, frontend type check and build, lint and `git diff --check` passed. The build warning was 586.43 kB. The API tests used temporary SQLite databases, including a simulated legacy schema. The real application database was not opened or migrated. No browser or component-level tests were run, and the guard tests do not execute React component handlers.

### 2026-11-02 Conversation-filter result isolation (Reported)

Reported local checks only: lint passed, the frontend build passed with a nonfatal warning (586.48 kB) and the five navigation-guard tests passed. No browser or component-level test was run.

### 2026-12-12 Backend tests at deferred conversation creation (Reported)

The commit message of f5b9d36 reports that 35 backend tests passed using `python -m unittest discover -s tests -p test*.py`. The same message records that the browser acceptance pass had not been run on any version and that the frontend had not been updated for deferred creation. The output was not retained.

### 2026-12-12 Navigation-guard Node tests (Verified)

The owner ran `node --test frontend/tests/sessionNavigation.test.mjs` from the repository root on Node v24.18.0, on the `draft` branch at 9048fe9, which has no code changes since f5b9d36. The supplied output shows 9 tests run, 9 passed, 0 failed and 0 skipped. The nine are five navigation-guard tests and four scope tests (default scope, membership, scope validity and fresh conversation). They cover the guard and scope helper functions only, not components or browser behavior. The output is not stored in the repository.

## No validation result recorded

- Deferred conversation creation in a browser. Backend tests are reported passing, and the frontend does not use deferred creation yet.
- Project, saved-conversation navigation and filter isolation behavior in a browser.
- Backend restore. See the restore test record in Data and Recovery.
- Access from other devices on the network.

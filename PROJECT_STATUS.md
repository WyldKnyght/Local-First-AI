# Project status - 2026-11-02

## Purpose and current scope

Local-First-AI is a Windows-hosted, local-first AI partner. The intended longer-term goal is browser access from devices on the home network; that exposure has not been validated or enabled. The current application is a localhost prototype, not a completed release or the full original roadmap.

## Current implementation

- Backend: Python, FastAPI, HTTPX, and SQLite. Chat inference calls the local Ollama `/api/chat` endpoint at `http://127.0.0.1:11434/api/chat`.
- Frontend: React 19, TypeScript, Vite, and assistant-ui 0.15.26.
- Configured model: `mistral:7b-instruct`; Ollama request options set `num_ctx: 4096` and `num_predict: 256`.
- The current React/Vite interface runs at `http://127.0.0.1:5173/`. FastAPI on port 8000 serves the older non-streaming `index.html` interface at `/`; its `/chat` endpoint remains for compatibility.
- Completed capabilities: localhost React chat, progressive streamed responses, paired user/assistant persistence in one transaction, explicit memory save/selection/retrieval, request-scoped acknowledged cancellation and status recovery, blank-chat startup on each fresh page load, named project organization, and saved-conversation listing/reopening.
- Conversations have zero-or-one project membership. Fresh-page startup and New conversation remain blank; New from a selected project view assigns the new conversation to that project. Saved conversation lists exclude empty conversations without deleting their rows. Selected memory remains parent-owned across conversation changes and is never selected by reopening.

## Navigation/reconciliation correction - 2026-11-02

A known terminal chat outcome now keeps session navigation blocked until saved
history has been reconciled successfully. Failed reconciliation leaves a
recoverable block; successful history refresh releases it. Unknown request
outcomes remain blocked, while a failed terminal display can remain visible
without acting as an unresolved-request lock. Fresh-page startup, New
conversation, memory selection, and model context are unchanged. At the time
of this correction, project organization and saved-conversation browsing/reopening
were still unimplemented.

Checks run locally: five Node built-in tests for the shared navigation guard,
14 isolated backend streaming/cancellation unittests, frontend build/typecheck,
and frontend lint passed. The build reported the existing large-chunk warning
(579.79 kB minified). No browser acceptance test was run. The guard tests do not
replace component-level/browser validation.

## Project grouping and saved-conversation navigation - 2026-11-02

Added named projects and nullable single-project conversation membership. The
API provides `POST/GET /projects`, filtered `GET /conversations?scope=...`,
and `PUT /conversations/{id}/project`; conversation summaries contain only
identifiers and timestamps. Lists include saved conversations only, ordered by
latest message ID with deterministic timestamp/ID tie-breaks. The existing
history endpoint is used to explicitly reopen a conversation. Existing rows are
left ungrouped by the additive, repeatable schema migration. Project membership
does not enter model context; explicit selected memory continues to be passed
unchanged.

The UI retains blank startup and New conversation. New conversations inherit a
project only when created from that project's selected view; filter changes do
not move the current conversation. Membership is changed explicitly, including
removal to Ungrouped. Selected memory remains parent-owned across reopening.
Session switching shares the navigation/reconciliation guard used by New
conversation, while history/status recovery remains available.

Checks run for this increment: 23 isolated backend tests passed (14 streaming /
cancellation regressions and nine project API/storage tests); five Node navigation
guard tests passed; frontend TypeScript build passed; frontend lint passed; and
`git diff --check` passed. The build emitted a nonfatal 586.43 kB minified-chunk
warning. API tests used temporary SQLite databases, including a simulated legacy
schema. The real application database was not opened or migrated. No browser or
component-level UI tests were run, and the guard tests do not execute React
component handlers.

## Conversation-filter result isolation - 2026-11-02

Conversation-list results are now associated with the filter that produced
them. Switching filters hides results from the previous filter until the new
request succeeds; failed requests show the error and retry control without
mislabeling old results. Existing effect cleanup still ignores late responses.
The project-list request was reviewed: it has no changing list filter, and
retaining its last project options during refresh does not relabel them as a
different project scope, so that path was not changed. The active ChatSession
remains keyed only by conversation ID.

Checks for this correction: frontend lint passed; frontend TypeScript build
passed with the existing nonfatal 586.48 kB chunk-size warning; and all five
existing navigation guard tests passed. No browser or component-level UI test
was run.

## Validation and evidence

**User-reported browser acceptance (not newly performed for this handoff):** the October 27 streaming sequence reported progressive display, persistence of completed exchanges, explicit-memory retrieval, and interruption recovery. The October 28 sequence reported acknowledged Stop, an unsaved cancelled exchange, successful follow-up, and refresh persistence after the terminal-SSE fix. The October 29 blank-startup sequence reported a blank conversation after refresh, no selected memory, successful normal chat and New conversation, and retained saved history.

**Separate read-only retention verification:** the user inspected SQLite read-only and confirmed that the exact blank-startup test exchange's user and assistant messages remained together under one conversation ID and the expected response was present. No UUID or conversation contents are included in this handoff.

**Recorded local automated checks:** on October 28, frontend build/lint, 14 isolated backend unittests, Python compilation, and `git diff --check` passed; the build had a nonfatal 579.48 kB minified-chunk warning. On October 29, frontend build/lint and `git diff --check` passed; the build had a nonfatal 579.38 kB minified-chunk warning. These are recorded historical results, not checks rerun for this handoff. No automated frontend tests were added. See [the dated integration and validation guide](./FRONTEND_INTEGRATION_README.md) for evidence boundaries and details.

## Source checkpoints

- Prototype, October 20: `9ff2189c87fd382bc59000d8f8e5df1d0c0df67d`, tag `prototype-localhost-2026-10-20`.
- Streaming, October 27: `49a86054429042abc15acb83e7bbf5830b39a6cb`, tag `streaming-localhost-2026-10-27`.
- Explicit cancellation, October 28: `1a136292cf539240c06609079a61ccfb8125bf0d`, tag `cancellation-localhost-2026-10-28`.
- Latest application checkpoint, blank-chat startup, October 29: `a16cd5d216964a8a425ba180b6eb847fa8f55ccc`, tag `blank-chat-startup-2026-10-29`.

These are source-code checkpoints, not database backups. The October 10 plan remains a roadmap/proposal, not evidence that all proposed stages or features have been implemented. Project grouping and saved-conversation navigation are now implemented locally as described below; tasks and shared project context remain outside this increment.

## Limitations and recovery

- `num_predict: 256` bounds output; some longer answers ended mid-sentence. This is a plausible contributor, not a verified diagnosis. The October 27 recovery answer also included unsolicited memory commentary, so exact instruction adherence did not pass.
- Cancellation/status coordination is in-memory and single-process; a backend restart loses active and retained terminal request state. Closing the upstream connection does not guarantee Ollama stopped computing.
- LAN access/deployment has not been validated. No database backup-and-restore has been demonstrated. A source checkpoint is not a database backup.
- Browser refresh opens a new blank conversation. It is not an acknowledged cancellation. Use the in-page **Refresh saved history** action to reconcile the currently open conversation. Saved conversations can be browsed and explicitly reopened from the project/conversation sidebar; there is no automatic last-conversation reopening.

## Startup

Use the current localhost development setup from the [frontend integration guide](./FRONTEND_INTEGRATION_README.md):

Backend, from the repository root, in a separate PowerShell terminal:

```powershell
Set-Location "P:\Repos-Github\Local-First-AI"
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Frontend, in another PowerShell terminal:

```powershell
Set-Location "P:\Repos-Github\Local-First-AI\frontend"
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173/`. Ollama must already be running. Do not assume port 8000 serves the streamed React application; its root serves the older interface.

## Resume guidance

On a future thread, inspect current Git status and code first, preserve completed work, and do not repeat completed tests or rebuild earlier increments without a specific reason. Do not infer completion of unimplemented roadmap items from the October 10 proposal. Project grouping and saved-conversation navigation are implemented; tasks and broader project context are not part of this increment.

# Project Status

Status: Draft
Evidence basis: carried forward from the earlier Project Status (dated 2026-11-02), the backend code read for the Prototype Reference, and a text search of the committed frontend source at commit f5b9d36 whose output the owner supplied. The rest of the frontend source was not read. Nothing was executed for this document.
Owner: Project maintainer

## Authority statement

This document is the single source for current capabilities, current limitations and source checkpoints.

It does not own behavior (see the Prototype Reference and Frontend Behavior), commands (see the Development Guide), test and acceptance results (see the Validation Log) or backup and restore (see Data and Recovery).

## Scope

Local-First-AI is a Windows-hosted, local-first AI partner. The long-term goal is browser access from devices on the home network. That access has not been validated or enabled. The current application is a localhost prototype, not a completed release.

## Current capabilities

Status as of 2026-12-12. Whether each has been validated is recorded in the Validation Log.

- Localhost chat in a React interface, with streamed responses.
- Saving each user message and reply together in one transaction.
- Explicit memory save, selection and retrieval.
- Request-scoped cancellation with status lookup.
- Blank conversation on each fresh page load.
- Named projects, with each conversation in zero or one project.
- Saved-conversation listing and explicit reopening.

## Not implemented

Tasks, shared project context, search, attachments, voice, model selection, authentication and access from other devices. Backend features absent from the code are listed in the Prototype Reference.

## Current limitations

- Empty conversation rows are still created. The backend can defer creation until the first exchange is saved, but the frontend still calls `POST /conversations` at startup and on New conversation.
- The `num_predict` limit bounds output, and some longer answers ended mid-sentence. This is a plausible cause, not a diagnosis.
- Cancellation and status coordination is in memory and single-process. A backend restart loses active and retained request state.
- Closing the upstream connection does not guarantee that Ollama stopped computing.
- Whether backup and restore has been demonstrated is recorded in Data and Recovery.
- Features and changes with no recorded validation are listed in the Validation Log.

## Source checkpoints

Checkpoints are Git tags. What they do not protect is described in Data and Recovery.

| Date | Checkpoint | Tag | Commit |
|---|---|---|---|
| 2026-10-20 | Prototype | `prototype-localhost-2026-10-20` | `9ff2189c87fd382bc59000d8f8e5df1d0c0df67d` |
| 2026-10-27 | Streaming | `streaming-localhost-2026-10-27` | `49a86054429042abc15acb83e7bbf5830b39a6cb` |
| 2026-10-28 | Explicit cancellation | `cancellation-localhost-2026-10-28` | `1a136292cf539240c06609079a61ccfb8125bf0d` |
| 2026-10-29 | Blank-chat startup | `blank-chat-startup-2026-10-29` | `a16cd5d216964a8a425ba180b6eb847fa8f55ccc` |

No checkpoint is recorded for later work.

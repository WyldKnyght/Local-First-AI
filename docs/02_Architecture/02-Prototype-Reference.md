# Prototype Reference

Status: Draft
Evidence basis: read from committed code on the `draft` branch at commit f5b9d3600b3444306b679f1ed6d92127c00c9f6a through GitHub. The code was read, not executed. Frontend source and test source were not read.
Owner: Project maintainer

## Purpose

Describes how the localhost prototype is built, as shown by its code. It is the single source for components, endpoints, data model, request flow and fixed limits.

## Does not own

- Setup, startup, stop, build and test commands: see the Development Guide.
- Test results and acceptance evidence: see the Validation Log.
- Current status, checkpoints and known limitations: see Project Status.
- Database location, backup and restore: see Data and Recovery.

## Components

| Component | Implementation |
|---|---|
| Backend | Python, FastAPI, HTTPX, SQLite (`main.py`, `storage.py`, `memory.py`) |
| Inference | Ollama chat endpoint `http://127.0.0.1:11434/api/chat`, model `mistral:7b-instruct` |
| Frontend | React, TypeScript, Vite, assistant-ui (source not reviewed here) |
| Legacy interface | `index.html` served by the backend at `/` |

API documentation pages (`/docs`, `/redoc`) are disabled.

## Endpoints

| Method and path | Purpose |
|---|---|
| GET `/` | Serves the legacy `index.html` |
| GET `/health` | Returns service status |
| POST `/conversations` | Creates an empty conversation row and returns its ID. Retained in the code; see Conversation lifecycle |
| GET `/conversations` | Lists saved conversations. Query: `scope` (`all`, `ungrouped` or `project`) and `project_id` (required for `project`, rejected otherwise) |
| GET `/conversations/{id}` | Returns saved messages, or 404 |
| PUT `/conversations/{id}/project` | Sets or clears (null) the conversation's project |
| GET `/projects` | Lists projects by name |
| POST `/projects` | Creates a project. Name 1-80 characters after trimming; a duplicate name (case-insensitive) returns 409 |
| POST `/chat` | Non-streaming chat, retained for compatibility |
| POST `/chat/stream` | Streaming chat over server-sent events |
| POST `/chat/stream/{request_id}/cancel` | Requests cancellation of one streamed request |
| GET `/chat/stream/{request_id}/status` | Read-only outcome lookup |
| PUT `/memory/{key}` | Adds a revision for a named memory record |
| GET `/memory/{key}` | Returns the latest revision, or 404 |

There are no endpoints to rename or delete a project, or to delete a conversation.

## Request limits

- Message: 1-2000 characters. Memory value: 1-1000 characters.
- Memory key: 1-64 characters, lowercase letters, digits, `_` and `-`.
- Ollama timeout: 120 seconds, connect timeout 5 seconds. Environment proxy settings are ignored.

## Conversation lifecycle

A chat request may name a conversation ID that has no database row. The request runs with empty history. The row is created only when the first exchange is saved, in the same transaction as the two messages. A conversation that never completes an exchange is never stored.

A chat request may include `project_id`. It is applied only when the row is created by that first save. It is ignored for a conversation that already exists, and an unknown project returns 404 (or a `save_error` on the streaming path). To change a saved conversation's project, use PUT `/conversations/{id}/project`.

The conversation list returns only conversations that have at least one message, newest message first. Each item has `conversation_id`, `project_id`, `created_at` and `last_message_at`.

## Context assembly

Each request sends, in order: the system prompt, the latest six saved messages (three exchanges), the selected memory record when a key is supplied (as JSON labelled data, not instructions), and the current message. Model options are `num_ctx` 4096 and `num_predict` 256. Project membership is not sent to the model.

## Streaming protocol

Each streamed request carries a client-generated request ID. A reused ID returns 409. Events:

- `text`: one fragment of model output.
- `completion`: sent only after the user and assistant messages are saved in one transaction.
- `cancelled`: the exchange was not saved.
- `error`: statuses `inference_error`, `transport_error`, `save_error` or `request_error`, with detail.

A stream that ends without a terminal event is not a success. Cancel and status return the same outcome object as the terminal event. Status values also include `active`, `cancelling`, `pending` and `unknown`. A `disconnected` outcome is recorded for lookup but is not emitted as an event.

Cancellation is rejected once the save has begun. If cancellation arrives first, nothing is saved. The cancel endpoint waits up to 5 seconds for acknowledgment, then returns `pending`.

The request registry is in memory and single-process. It keeps terminal outcomes for 300 seconds, up to 256 entries. A global lock allows one chat request at a time. A backend restart clears all request state.

## Data model

Database location, backup and restore: see Data and Recovery. Foreign keys are enabled.

| Table | Fields |
|---|---|
| `projects` | `id` (UUID text), `name` (unique, case-insensitive), `created_at` |
| `conversations` | `id` (UUID text), `created_at`, `project_id` (nullable, references `projects`) |
| `messages` | `id`, `conversation_id`, `role` (`user` or `assistant`), `content`, `created_at` |
| `memory_revisions` | `id`, `memory_key`, `value`, `origin`, `confirmation_status`, `created_at` |

Indexes: `messages(conversation_id, id)`, `conversations(project_id, created_at, id)` and `memory_revisions(memory_key, id)`.

Startup creates missing tables and adds `conversations.project_id` to an older database if the column is absent. The change is additive and repeatable. Existing conversations stay ungrouped.

A chat exchange saves both messages in one transaction. Memory is append-only. Each save adds a revision, and retrieval returns the highest revision ID. Origin is always `explicit_user_request` and status is always `user_confirmed`.

## Not present in the code

Delete, list and export for memory; automatic memory selection; project rename or delete; conversation delete; authentication; HTTPS; production hosting. Localhost-only access depends on the launch flag, not on the application.

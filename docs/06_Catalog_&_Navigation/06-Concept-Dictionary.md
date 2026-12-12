# Concept Dictionary

Status: Draft
Evidence basis: derived from the documents listed in the Document Index and from the code as read for the Prototype Reference. Nothing was executed.
Owner: Project maintainer

## Authority statement

This document is the single source for which document owns each concept. It records the owner and the scope the owner covers.

It does not define concepts. The definition and detail are in the owning document. It does not own the document register (see the Document Index) or the ownership rules and change control (see Documentation Governance).

## Application behavior

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Conversation | Prototype Reference | Creation on first save, listing, reopening, project assignment |
| Exchange | Prototype Reference | Saving a user message and reply together |
| Project | Prototype Reference | Creation, naming rules, conversation membership |
| Memory record | Prototype Reference | Keys, revisions, origin, confirmation status, retrieval |
| Selected memory | Prototype Reference | How a key is supplied with a request and passed to the model |
| Context assembly | Prototype Reference | What each request sends to the model, and the model limits |
| Streaming request | Prototype Reference | Request ID, events, cancellation, status and outcomes |
| Endpoint | Prototype Reference | Paths, methods, request limits |
| Application data model | Prototype Reference | Tables, fields, indexes, startup changes |
| Frontend behavior | Frontend Behavior | Startup, streamed display, errors, cancellation, navigation guard, sidebar, memory selection |

## Operation

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Local setup, start and stop | Development Guide | Prerequisites, setup, run, ports |
| Build, lint and test commands | Development Guide | Checks before committing |
| Branch roles | Development Guide | Known-good and validation branches |

## Data protection

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Database location | Data and Recovery | Where application data lives |
| Backup | Data and Recovery | Backup command, storage rules, what source checkpoints do not protect |
| Restore and restore test record | Data and Recovery | Restore steps, verification, test history |

## Status and evidence

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Current capabilities and limitations | Project Status | What exists now and what does not |
| Source checkpoint | Project Status | Tags and commit IDs |
| Test and acceptance results | Validation Log | Dated results and their evidence level |

## Documentation and principles

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Design principles | Engineering Principles | SOLID, clean code, cohesion, coupling, separation of concerns, DRY, and their use on code and documents |
| Document layer, file naming and header | Documentation Governance | Folder layers, naming pattern, header fields |
| Status value and evidence label | Documentation Governance | Allowed values and meanings |
| Reference rule | Documentation Governance | How documents refer to each other |
| Publication boundary | Documentation Governance | What may be published in this repository |
| Ownership rules and change control | Documentation Governance | One owner per concept; create, expand, transfer, retire |
| Concept ownership record | Concept Dictionary | This document |
| Document register | Document Index | Titles, paths, layers, status |

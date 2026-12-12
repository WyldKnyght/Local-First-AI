# Concept Dictionary

Status: Draft
Evidence basis: derived from the documents listed in the Document Index and from the code as read for the Prototype Reference. Nothing was executed.
Owner: Project maintainer

## Authority statement

This document is the single source for which document owns each concept. It records the owner and the scope the owner covers.

It does not define concepts. The definition and detail are in the owning document. It does not own the document register (see the Document Index) or the rules for changing ownership (see Documentation Governance).

## Ownership rules

- One concept has one owning document.
- Other documents may mention a concept but must not redefine it. They point to the owner.
- An ownership change follows the change control in Documentation Governance and updates the Document Index in the same commit.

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
| Backup | Data and Recovery | Backup command and storage rules |
| Restore and restore test record | Data and Recovery | Restore steps, verification, test history |

## Status and evidence

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Current capabilities and limitations | Project Status | What exists now and what does not |
| Source checkpoint | Project Status | Tags and commit IDs |
| Test and acceptance results | Validation Log | Dated results and their evidence level |

The Validation Log does not exist yet. Until it is created, test and acceptance results are recorded in the Frontend Integration Guide, which holds this ownership on a transitional basis.

## Documentation

| Concept | Owner | Scope covered by the owner |
|---|---|---|
| Document layer, file naming and header | Documentation Governance | Folder layers, naming pattern, header fields |
| Status value and evidence label | Documentation Governance | Allowed values and meanings |
| Reference rule | Documentation Governance | How documents refer to each other |
| Publication boundary | Documentation Governance | What may be published in this repository |
| Ownership change control | Documentation Governance | Create, expand, transfer, retire |
| Concept ownership record | Concept Dictionary | This document |
| Document register | Document Index | Titles, paths, layers, status |

## Transitional ownership

Some root documents still repeat content that now has an owner. Until the repetition is removed, the owner named above prevails.

| Repeated content | Where it is still repeated | Owner |
|---|---|---|
| Startup commands | Project Status, Frontend Integration Guide | Development Guide |
| Streaming and cancellation protocol | Frontend Integration Guide | Prototype Reference |
| Test and acceptance results | Project Status (summary), Frontend Integration Guide | Validation Log |

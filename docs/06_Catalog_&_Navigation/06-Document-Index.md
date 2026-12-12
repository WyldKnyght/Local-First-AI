# Document Index

Status: Draft
Evidence basis: the repository contents on the `draft` branch at the commit that adds this version. Documents were read through GitHub.
Owner: Project maintainer

## Authority statement

This document is the single source for the document register and the record of renames and supersessions. It is navigation only.

It does not define concepts or document content. Concept ownership is in the Concept Dictionary. The rules for layers, naming and headers are in Documentation Governance.

## Register

| Title | Path | Layer | Concern | Status |
|---|---|---|---|---|
| Engineering Principles | `docs/00_Foundation/00-Engineering-Principles.md` | 00 | Design principles for code and documents | Draft |
| Documentation Governance | `docs/00_Foundation/00-Documentation-Governance.md` | 00 | Rules for documents | Draft |
| Prototype Reference | `docs/02_Architecture/02-Prototype-Reference.md` | 02 | How the backend is built | Draft |
| Frontend Behavior | `docs/02_Architecture/02-Frontend-Behavior.md` | 02 | How the browser interface behaves | Draft |
| Concept Dictionary | `docs/06_Catalog_&_Navigation/06-Concept-Dictionary.md` | 06 | Which document owns each concept | Draft |
| Document Index | `docs/06_Catalog_&_Navigation/06-Document-Index.md` | 06 | Document register | Draft |
| Development Guide | `docs/09_Implementation/09-Development-Guide.md` | 09 | Setup, run and checks | Draft |
| Data and Recovery | `docs/09_Implementation/09-Data-and-Recovery.md` | 09 | Data location, backup and restore | Draft |
| Validation Log | `docs/09_Implementation/09-Validation-Log.md` | 09 | Dated test and acceptance results | Draft |

## Root documents

These documents stay at the repository root.

| Title | Path | Concern | Status |
|---|---|---|---|
| README | `README.md` | Entry point to the repository | Draft |
| Project Status | `PROJECT_STATUS.md` | Current capabilities, limitations and checkpoints | Draft |
| Frontend Integration Guide | `FRONTEND_INTEGRATION_README.md` | Replaced by the documents named in its text | Superseded |

## Files that are not application documentation

| Path | What it is |
|---|---|
| `LICENSE` | Licence text |
| `frontend/THIRD_PARTY_NOTICES.txt` | Third-party notices referenced by the frontend source |
| `frontend/README.md` | Unmodified Vite template text |

## Rename and supersession record

| Document | Change | Successors |
|---|---|---|
| Frontend Integration Guide | Superseded. Its text is replaced by a pointer. Earlier content is in Git history | Development Guide, Prototype Reference, Frontend Behavior, Validation Log, Project Status |

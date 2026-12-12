# Documentation Governance

Status: Draft
Evidence basis: agreed working practice for this repository. No code was read for this document.
Owner: Project maintainer

## Authority statement

This document is the single source for:

- document layers and folders
- file naming
- the document header
- status values and evidence labels
- the single-source and reference rules
- ownership of concepts and how ownership changes
- what may and may not be published in this repository

It does not define application behavior, commands, recovery procedures, project status or any concept owned by another document.

## Principles

1. One concept has one definition and one owning document. Every other document points to the owner and does not restate it.
2. Each document has one concern and states what it does not own.
3. Repository content and command output outrank recollection or earlier conclusions. A document that conflicts with current code is wrong until corrected.
4. A claim says how it is known (see Evidence labels). Reading code is not running it, and implemented is not validated.

## Layers and folders

Documents live under `docs/` in numbered layers. Numbers are stable. Layers are added only when a document needs one, so gaps are intentional.

| Folder | Concern |
|---|---|
| `00_Foundation` | Purpose, principles and governance |
| `02_Architecture` | How the application is built |
| `06_Catalog_&_Navigation` | Document index and concept dictionary. Navigation only, never definitions of other documents' content |
| `09_Implementation` | How to set up, run, check, validate and recover the application |

Root-level files (`README.md`, `PROJECT_STATUS.md`, `FRONTEND_INTEGRATION_README.md`) remain in place until the Document Index assigns each to a layer.

## File naming

- Pattern: `NN-Title-In-Title-Case.md`, where `NN` is the layer number.
- The name never contains a version, a date or a copy suffix. Version and status are in the header.
- A rename is a change to the document register and is recorded in the Document Index.

## Document header

Every document starts with its title and these fields:

| Field | Meaning |
|---|---|
| Status | Draft, Active, Superseded or Retired |
| Evidence basis | What the content was derived from and whether it was executed |
| Owner | A role, never a personal name |

A superseded or retired document also names its successor by title. Git history is the change history, so documents do not keep a change log.

## Status values

| Status | Meaning |
|---|---|
| Draft | Written but not yet reviewed by the owner. All new documents start here |
| Active | Reviewed by the owner and checked against current evidence |
| Superseded | Replaced. Names its successor |
| Retired | No longer applicable and has no successor |

## Evidence labels

| Label | Meaning |
|---|---|
| Read | Taken from code, configuration or a document |
| Reported | Stated by the owner and not independently verified |
| Verified | Shown by command output, a test result or a diff |

A document states which label applies to a claim when the difference matters. Test results and acceptance records belong to the Validation Log, not to the documents that describe behavior.

## Reference rule

- Refer to another document by its title or by a relative path to its stable name.
- Never refer to a version, a commit or a copy suffix, so that new versions do not break references.
- The Evidence basis line may name the commit that was read. That records provenance and is not a reference.
- Source checkpoint tags and commit IDs are owned by Project Status.

## Ownership and change control

The Concept Dictionary records each concept, its definition and its one owning document.

Change types:

- Create: a new concept with no existing owner.
- Expand: an owner takes on a related concept.
- Transfer: ownership moves from one document to another.
- Retire: a document stops being an owner. A successor must be named.

Every change follows the same steps:

1. Check the Concept Dictionary for an existing owner.
2. If an owner exists, extend that document. Do not create a second definition.
3. If two documents claim one concept, or ownership is unclear, stop and resolve it before publishing.
4. Update the owning document, the Concept Dictionary and the Document Index in the same commit.

## Publication boundary

This repository publishes application documentation only. Published documents must not contain:

- personal names or personal contact details
- local machine paths, personal infrastructure or backup arrangements
- private conversation or memory content
- credentials or keys
- planning, research or collaboration notes that are not application documentation

Command examples use placeholders such as `<repo-root>`. Working documents are kept outside the repository.

## Review check before commit

- The document has one concern and names what it does not own.
- The header is complete and the status is correct.
- No definition is repeated from another document.
- References use titles or stable relative paths.
- The publication boundary has been checked.

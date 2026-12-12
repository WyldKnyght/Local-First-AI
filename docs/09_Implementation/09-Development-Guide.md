# Development Guide

Status: Draft
Evidence basis: read from `requirements.txt`, `frontend/package.json`, `.gitignore` and the committed code on the `draft` branch at commit f5b9d3600b3444306b679f1ed6d92127c00c9f6a. Tool versions, the line-ending setting and the Node test command result are from command output supplied by the owner on 2026-12-12. Setup commands not previously recorded in the repository are standard commands and have not been executed for this document.
Owner: Project maintainer

## Purpose

Single source for how to set up, run, check and test the application locally.

## Does not own

- Behavior, endpoints and data model: see the Prototype Reference.
- Database location, backup and restore: see Data and Recovery.
- Test and acceptance results: see the Validation Log.
- Current status and checkpoints: see Project Status.

## Prerequisites

The repository does not declare minimum versions. These are the versions observed in use on 2026-12-12.

| Item | Observed |
|---|---|
| Operating system | Windows |
| Python | 3.11.6 |
| Node.js | v24.18.0 |
| npm | 12.0.1 |
| Ollama | Client 0.40.21, installed and running locally, with the model named in the Prototype Reference available |

## Dependencies

Backend dependencies are pinned in `requirements.txt`. Frontend dependencies are in `frontend/package.json`. This guide does not repeat them.

## First-time setup

Run from the repository root in PowerShell. Replace `<repo-root>` with the folder that contains `main.py`.

```powershell
Set-Location <repo-root>
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm install
```

## Run

Backend, in its own terminal, from the repository root:

```powershell
Set-Location <repo-root>
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Frontend, in a second terminal:

```powershell
Set-Location <repo-root>\frontend
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173/`. Use this address consistently, not `localhost`. Ollama must already be running. Port 8000 serves only the legacy interface at `/`. The development server forwards API calls to the backend; this proxy is for development only and no production build is wired to the backend.

To stop, press Ctrl+C in each terminal.

## Checks

Frontend, from `frontend`:

```powershell
npm run build
npm run lint
```

Backend tests, from the repository root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test*.py -v
```

Navigation-guard tests, from the repository root. No script for them is defined in `package.json`. The command ran correctly on Node v24.18.0:

```powershell
node --test frontend/tests/sessionNavigation.test.mjs
```

Whitespace check before committing:

```powershell
git diff --check
```

Results of these checks are recorded in the Validation Log.

## Branches and tags

- `main` is the known-good state. `draft` is the validation branch where work is reviewed before it is merged to `main`.
- Source checkpoints are Git tags. The list is in Project Status, and what they do not protect is in Data and Recovery.

## Line endings

Files are stored in the repository with LF line endings. On Windows, Git can convert them to CRLF in the working tree when `core.autocrlf` is `true`, which is the setting observed on 2026-12-12. Do not change line endings by hand.

## If a step fails

- If port 8000 is in use, identify the existing process. Do not start a second instance.
- Do not add cloud credentials, provider SDKs or wildcard CORS settings, and do not expose either server to the local network as a workaround.
- Capture the full build, lint or test output when reporting a failure.

## Local-only files

`data/` (the application database) and `.myfiles/` (working files that are not published) are ignored by Git. Nothing in them should be committed.

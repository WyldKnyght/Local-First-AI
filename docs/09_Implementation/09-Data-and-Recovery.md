# Data and Recovery

Status: Draft
Evidence basis: read from `storage.py` and `.gitignore` on the `draft` branch at commit f5b9d3600b3444306b679f1ed6d92127c00c9f6a. The commands below have not been executed. No backup or restore has been performed for this document.
Owner: Project maintainer

## Purpose

Single source for where application data lives, how to back it up and restore it, and the record of restore tests.

## Does not own

- Table structure and behavior: see the Prototype Reference.
- Setup, start and stop commands: see the Development Guide.
- Current status: see Project Status.

## What is stored

Conversations, messages, projects and memory records are stored in one SQLite database file. No attachments are implemented.

Location: `data/local-first-ai.sqlite3` under the repository root. The backend creates it on first start. The `data/` folder is ignored by Git, so the repository does not contain the data.

Source checkpoints (Git tags) protect code only. The database holds private conversation and memory content. Do not commit, upload or share it.

## Backup

Use the SQLite backup function. It writes a consistent copy of the database. A plain file copy is safe only while the backend is stopped.

Run from the repository root. Replace `<backup-file>` with a path outside the repository.

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; s=sqlite3.connect('data/local-first-ai.sqlite3'); d=sqlite3.connect('<backup-file>'); s.backup(d); d.close(); s.close()"
```

Store backups according to the owner's own backup arrangement. That arrangement is not described here.

## Restore

1. Stop the backend.
2. Rename the current database file instead of deleting it, for example by adding `.before-restore`.
3. Copy the backup file to `data/local-first-ai.sqlite3`.
4. Start the backend. Startup only adds missing tables or columns.
5. Verify the result as described below.

The database path is fixed relative to the code. An isolated restore test therefore uses a separate copy of the repository folder, with the backup placed in that copy's `data/` folder.

Take and verify a backup before any destructive change to the real database.

## Verification

Read-only record count. Replace `<database-file>` with the file to check, using forward slashes.

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('file:<database-file>?mode=ro', uri=True); print(c.execute('select count(*) from messages').fetchone()[0])"
```

Also confirm in the application that saved conversations open and that a known memory key returns its value.

## Restore test record

A backup job finishing is not evidence. Only a restore that has been verified counts.

| Date | Backup source | Restored to | Result | Evidence |
|---|---|---|---|---|
| None recorded | | | | |

## Limits

Deleting a record does not remove it from earlier backup copies.

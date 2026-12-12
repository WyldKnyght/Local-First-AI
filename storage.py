import sqlite3
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

DATA_DIR = Path(__file__).resolve().parent / "data"
DATABASE = DATA_DIR / "local-first-ai.sqlite3"


class ConversationNotFound(Exception):
    pass


class ProjectNotFound(Exception):
    pass


@contextmanager
def connection():
    db = sqlite3.connect(DATABASE, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")

    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    DATA_DIR.mkdir(exist_ok=True)

    with connection() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                created_at TEXT NOT NULL DEFAULT (
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                )
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL DEFAULT (
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                ),
                project_id TEXT REFERENCES projects(id)
            )
        """)
        columns = {
            row["name"]
            for row in db.execute("PRAGMA table_info(conversations)")
        }
        if "project_id" not in columns:
            db.execute(
                "ALTER TABLE conversations ADD COLUMN project_id TEXT "
                "REFERENCES projects(id)"
            )
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                conversation_id TEXT NOT NULL
                    REFERENCES conversations(id),
                role TEXT NOT NULL
                    CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                )
            )
        """)
        db.execute("""
            CREATE INDEX IF NOT EXISTS messages_conversation
                ON messages(conversation_id, id)
        """)
        db.execute("""
            CREATE INDEX IF NOT EXISTS conversations_project
                ON conversations(project_id, created_at, id)
        """)


def create_conversation():
    conversation_id = str(uuid4())

    with connection() as db:
        db.execute(
            "INSERT INTO conversations (id) VALUES (?)",
            (conversation_id,),
        )

    return conversation_id


def create_project(name):
    project_id = str(uuid4())
    with connection() as db:
        db.execute(
            "INSERT INTO projects (id, name) VALUES (?, ?)",
            (project_id, name),
        )
        row = db.execute(
            "SELECT id, name, created_at FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()
    return dict(row)


def list_projects():
    with connection() as db:
        rows = db.execute(
            """
            SELECT id, name, created_at
            FROM projects
            ORDER BY name COLLATE NOCASE, id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def project_exists(project_id):
    with connection() as db:
        row = db.execute(
            "SELECT id FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()
    return row is not None


def list_conversations(scope="all", project_id=None):
    if scope == "project":
        if project_id is None or not project_exists(project_id):
            raise ProjectNotFound
        membership_filter = "AND c.project_id = ?"
        parameters = (project_id,)
    elif scope == "ungrouped":
        membership_filter = "AND c.project_id IS NULL"
        parameters = ()
    elif scope == "all":
        membership_filter = ""
        parameters = ()
    else:
        raise ValueError("Invalid conversation scope.")

    with connection() as db:
        rows = db.execute(
            f"""
            SELECT c.id AS conversation_id, c.project_id, c.created_at,
                   MAX(m.created_at) AS last_message_at
            FROM conversations AS c
            JOIN messages AS m ON m.conversation_id = c.id
            WHERE 1 = 1 {membership_filter}
            GROUP BY c.id
            ORDER BY MAX(m.id) DESC, c.created_at DESC, c.id DESC
            """,
            parameters,
        ).fetchall()
    return [dict(row) for row in rows]


def assign_conversation_project(conversation_id, project_id):
    with connection() as db:
        db.execute("BEGIN IMMEDIATE")
        conversation = db.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()
        if conversation is None:
            raise ConversationNotFound

        if project_id is not None:
            project = db.execute(
                "SELECT id FROM projects WHERE id = ?",
                (project_id,),
            ).fetchone()
            if project is None:
                raise ProjectNotFound

        db.execute(
            "UPDATE conversations SET project_id = ? WHERE id = ?",
            (project_id, conversation_id),
        )
        row = db.execute(
            "SELECT id AS conversation_id, project_id FROM conversations "
            "WHERE id = ?",
            (conversation_id,),
        ).fetchone()
    return dict(row)


def conversation_exists(conversation_id):
    with connection() as db:
        row = db.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()

    return row is not None


def get_messages(conversation_id):
    with connection() as db:
        rows = db.execute(
            """
            SELECT id, role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id
            """,
            (conversation_id,),
        ).fetchall()

    return [dict(row) for row in rows]


def save_exchange(conversation_id, user_message, assistant_reply, project_id=None):
    # TODO: Preserve deferred conversation creation as the designed first-save boundary.
    # WHY: Blank conversations should remain absent until an exchange is successfully completed.
    # NOW: Create the row and insert both messages atomically on the first successful save.
    with connection() as db:
        db.execute("BEGIN IMMEDIATE")
        conversation = db.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()

        if conversation is None:
            if project_id is not None:
                project = db.execute(
                    "SELECT id FROM projects WHERE id = ?",
                    (project_id,),
                ).fetchone()
                if project is None:
                    raise ProjectNotFound

            db.execute(
                "INSERT INTO conversations (id, project_id) VALUES (?, ?)",
                (conversation_id, project_id),
            )

        db.executemany(
            """
            INSERT INTO messages (conversation_id, role, content)
            VALUES (?, ?, ?)
            """,
            [
                (conversation_id, "user", user_message),
                (conversation_id, "assistant", assistant_reply),
            ],
        )
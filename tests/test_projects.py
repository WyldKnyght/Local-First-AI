import asyncio
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from uuid import uuid4
from unittest.mock import patch

import httpx

import main
import storage
from test_chat_streaming import FakeOllamaClient, FakeOllamaResponse


class ProjectApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        main.chat_lock = asyncio.Lock()
        main.stream_requests = main.StreamRequestRegistry()
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_data_dir = storage.DATA_DIR
        self.original_database = storage.DATABASE
        storage.DATA_DIR = Path(self.temp_dir.name)
        storage.DATABASE = storage.DATA_DIR / "isolated.sqlite3"
        storage.initialize()
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=main.app),
            base_url="http://test",
        )

    async def asyncTearDown(self):
        await self.client.aclose()
        storage.DATA_DIR = self.original_data_dir
        storage.DATABASE = self.original_database
        self.temp_dir.cleanup()

    async def create_conversation(self):
        response = await self.client.post("/conversations")
        self.assertEqual(response.status_code, 200)
        return response.json()["conversation_id"]

    async def create_project(self, name):
        response = await self.client.post("/projects", json={"name": name})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    async def test_fresh_schema_and_repeated_initialization(self):
        storage.initialize()
        with storage.connection() as db:
            conversation_columns = {
                row["name"] for row in db.execute("PRAGMA table_info(conversations)")
            }
            project_columns = {
                row["name"] for row in db.execute("PRAGMA table_info(projects)")
            }
        self.assertIn("project_id", conversation_columns)
        self.assertEqual(project_columns, {"id", "name", "created_at"})

    async def test_upgrade_preserves_existing_conversations_and_messages(self):
        old_database = storage.DATABASE
        legacy_database = storage.DATA_DIR / "pre_project.sqlite3"
        storage.DATABASE = legacy_database
        try:
            conversation_id = str(uuid4())
            with closing(sqlite3.connect(legacy_database)) as db:
                with db:
                    db.executescript("""
                        CREATE TABLE conversations (
                            id TEXT PRIMARY KEY,
                            created_at TEXT NOT NULL DEFAULT (
                                strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                            )
                        );
                        CREATE TABLE messages (
                            id INTEGER PRIMARY KEY,
                            conversation_id TEXT NOT NULL REFERENCES conversations(id),
                            role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                            content TEXT NOT NULL,
                            created_at TEXT NOT NULL DEFAULT (
                                strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                            )
                        );
                    """)
                    db.execute("INSERT INTO conversations (id) VALUES (?)", (conversation_id,))
                    db.execute(
                        "INSERT INTO messages (conversation_id, role, content) "
                        "VALUES (?, 'user', 'isolated fixture')",
                        (conversation_id,),
                    )

            storage.initialize()
            storage.initialize()
            with storage.connection() as db:
                row = db.execute(
                    "SELECT id, project_id FROM conversations WHERE id = ?",
                    (conversation_id,),
                ).fetchone()
                message = db.execute(
                    "SELECT id, role, content FROM messages WHERE conversation_id = ?",
                    (conversation_id,),
                ).fetchone()
            self.assertEqual(row["id"], conversation_id)
            self.assertIsNone(row["project_id"])
            self.assertEqual(dict(message), {
                "id": 1,
                "role": "user",
                "content": "isolated fixture",
            })
        finally:
            storage.DATABASE = old_database

    async def test_project_creation_listing_and_name_validation(self):
        blank = await self.client.post("/projects", json={"name": "   "})
        too_long = await self.client.post("/projects", json={"name": "x" * 81})
        self.assertEqual(blank.status_code, 422)
        self.assertEqual(too_long.status_code, 422)

        beta = await self.create_project("Beta")
        alpha = await self.create_project("Alpha")
        duplicate = await self.client.post("/projects", json={"name": "alpha"})
        listing = await self.client.get("/projects")

        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual([item["name"] for item in listing.json()], ["Alpha", "Beta"])
        self.assertEqual({item["id"] for item in listing.json()}, {alpha["id"], beta["id"]})

    async def test_assign_move_remove_and_empty_conversation_history(self):
        conversation_id = await self.create_conversation()
        alpha = await self.create_project("Alpha")
        beta = await self.create_project("Beta")

        empty_history = await self.client.get(f"/conversations/{conversation_id}")
        self.assertEqual(empty_history.status_code, 200)
        self.assertEqual(empty_history.json()["messages"], [])

        for project_id in (alpha["id"], beta["id"], None):
            response = await self.client.put(
                f"/conversations/{conversation_id}/project",
                json={"project_id": project_id},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["project_id"], project_id)

    async def test_invalid_membership_updates_do_not_partially_modify_records(self):
        conversation_id = await self.create_conversation()
        project = await self.create_project("Alpha")
        assigned = await self.client.put(
            f"/conversations/{conversation_id}/project",
            json={"project_id": project["id"]},
        )
        self.assertEqual(assigned.status_code, 200)

        invalid_project = await self.client.put(
            f"/conversations/{conversation_id}/project",
            json={"project_id": str(uuid4())},
        )
        invalid_conversation = await self.client.put(
            f"/conversations/{uuid4()}/project",
            json={"project_id": None},
        )
        malformed_conversation = await self.client.put(
            "/conversations/not-a-uuid/project",
            json={"project_id": None},
        )

        self.assertEqual(invalid_project.status_code, 404)
        self.assertEqual(invalid_conversation.status_code, 404)
        self.assertEqual(malformed_conversation.status_code, 422)
        with storage.connection() as db:
            row = db.execute(
                "SELECT project_id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
        self.assertEqual(row["project_id"], project["id"])

    async def test_saved_conversation_filters_exclude_empty_and_are_deterministic(self):
        alpha = await self.create_project("Alpha")
        beta = await self.create_project("Beta")
        alpha_conversation = await self.create_conversation()
        beta_conversation = await self.create_conversation()
        ungrouped_conversation = await self.create_conversation()
        empty_conversation = await self.create_conversation()
        for conversation_id in (alpha_conversation, beta_conversation, ungrouped_conversation):
            storage.save_exchange(conversation_id, "isolated user fixture", "isolated assistant fixture")
        await self.client.put(
            f"/conversations/{alpha_conversation}/project",
            json={"project_id": alpha["id"]},
        )
        await self.client.put(
            f"/conversations/{beta_conversation}/project",
            json={"project_id": beta["id"]},
        )

        all_first = await self.client.get("/conversations?scope=all")
        all_second = await self.client.get("/conversations?scope=all")
        ungrouped = await self.client.get("/conversations?scope=ungrouped")
        alpha_list = await self.client.get(
            f"/conversations?scope=project&project_id={alpha['id']}"
        )
        beta_list = await self.client.get(
            f"/conversations?scope=project&project_id={beta['id']}"
        )

        expected_all = [ungrouped_conversation, beta_conversation, alpha_conversation]
        self.assertEqual([row["conversation_id"] for row in all_first.json()], expected_all)
        self.assertEqual(all_first.json(), all_second.json())
        self.assertNotIn(empty_conversation, [row["conversation_id"] for row in all_first.json()])
        self.assertEqual([row["conversation_id"] for row in ungrouped.json()], [ungrouped_conversation])
        self.assertEqual([row["conversation_id"] for row in alpha_list.json()], [alpha_conversation])
        self.assertEqual([row["conversation_id"] for row in beta_list.json()], [beta_conversation])
        self.assertEqual(set(all_first.json()[0]), {
            "conversation_id", "project_id", "created_at", "last_message_at",
        })

    async def test_project_filter_validates_required_and_existing_project(self):
        missing_id = await self.client.get("/conversations?scope=project")
        unknown_id = await self.client.get(
            f"/conversations?scope=project&project_id={uuid4()}"
        )
        unexpected_id = await self.client.get(
            f"/conversations?scope=all&project_id={uuid4()}"
        )
        self.assertEqual(missing_id.status_code, 422)
        self.assertEqual(unknown_id.status_code, 404)
        self.assertEqual(unexpected_id.status_code, 422)

    async def test_history_route_reopens_saved_and_distinguishes_empty_from_missing(self):
        saved_id = await self.create_conversation()
        empty_id = await self.create_conversation()
        missing_id = str(uuid4())
        storage.save_exchange(saved_id, "isolated user fixture", "isolated assistant fixture")

        saved = await self.client.get(f"/conversations/{saved_id}")
        empty = await self.client.get(f"/conversations/{empty_id}")
        missing = await self.client.get(f"/conversations/{missing_id}")

        self.assertEqual(saved.status_code, 200)
        self.assertEqual([message["role"] for message in saved.json()["messages"]], ["user", "assistant"])
        self.assertEqual(empty.status_code, 200)
        self.assertEqual(empty.json()["messages"], [])
        self.assertEqual(missing.status_code, 404)

    async def test_project_assignment_does_not_change_model_payload_or_memory_selection(self):
        project = await self.create_project("Organization only")
        conversation_id = await self.create_conversation()
        storage.save_exchange(conversation_id, "isolated history fixture", "isolated response fixture")
        request = main.ChatRequest(
            conversation_id=conversation_id,
            message="isolated next message",
            memory_key="preferred",
        )
        memory_record = {
            "id": 1,
            "memory_key": "preferred",
            "value": "isolated memory fixture",
            "origin": "test fixture",
            "confirmation_status": "test fixture",
            "created_at": "2026-11-02T00:00:00Z",
        }
        with (
            patch("main.memory.validate_key"),
            patch("main.memory.get_record", return_value=memory_record),
        ):
            _, _, memory_before, payload_before = main.prepare_chat(request, stream=True)
            await self.client.put(
                f"/conversations/{conversation_id}/project",
                json={"project_id": project["id"]},
            )
            _, _, memory_after, payload_after = main.prepare_chat(request, stream=True)

        self.assertEqual(payload_after, payload_before)
        self.assertEqual(memory_after, memory_before)
        self.assertEqual(memory_after, [memory_record])



    async def test_first_save_creates_conversation_with_project(self):
        project = await self.create_project("Deferred")
        conversation_id = str(uuid4())

        storage.save_exchange(
            conversation_id,
            "first user message",
            "first assistant reply",
            project_id=project["id"],
        )

        with storage.connection() as db:
            conversation = db.execute(
                "SELECT id, project_id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
            messages = db.execute(
                "SELECT role FROM messages WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()

        self.assertEqual(conversation["project_id"], project["id"])
        self.assertEqual([row["role"] for row in messages], ["user", "assistant"])

        response = await self.client.get(f"/conversations/{conversation_id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["messages"]), 2)

    async def test_unsaved_id_returns_404_until_first_save(self):
        conversation_id = str(uuid4())

        response = await self.client.get(f"/conversations/{conversation_id}")
        self.assertEqual(response.status_code, 404)

    async def test_cancelled_or_failed_stream_commit_creates_no_row(self):
        conversation_id = str(uuid4())
        cancelled_state = type("State", (), {
            "cancel_requested": True,
            "decision_lock": asyncio.Lock(),
            "phase": "streaming",
        })()

        cancelled = await main.commit_stream_reply(
            cancelled_state,
            conversation_id,
            "cancelled user",
            "cancelled assistant",
            [],
        )
        self.assertFalse(cancelled["saved"])

        failed_state = type("State", (), {
            "cancel_requested": False,
            "decision_lock": asyncio.Lock(),
            "phase": "streaming",
        })()
        failed = await main.commit_stream_reply(
            failed_state,
            conversation_id,
            "failed user",
            "failed assistant",
            [],
            project_id=str(uuid4()),
        )
        self.assertEqual(failed["status"], "save_error")
        self.assertFalse(failed["saved"])

        with storage.connection() as db:
            conversation = db.execute(
                "SELECT id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
            message_count = db.execute(
                "SELECT COUNT(*) AS count FROM messages WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchone()["count"]
        self.assertIsNone(conversation)
        self.assertEqual(message_count, 0)

    async def test_invalid_project_creates_no_row_or_messages(self):
        conversation_id = str(uuid4())

        with self.assertRaises(storage.ProjectNotFound):
            storage.save_exchange(
                conversation_id,
                "invalid project user",
                "invalid project assistant",
                project_id=str(uuid4()),
            )

        with storage.connection() as db:
            conversation = db.execute(
                "SELECT id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
            message_count = db.execute(
                "SELECT COUNT(*) AS count FROM messages",
            ).fetchone()["count"]
        self.assertIsNone(conversation)
        self.assertEqual(message_count, 0)

    async def test_existing_conversation_ignores_project_and_keeps_membership(self):
        alpha = await self.create_project("Alpha")
        beta = await self.create_project("Beta")
        conversation_id = await self.create_conversation()

        await self.client.put(
            f"/conversations/{conversation_id}/project",
            json={"project_id": alpha["id"]},
        )
        storage.save_exchange(
            conversation_id,
            "user",
            "assistant",
            project_id=beta["id"],
        )

        with storage.connection() as db:
            conversation = db.execute(
                "SELECT project_id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
        self.assertEqual(conversation["project_id"], alpha["id"])

    async def test_repeated_first_save_reuses_one_conversation_row(self):
        conversation_id = str(uuid4())

        storage.save_exchange(conversation_id, "first", "reply one")
        storage.save_exchange(conversation_id, "second", "reply two")

        with storage.connection() as db:
            row_count = db.execute(
                "SELECT COUNT(*) AS count FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()["count"]
            message_count = db.execute(
                "SELECT COUNT(*) AS count FROM messages WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchone()["count"]
        self.assertEqual(row_count, 1)
        self.assertEqual(message_count, 4)

    async def test_list_conversations_still_excludes_blank_rows(self):
        blank_id = await self.create_conversation()
        saved_id = str(uuid4())

        storage.save_exchange(saved_id, "saved user", "saved assistant")

        response = await self.client.get("/conversations?scope=all")
        ids = [row["conversation_id"] for row in response.json()]
        self.assertIn(saved_id, ids)
        self.assertNotIn(blank_id, ids)

    async def test_prepare_chat_unsaved_id_has_empty_history(self):
        conversation_id = uuid4()
        request = main.ChatRequest(
            conversation_id=conversation_id,
            message="first message",
        )

        cid, message, used_memory, payload = main.prepare_chat(request, stream=True)

        self.assertEqual(cid, str(conversation_id))
        self.assertEqual(message, "first message")
        self.assertEqual(used_memory, [])
        self.assertEqual(payload["messages"], [
            {"role": "system", "content": main.SYSTEM_PROMPT},
            {"role": "user", "content": "first message"},
        ])

    async def test_prepare_chat_unsaved_id_rejects_unknown_project(self):
        request = main.ChatRequest(
            conversation_id=uuid4(),
            message="first message",
            project_id=uuid4(),
        )

        with self.assertRaises(main.HTTPException) as caught:
            main.prepare_chat(request, stream=True)

        self.assertEqual(caught.exception.status_code, 404)
        self.assertEqual(caught.exception.detail, "Project not found.")

    async def test_first_stream_send_creates_conversation_and_messages_with_project(self):
        project = await self.create_project("Stream Deferred")
        conversation_id = uuid4()
        request = main.StreamChatRequest(
            conversation_id=conversation_id,
            request_id=uuid4(),
            message="stream first message",
            project_id=project["id"],
        )
        response = FakeOllamaResponse([
            {"message": {"content": "stream reply"}, "done": True},
        ])
        client = FakeOllamaClient(response)

        with patch("main.httpx.AsyncClient", return_value=client):
            stream = await main.chat_stream(request)
            async for _ in stream.body_iterator:
                pass

        cid = str(conversation_id)
        with storage.connection() as db:
            conversation = db.execute(
                "SELECT id, project_id FROM conversations WHERE id = ?",
                (cid,),
            ).fetchone()
            messages = db.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
                (cid,),
            ).fetchall()

        self.assertIsNotNone(conversation)
        self.assertEqual(conversation["project_id"], project["id"])
        self.assertEqual(
            [dict(row)["role"] for row in messages],
            ["user", "assistant"],
        )

    async def test_first_chat_send_creates_conversation_and_messages_with_project(self):
        project = await self.create_project("Chat Deferred")
        conversation_id = uuid4()
        request = main.ChatRequest(
            conversation_id=conversation_id,
            message="chat first message",
            project_id=project["id"],
        )
        response = FakeOllamaResponse()
        client = FakeOllamaClient(response)

        with patch("main.httpx.AsyncClient", return_value=client):
            result = await main.chat(request)

        cid = str(conversation_id)
        with storage.connection() as db:
            conversation = db.execute(
                "SELECT id, project_id FROM conversations WHERE id = ?",
                (cid,),
            ).fetchone()
            messages = db.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
                (cid,),
            ).fetchall()

        self.assertEqual(result["conversation_id"], cid)
        self.assertIsNotNone(conversation)
        self.assertEqual(conversation["project_id"], project["id"])
        self.assertEqual(
            [dict(row)["role"] for row in messages],
            ["user", "assistant"],
        )

    async def test_unknown_project_on_first_chat_creates_no_row(self):
        conversation_id = uuid4()
        request = main.ChatRequest(
            conversation_id=conversation_id,
            message="chat with unknown project",
            project_id=uuid4(),
        )

        with self.assertRaises(main.HTTPException) as caught:
            await main.chat(request)

        cid = str(conversation_id)
        self.assertEqual(caught.exception.status_code, 404)
        self.assertEqual(caught.exception.detail, "Project not found.")
        with storage.connection() as db:
            conversation = db.execute(
                "SELECT id FROM conversations WHERE id = ?",
                (cid,),
            ).fetchone()
            message_count = db.execute(
                "SELECT COUNT(*) AS count FROM messages WHERE conversation_id = ?",
                (cid,),
            ).fetchone()["count"]
        self.assertIsNone(conversation)
        self.assertEqual(message_count, 0)

if __name__ == "__main__":
    unittest.main()

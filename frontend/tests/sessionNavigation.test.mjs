import assert from "node:assert/strict";
import test from "node:test";

import {
  DEFAULT_CONVERSATION_SCOPE,
  firstStreamProjectId,
  history404ForUnsavedConversation,
  freshConversationForScope,
  isConversationScope,
  projectIdForConversationScope,
  SessionNavigationGuard,
} from "../src/sessionNavigation.ts";

test("Ungrouped is the default scope", () => {
  assert.equal(DEFAULT_CONVERSATION_SCOPE, "ungrouped");
});

test("new chat membership follows its selected scope", () => {
  assert.equal(projectIdForConversationScope("ungrouped"), null);
  assert.equal(projectIdForConversationScope("project:project-id"), "project-id");
});

test("All is not a conversation scope", () => {
  assert.equal(isConversationScope("all"), false);
  assert.equal(isConversationScope("ungrouped"), true);
  assert.equal(isConversationScope("project:project-id"), true);
});

test("switching scope produces a fresh blank conversation", () => {
  assert.deepEqual(freshConversationForScope("project:project-id"), {
    scope: "project:project-id",
    projectId: "project-id",
    conversationId: null,
    saved: false,
  });
  assert.deepEqual(freshConversationForScope("ungrouped"), {
    scope: "ungrouped",
    projectId: null,
    conversationId: null,
    saved: false,
  });
});

for (const outcome of ["completed", "cancelled"]) {
  test(`${outcome} outcome stays blocked until history retry succeeds`, async () => {
    const guard = new SessionNavigationGuard();
    guard.requireHistoryReconciliation();

    await assert.rejects(guard.reconcile(async () => {
      throw new Error("history unavailable");
    }));
    assert.equal(guard.isBlocked(), true);

    await guard.reconcile(async () => []);
    assert.equal(guard.isBlocked(), false);
  });
}

test("failed outcome unlocks after successful reconciliation despite retained display", async () => {
  const guard = new SessionNavigationGuard();
  const retainedTerminalDisplay = { status: "failed" };
  guard.requireHistoryReconciliation();

  await guard.reconcile(async () => []);

  assert.equal(guard.isBlocked(), false);
  assert.equal(retainedTerminalDisplay.status, "failed");
});

test("failed manual refresh preserves an existing reconciliation block", async () => {
  const guard = new SessionNavigationGuard();
  guard.requireHistoryReconciliation();

  await assert.rejects(guard.reconcile(async () => {
    throw new Error("history unavailable");
  }));
  assert.equal(guard.isBlocked(), true);

  await guard.reconcile(async () => []);
  assert.equal(guard.isBlocked(), false);
});

test("active, unknown, and failed status lookups remain blocked as unresolved activity", () => {
  const guard = new SessionNavigationGuard();

  for (const status of ["active", "unknown", "status-lookup-failed"]) {
    guard.setOperationBusy(true);
    assert.equal(guard.isBlocked(), true, status);
  }
});

test("unsaved history 404 is empty while saved history 404 remains an error", () => {
  assert.equal(history404ForUnsavedConversation(false, 404), true);
  assert.equal(history404ForUnsavedConversation(true, 404), false);
  assert.equal(history404ForUnsavedConversation(false, 200), false);
});

test("first stream sends project only for unsaved conversations", () => {
  assert.equal(firstStreamProjectId(false, null), null);
  assert.equal(firstStreamProjectId(false, "project-id"), "project-id");
  assert.equal(firstStreamProjectId(true, "project-id"), undefined);
});

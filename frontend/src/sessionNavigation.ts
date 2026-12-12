export type ConversationScope = "ungrouped" | `project:${string}`;

export const DEFAULT_CONVERSATION_SCOPE: ConversationScope = "ungrouped";

export function isConversationScope(value: string): value is ConversationScope {
  return value === "ungrouped" || (value.startsWith("project:") && value.length > "project:".length);
}

export function projectScope(projectId: string): ConversationScope {
  return `project:${projectId}`;
}

export function projectIdForConversationScope(scope: ConversationScope): string | null {
  return scope.startsWith("project:") ? scope.slice("project:".length) : null;
}

export function freshConversationForScope(scope: ConversationScope): {
  scope: ConversationScope;
  projectId: string | null;
  conversationId: null;
  saved: false;
} {
  return {
    scope,
    projectId: projectIdForConversationScope(scope),
    conversationId: null,
    saved: false,
  };
}

export function history404ForUnsavedConversation(conversationSaved: boolean, status: number): boolean {
  return !conversationSaved && status === 404;
}

export function firstStreamProjectId(conversationSaved: boolean, projectId: string | null): string | null | undefined {
  return conversationSaved ? undefined : projectId;
}

export class SessionNavigationGuard {
  private historyReconciliationRequired = false;

  private operationBusy: boolean;

  constructor(operationBusy = false) {
    this.operationBusy = operationBusy;
  }

  setOperationBusy(operationBusy: boolean): void {
    this.operationBusy = operationBusy;
  }

  requireHistoryReconciliation(): void {
    this.historyReconciliationRequired = true;
  }

  async reconcile<T>(loadHistory: () => Promise<T>): Promise<T> {
    const history = await loadHistory();
    this.historyReconciliationRequired = false;
    return history;
  }

  isBlocked(): boolean {
    return this.operationBusy || this.historyReconciliationRequired;
  }
}

# Frontend Behavior

Status: Draft
Evidence basis: carried forward from the earlier Frontend Integration Guide and Project Status as committed on the `draft` branch. Frontend source and test source were not read, and nothing was executed. Statements are Reported, not Read. Where the earlier documents disagreed, the later one was used.
Owner: Project maintainer

## Authority statement

This document is the single source for how the browser interface behaves: startup, streamed display, error and cancellation handling, navigation, project and conversation browsing, and memory selection.

It does not own the backend, endpoints, request protocol or data model (see the Prototype Reference), commands (see the Development Guide) or test results (see the Validation Log).

## Interface

The React interface is built with assistant-ui primitives and an external-store adapter. Package versions are recorded in `frontend/package.json`. During development it is served by the Vite development server. The backend root path serves a separate, older non-streaming page.

## Startup

Each fresh page load, including a browser refresh, opens a blank conversation. No memory is selected on startup. A refresh is not a cancellation and does not stop a request that is in progress.

Whether the frontend still calls `POST /conversations` at startup is not established. Backend behavior is in the Prototype Reference.

The in-page Refresh saved history action reloads the open conversation and does not create a new one. There is no automatic reopening of the last conversation.

## Streamed display

The pending user message and generated text are shown separately from saved history. Displayed text is provisional until the completion event confirms the save. After confirmed completion the interface reloads saved history. If that read fails, the exchange is still labelled saved and the same refresh action is offered.

## Errors and interruption

On an error or an unconfirmed disconnect, the interface keeps the provisional exchange, blocks sending, and requires a successful saved-history refresh before a retry. Terminal events must include the request ID, and the interface rejects any that do not.

## Cancellation

Stop requests cancellation for the current request. The interface resolves the request status before allowing another send. A status timeout is shown as pending or unknown, never as proof of cancellation. After the backend acknowledges cancellation and saved history has been refreshed, the partial output stays visible, labelled cancelled and unsaved. It is transient display state, not saved history and not model context.

## Navigation guard

After a known terminal outcome, navigation between conversations stays blocked until saved history has been reconciled. A failed reconciliation leaves a recoverable block, and a successful history refresh releases it. Unknown outcomes stay blocked. A failed terminal display can remain visible without acting as a lock. New conversation and session switching share this guard.

## Projects and saved conversations

- The sidebar lists saved conversations by filter: all, ungrouped or a project.
- A saved conversation is reopened explicitly through the history endpoint.
- A new conversation inherits a project only when it is created from that project's selected view. Changing the filter does not move the current conversation.
- Membership is changed explicitly, including removal to Ungrouped.
- Conversation-list results are tied to the filter that produced them. Switching filters hides the earlier results until the new request succeeds. A failed request shows the error and a retry control. Late responses are ignored.
- The open conversation session is keyed by conversation ID.

## Memory selection

Selected memory belongs to the parent view. It stays selected when the conversation changes and is never selected by reopening a conversation. Selecting a memory key is always explicit.

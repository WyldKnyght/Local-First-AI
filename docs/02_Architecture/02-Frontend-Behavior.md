# Frontend Behavior

Status: Draft
Evidence basis: carried forward from the earlier Frontend Integration Guide and Project Status as committed on the `draft` branch. The frontend source was not read in full and nothing was executed. A text search of the committed frontend source at commit f5b9d36 (output supplied by the owner) confirmed that the frontend still calls `POST /conversations` at startup and for New conversation. All other statements are Reported, not Read. Where the earlier documents disagreed, the later one was used.
Owner: Project maintainer

## Authority statement

This document is the single source for how the browser interface behaves: startup, streamed display, error and cancellation handling, navigation, project and conversation browsing, and memory selection.

It does not own the backend, endpoints, request protocol or data model (see the Prototype Reference), commands (see the Development Guide) or test results (see the Validation Log).

## Interface

The React interface is built with assistant-ui primitives and an external-store adapter. Package versions are recorded in `frontend/package.json`. During development it is served by the Vite development server.

## Startup

Each fresh page load, including a browser refresh, opens a blank conversation. No memory is selected on startup. A refresh is not a cancellation and does not stop a request that is in progress.

The frontend creates the startup conversation by calling `POST /conversations`, and calls it again whenever New conversation is used. The backend can defer creating a conversation until the first exchange is saved, but the frontend does not use that yet, so an empty conversation is still created at startup and on New conversation. Backend behavior is in the Prototype Reference.

The in-page Refresh saved history action reloads the open conversation and does not create a new one. There is no automatic reopening of the last conversation.

## Streamed display

The pending user message and generated text are shown separately from saved history. Displayed text is provisional until the completion event confirms the save. After confirmed completion the interface reloads saved history. If that read fails, the exchange is still labelled saved and the same refresh action is offered.

## Errors and interruption

On an error or an unconfirmed disconnect, the interface keeps the provisional exchange, blocks sending, and requires a successful saved-history refresh before a retry. The interface rejects a terminal event that has no request ID. The event format is in the Prototype Reference.

## Cancellation

Stop requests cancellation for the current request. The interface resolves the request status before allowing another send. A status timeout is shown as pending or unknown, never as proof of cancellation. After the backend acknowledges cancellation and saved history has been refreshed, the partial output stays visible, labelled cancelled and unsaved. It is transient display state, not saved history and not model context.

## Navigation guard

After a known terminal outcome, navigation between conversations stays blocked until saved history has been reconciled. A failed reconciliation leaves a recoverable block, and a successful history refresh releases it. Unknown outcomes stay blocked. A failed terminal display can remain visible without acting as a lock. New conversation and session switching share this guard.

## Projects and saved conversations

- The sidebar lists saved conversations by filter: all, ungrouped or a project.
- A saved conversation is reopened explicitly through the history endpoint.
- A new conversation inherits a project only when it is created from that project's selected view. The frontend creates the conversation first and then sets its project with a separate project call. Changing the filter does not move the current conversation.
- Membership is changed explicitly, including removal to Ungrouped.
- Conversation-list results are tied to the filter that produced them. Switching filters hides the earlier results until the new request succeeds. A failed request shows the error and a retry control. Late responses are ignored.
- The open conversation session is keyed by conversation ID.

## Memory selection

Selected memory belongs to the parent view. It stays selected when the conversation changes and is never selected by reopening a conversation. Selecting a memory key is always explicit.

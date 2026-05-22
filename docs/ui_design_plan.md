# UI Design Plan

This document describes the first UI direction for a cross-platform visual client, Obsidian integration, a future web UI, or another note application.

## Product Goal

The reading experience should feel like a normal study note, not a terminal report.

The agent answer should be one or several coherent paragraphs. Sources, source metadata, and possible conflicts should be available near the relevant text, but they should not interrupt the main answer.

## Product Shape

The long-term product should have two first-class UI surfaces, not one replacing the other.

Preferred direction:

- A standalone visual client for Linux and Windows.
- An Obsidian plugin for native in-vault use.
- Both surfaces call the same local core/API.
- The standalone client can open or connect to an Obsidian vault as one possible workspace.
- The same client can later connect to other note folders or note applications.
- Obsidian remains an excellent Markdown editor and vault backend, and the plugin gives users a native Obsidian workflow.

This is similar in spirit to coding agents such as Codex or Claude Code:

- The user works in a project or vault.
- The agent has a chat/task panel.
- The agent can inspect files, retrieve context, propose edits, and wait for approval.
- The user can open the underlying notes in the native editor when needed.

## Dual-Surface Architecture

The project should support both:

```text
Standalone client
→ local core/API
→ notes, sources, memory, models
```

and:

```text
Obsidian plugin
→ same local core/API
→ current Obsidian vault
```

The standalone client is the full workbench.

The Obsidian plugin is the in-editor companion.

They should share:

- Retrieval logic.
- Model configuration.
- Memory and pending queue.
- Safe note-update workflow.
- Citation/source rendering schema.

They may differ in presentation:

- The standalone client can have a richer multi-pane layout.
- The Obsidian plugin should feel native to Obsidian and use Markdown, wikilinks, commands, and side panes.

## Interface Targets

### CLI

The CLI remains a development and demo interface.

It can show:

- Retrieved context.
- Source notes.
- Used context.
- Debug-friendly source scores.

The CLI should not try to simulate hover cards, side panels, or click-to-open note behavior.

### Obsidian

Obsidian should be a first-class note workspace, but not the only interface.

Expected behavior:

- Render the answer as normal Markdown paragraphs.
- Attach source citations as small footnote markers such as `[^1]`.
- Show source details in hover previews.
- Open the source note or source file when the citation is clicked.
- Use Obsidian wikilinks where possible.
- Use `obsidian://open?path=...` links when a direct file-open link is clearer.

Expected plugin surfaces:

- Command palette command: `Ask Study Secretary`.
- Right sidebar chat/task panel.
- Hover cards for citations.
- Insert answer into current note.
- Preview note update before applying.
- Show pending queue and daily plan inside Obsidian.

### Standalone Linux / Windows Client

The standalone client should be the main long-term UI.

Expected layout:

- Left sidebar: workspace/vault selector, note tree, source layers.
- Center pane: coherent answer view with inline citations.
- Right pane: source cards, conflict review, pending updates.
- Bottom or side task panel: model status, retrieval mode, memory queue, update approvals.
- Command palette: ask, save idea, update note, show reviews, daily plan.

Core interactions:

- Ask a question and receive a paragraph-style answer with citations.
- Hover a citation to see source preview and metadata.
- Click a citation to open the source in the client or in Obsidian.
- Open the current vault in Obsidian.
- Install or detect the Obsidian plugin when available.
- Preview proposed note edits before applying them.
- Roll back recent note changes.

Recommended stack options:

- Tauri plus a small local Python service for a lightweight Linux/Windows desktop app.
- Electron if richer web tooling is more important than package size.
- Local web app plus browser if desktop packaging is deferred.

### Future Web UI

A future visual UI can use the same structured API but render richer controls.

Expected layout:

- Main answer column.
- Source side panel.
- Hover or popover source cards.
- Conflict and supplement notes as inline callouts near the relevant answer sentence.
- Tabs for answer, sources, memory, and pending updates.

## Answer Rendering

The UI answer should avoid diagnostic headings such as:

```text
Source notes:
Conflict notes:
Evidence used:
```

Instead, it should use natural prose:

```text
IR helps the agent ground its answer in the user's notes, course material, and memory before generating a response.[^1][^2] The retrieved sources agree on the main idea: the agent should retrieve context first and then answer from that context.[^3]
```

If conflicts are detected, they should be integrated into the answer:

```text
One source frames this as a RAG workflow, while another source frames it as an assignment requirement; these are complementary rather than contradictory.[^1][^3]
```

If a real conflict is detected:

```text
The sources disagree on whether this step is required or optional, so this should be checked before updating the permanent note.[^2][^4]
```

## Citation Behavior

Each citation should map to a source object returned by the structured API.

Source object fields should include:

```text
id
reference
source_type
file_path
chunk_id
score
role
strength
markdown_link
obsidian_uri
preview
```

Hover behavior:

- Show title/reference.
- Show source type.
- Show retrieval relevance, but label it as relevance rather than truth.
- Show a short preview.
- Offer an open-source action.

Click behavior:

- Markdown notes should open in Obsidian.
- Source files should open through `obsidian://open?path=...` or the host application's file opener.
- Future implementations can add line anchors or block ids.

## Conflict and Supplement Notes

Conflict detection should be conservative.

The UI should use labels such as:

- Possible conflict
- Needs review
- Supplementary memory
- Source-material reference missing

The UI should avoid labels such as:

- True
- False
- High confidence
- Low confidence

Reason:

Retrieval relevance does not prove factual correctness. A personal note can be retrieved perfectly and still be wrong.

## Current API Support

The JSON API supports an Obsidian-oriented render mode:

```bash
python main.py --json '{"task":"ask","query":"IR 如何帮助 agent？","render_mode":"obsidian"}'
```

The response includes:

```text
answer
sources
evidence
rendered.answer_markdown
rendered.footnotes
rendered.source_cards
```

The CLI can keep using the plain debug format, while Obsidian or another UI should use `rendered`.

## Client-to-Core Boundary

The visual client should not reimplement retrieval, memory, or note-update logic.

The Python core should expose:

- CLI for development and course demos.
- JSON task API for scripts and future clients.
- Future local HTTP API for desktop or web clients.

The client should own:

- Layout and navigation.
- Hover cards and clickable citations.
- Rich diff previews.
- User approvals.
- Opening Obsidian or external editors.

## Opening Obsidian From the Client

The client should support an `Open in Obsidian` action.

Possible approaches:

- Use `obsidian://open?path=...` for specific files.
- Use configured vault path for workspace-level actions.
- Fall back to opening the file in the system default editor when Obsidian is unavailable.

The core should return both `obsidian_uri` and plain `file_path` so the UI can choose the best action.

## Implementation Phases

Phase 1:

- Return Obsidian-style Markdown with footnote citations.
- Return source cards for hover previews.
- Keep source links file-based.
- Keep the CLI as the reliable demo surface.

Phase 2:

- Add a local HTTP API for desktop clients.
- Build a minimal standalone client shell.
- Add source anchors or block ids.
- Add note metadata hover cards.
- Add an Obsidian command palette command such as `Ask Study Secretary`.

Phase 3:

- Add a source side panel.
- Add conflict review workflow.
- Allow accepted answers or conflict notes to be saved back into notes.
- Add full Obsidian launch/open-file integration.

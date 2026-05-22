# Demo Script

This script demonstrates the full MVP workflow.

## 1. Start the Agent

```bash
python main.py
```

For a local-only demo, choose no answer model and choose keyword fallback retrieval.

For a semantic local demo, choose no answer model and choose local Ollama embedding with `bge-m3:latest` from the numbered model list.

For a local LLM demo, choose local Ollama LLM and select an installed model from the numbered list. Keep the default local Ollama URL unless you intentionally run Ollama somewhere else.

For an online LLM demo, choose online LLM API, select a provider such as `berget`, enter a model, and paste the API key for this session.

Answer modes and automatic review question generation require an answer model. In local-only retrieval preview mode, those commands are shown as disabled and will prompt you to run `answer setup`.

## 2. Check Runtime Help

```text
help
skills
```

Expected result:

- The CLI lists commands such as `ask:`, `idea:`, `show pending`, `update`, `daily plan`, and `concept`.
- It also lists runtime model commands such as `answer setup`, `answer off`, `answer status`, `retrieval setup`, `retrieval off`, and `retrieval status`.
- The `skills` command lists the concrete agent skills, including retrieval, memory, note update, review, planning, and concept skills.

## 3. Check Runtime Model Status

```text
answer status
retrieval status
```

Expected result:

- The agent reports the current answer model mode.
- The agent reports whether retrieval is using local embeddings or keyword fallback.

You can switch models during the same session:

```text
answer setup
retrieval setup
```

## 4. Rebuild the Local Index

```text
reindex
```

Expected result:

- The agent reports how many chunks were indexed.
- If Ollama `bge-m3:latest` is available, the index includes local embeddings.
- If Ollama is unavailable, the agent falls back to keyword retrieval.

## 5. Ask an English Question

```text
ask: How does IR help AI agents?
```

Expected result:

- The agent retrieves context from `notes/`, `sources/`, and possibly `memory/`.
- The answer displays `Used context`.
- The answer displays source notes with evidence strength and potential conflict notes.

## 6. Ask a Chinese Question

```text
ask: IR 如何帮助 agent？
```

Expected result:

- Chinese-English mixed notes are retrieved.
- Source references are displayed.
- Source notes explain whether retrieved sources appear to supplement or conflict with each other.

## 7. Use Answer Modes

```text
mode explain: What is RAG?
mode exam: Explain inverted index.
mode note: Create a card for cosine similarity.
mode review: Quiz me on embeddings.
```

Expected result:

- The agent uses the same retrieval pipeline.
- The answer intent changes according to the selected mode.
- If no answer model is configured, the command is disabled and asks the user to run `answer setup`.

## 8. Generate Review Questions

```text
generate questions notes/rag.md
```

Expected result:

- The agent generates review questions from the note.
- If no answer model is configured, the command is disabled and asks the user to run `answer setup`.

## 9. Save a Temporary Idea

```text
idea: IR helps agents avoid relying only on generation by retrieving reliable context.
```

Expected result:

- The idea is saved as `idea_001`.
- A related note is suggested.

## 10. Show the Pending Queue

```text
show pending
```

Expected result:

- The pending idea appears with status `pending`.

## 11. Preview a Note Update

```text
preview update idea_001
```

Expected result:

- The agent shows a proposed diff.
- No file is changed.

## 12. Apply a Note Update With Approval

```text
update idea_001
```

When asked:

```text
Apply this update? [y/N]:
```

Type:

```text
y
```

Expected result:

- A backup is created.
- The note is updated.
- The idea is marked as `updated`.
- The local index is rebuilt.

## 13. Show All Pending Items

```text
show all pending
```

Expected result:

- `idea_001` appears with status `updated`.

## 14. Roll Back the Note

```text
rollback notes/agent.md
```

When asked:

```text
Rollback notes/agent.md to latest backup? [y/N]:
```

Type:

```text
y
```

Expected result:

- The note is restored from the latest backup.
- The current version is backed up before rollback.
- The index is rebuilt.

## 15. Add an Unresolved Question

```text
unresolved: Why does cosine similarity work for retrieval?
```

Expected result:

- The unresolved question is stored.

## 16. Generate a Daily Plan

```text
daily plan
```

Expected result:

- The plan includes review cards, pending ideas, unresolved questions, and a suggested concept.

## 17. Show Review Reminders

```text
show reviews
```

Expected result:

- The agent lists due cards or says no cards are due.

## 18. Inspect the Concept Graph

```text
concept RAG
```

Expected result:

- The agent shows tags, prerequisites, related concepts, and note path for RAG.

## 19. Structured API Demo

Exit the CLI:

```text
exit
```

Then run:

```bash
python main.py --json '{"task": "ask", "query": "IR 如何帮助 agent？"}'
```

Expected result:

- The program returns JSON with `status`, `answer`, `sources`, and `context`.

Run:

```bash
python main.py --json '{"task": "concept", "concept": "RAG"}'
```

Expected result:

- The program returns structured concept information.

## 20. Optional Online LLM Demo

Start again:

```bash
python main.py
```

Choose online setup, or run during the session:

```text
answer setup
```

Select a provider, for example:

```text
berget
```

Then ask:

```text
ask: IR 如何帮助 agent？
```

Expected result:

- The agent retrieves local context first.
- The online model generates a grounded answer.
- Sources are still displayed.

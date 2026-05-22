# Adaptive IR Study Secretary

Adaptive IR Study Secretary is a local Python agent that helps manage a personal study knowledge base. It uses information retrieval before generation: the agent retrieves context from personal notes, course material, and working memory, then answers with visible source references.

The project was built for an assignment about extending AI agents with Information Retrieval. The main idea is not just RAG answering, but a **memory consolidation loop**: temporary learning ideas can be saved, queued, previewed as Markdown note updates, approved by the user, backed up, written into knowledge cards, reindexed, and retrieved again in future answers.

Demo video: [`demo.mkv`](demo.mkv)

## Key Contribution

Most chatbots answer from conversation history or model knowledge. This agent keeps separate context layers and preserves source provenance:

```text
notes/      personal Markdown knowledge cards
sources/    course material, papers, assignment references
memory/     temporary ideas, pending updates, unresolved questions
```

Each retrieved chunk keeps metadata:

```text
source_type
file_path
chunk_id
score
content
```

Answers include a `Used context` section, so the user can inspect whether the response came from personal notes, source material, or temporary memory.

## Implemented Features

- Layered retrieval from `notes/`, `sources/`, and `memory/`.
- RAG-style answering with visible source references.
- Online LLM support through OpenAI-compatible APIs such as DeepSeek, Berget AI, OpenRouter, Groq, Mistral, and custom endpoints.
- Local LLM support through Ollama, LM Studio, or vLLM.
- Local Ollama embedding retrieval with `bge-m3:latest`.
- Keyword and character n-gram retrieval fallback when embeddings are unavailable.
- Temporary idea capture with `idea: ...`.
- Pending update queue with status management.
- Human-approved Markdown note update workflow.
- Backups before note writes and rollback support.
- Review reminders from note metadata.
- Daily study plan generation.
- Concept graph inspection from frontmatter and wikilinks.
- Answer modes such as explain, exam, note, review, and debug when an answer model is configured.
- Automatic review question generation when an answer model is configured.
- Structured JSON API for scripts, other agents, or future UI integrations.
- Prototype Tauri desktop client in `desktop/`.

## Quick Start

The core Python prototype uses only the standard library.

```bash
cd /path/to/agent
python -m compileall -q . -x 'desktop/node_modules|desktop/src-tauri/target|__pycache__'
python main.py
```

At startup, the CLI asks for two separate model choices:

1. **Answer model**: online LLM API, local Ollama LLM, or no LLM.
2. **Retrieval model**: local Ollama embedding retrieval or keyword fallback only.

For the safest local demo, choose:

```text
Answer model: No LLM, retrieval preview only
Retrieval model: Keyword fallback only
```

For a stronger generated-answer demo, choose an online provider such as DeepSeek:

```text
Answer model: Online LLM API
Provider: deepseek
Model: deepseek-chat
Base URL: https://api.deepseek.com/v1
```

Interactive API keys are not saved.

## Demo Flow

A short distinction-focused demo can use this sequence:

```text
skills
ask: distinction demonstration layered retrieval memory approved knowledge-card update
ask: source provenance source_type file_path chunk_id score Used context
idea: IR agents can preserve user-specific learning insights through approved note updates.
show pending
preview update idea_001
update idea_001
ask: preserve user-specific learning insights approved note updates
concept Layered Retrieval
show reviews
```

If the saved idea receives a different id, replace `idea_001` with the id printed by the CLI.

This demo shows:

- the skill-based agent design,
- layered retrieval and source display,
- source provenance,
- memory capture,
- pending update management,
- human-approved note updates,
- backup and reindexing,
- concept metadata,
- review reminders.

## Example Commands

```text
help
skills
reindex
ask: How does IR help AI agents?
ask: IR 如何帮助 agent？
mode explain: What is RAG?
mode exam: Explain inverted index.
mode note: Create a note card for cosine similarity.
mode review: Quiz me on embeddings.
generate questions notes/rag.md
idea: IR helps agents retrieve reliable context before answering.
show pending
show all pending
preview update idea_001
update idea_001
rollback notes/agent.md
unresolved: Why does cosine similarity work for retrieval?
daily plan
show reviews
concept RAG
exit
```

Example output includes sources:

```text
Used context:
- [^agent-chunk_001] notes/agent.md#chunk_001 (note, score=0.41)
- [^assignment-chunk_001] sources/assignment.txt#chunk_001 (source_material, score=0.27)
```

## Model Configuration

The answer model and retrieval model are independent.

### Online LLM

For repeated local use, copy `.env.example` to `.env` and fill in a provider key:

```bash
cp .env.example .env
```

DeepSeek example:

```text
LLM_PROVIDER=deepseek
LLM_API_KEY=your_deepseek_key_here
LLM_MODEL=deepseek-chat
```

Generic OpenAI-compatible example:

```text
LLM_PROVIDER=openai_compatible
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.example.com/v1
LLM_MODEL=your-model-name
```

Berget AI example:

```text
LLM_PROVIDER=berget
LLM_API_KEY=your_berget_key_here
LLM_MODEL=gemma-4-31B-it
```

### Local LLM

For local generation through Ollama:

```bash
ollama pull llama3.1
python main.py
```

Then choose local Ollama LLM in the answer model setup.

### Local Embeddings

For semantic retrieval through local embeddings:

```bash
ollama pull bge-m3
python main.py
```

Then choose local embedding retrieval in the retrieval setup.

If Ollama or the embedding model is unavailable, the system falls back to keyword and character n-gram retrieval.

## Configuration

Default paths live in `config.json`:

```json
{
  "vault_path": null,
  "notes_paths": ["notes"],
  "sources_paths": ["sources"],
  "memory_path": "memory",
  "index_path": "index/vector_index.json",
  "backups_path": "backups",
  "retrieval_mode": "local_embedding",
  "embedding_provider": "ollama",
  "embedding_model": "bge-m3:latest",
  "embedding_base_url": "http://localhost:11434",
  "embedding_max_chars": 200
}
```

For an Obsidian vault, set `vault_path` and make `notes_paths` and `sources_paths` either vault-relative or absolute.

## Structured API

The agent can be called without the interactive CLI:

```bash
python main.py --json '{"task": "ask", "query": "IR 如何帮助 agent？"}'
```

List available skills:

```bash
python main.py --json '{"task": "skills"}'
```

Call a skill directly:

```bash
python main.py --json '{"task": "skill", "skill": "retrieve_answer", "args": {"query": "What is source provenance?"}}'
```

Request Obsidian-oriented rendered Markdown:

```bash
python main.py --json '{"task": "ask", "query": "IR 如何帮助 agent？", "render_mode": "obsidian"}'
```

Write actions such as note updates and rollback require explicit approval in the API payload.

## Project Structure

```text
.
├── main.py                    # CLI and JSON entry point
├── agent.py                   # Composition root for the agent
├── agent_api.py               # Structured API for scripts and future UIs
├── agent_skills/              # Skill modules and registry
├── retriever.py               # Layered retrieval
├── indexer.py                 # Document loading, chunking, indexing
├── embedding_client.py        # Local Ollama embedding client
├── llm_client.py              # Online/local LLM adapters
├── memory.py                  # Working memory storage
├── queue_manager.py           # Pending idea queue
├── note_updater.py            # Markdown update proposals and writes
├── review_scheduler.py        # Review-card scheduling
├── daily_planner.py           # Daily study plan
├── concept_graph.py           # Metadata and wikilink concept graph
├── notes/                     # Demo personal knowledge cards
├── sources/                   # Demo source material
├── memory/                    # Runtime memory JSON files
├── docs/                      # Design notes and submission checklist
├── examples/                  # Demo script
├── desktop/                   # Prototype Tauri desktop client
├── demo.mkv                   # Demo video
├── Report.pdf                 # Final assignment report PDF
├── REPORT.md                  # Markdown report source
├── REPORT.tex                 # LaTeX report source
└── README.md
```

Generated directories such as `desktop/node_modules/`, `desktop/src-tauri/target/`, `__pycache__/`, logs, `.env`, and generated retrieval indexes should not be committed.

## Desktop Prototype

The desktop client is optional. It is a Tauri + Vite prototype that calls the Python agent through a local bridge.

```bash
cd desktop
npm install
npm run tauri:dev
```

The desktop app starts `../desktop_bridge.py` automatically. See `desktop/README.md` for details.

## Report and Demo

- Final report: `Report.pdf`
- Report source: `REPORT.md` and `REPORT.tex`
- Demo video: `demo.mkv`
- Demo script: `examples/demo_script.md`
- Submission checklist: `docs/submission_checklist.md`

The report includes the GitHub repository link and points to the local demo video file.

## Limitations

- The corpus is small and intended for demonstration.
- No formal precision/recall evaluation is included yet.
- PDF ingestion is not implemented.
- Web search and online source retrieval are future work.
- LLM-generated answers require either an online API key or a configured local LLM.
- Note update proposals are currently simple Markdown append-style updates.
- Review scheduling uses simple metadata rules.
- The desktop app is a prototype; the CLI and JSON API are the main working interfaces.

## Future Work

- Build an Obsidian plugin around the existing JSON API.
- Add web or paper search with source reliability checks.
- Improve note update proposals with richer LLM-assisted editing.
- Add formal retrieval evaluation.
- Add better conflict detection across retrieved sources.
- Improve the desktop UI for daily use.

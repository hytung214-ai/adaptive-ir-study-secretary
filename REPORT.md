# Adaptive IR Study Secretary: A Layered Retrieval Agent with Human-Approved Memory Consolidation

## 1. Motivation

I often use Obsidian to create knowledge cards as my personal knowledge base, but maintaining these cards in an organized way is itself a problem. For me, the main difficulty is that knowledge cards need both regular review and continuous updates as my understanding changes. In practice, this creates two conflicts. On one hand, if I immediately update a card whenever I get a new idea, I may spend time adjusting formatting, wording, and links, which interrupts my thinking process. On the other hand, if I do not record the idea immediately, it is easy to forget it. Review has a similar problem: some cards should be revisited, but I may not remember to review them at the right time.

To address this, I built a study-secretary AI agent. Its goal is not to be a normal chatbot, but a local assistant that manages learning context. It first uses information retrieval to find relevant content from personal notes, course materials, and temporary memory, and then lets an LLM answer questions or perform learning-related tasks such as saving update ideas, suggesting reviews, and supporting multilingual explanations. In other words, the system is not designed to let the model generate answers from nothing. The agent first finds appropriate context and then shows which sources were used.

## 2. System Design

The core system is a local Python agent. It mainly runs through a command-line interface, but it also provides a structured JSON API so that it can later be called by a desktop app, an Obsidian plugin, or another agent. The overall architecture is:

```text
User
  -> CLI / JSON API
  -> StudySecretaryAgent
  -> Skill Registry
  -> Layered Retriever
       -> notes/
       -> sources/
       -> memory/
  -> LLM Answer + Source Display
  -> Memory Queue / Note Update / Review Planner
```

`StudySecretaryAgent` composes the main system components: retriever, memory store, pending queue, LLM client, note updater, review scheduler, and daily planner. The agent's capabilities are organized as skills, such as retrieval answering, saving temporary ideas, listing pending updates, previewing note changes, applying user-approved note updates, generating daily plans, and inspecting concept metadata. This makes the system more than a question-answering script. It is an extensible agent framework where tasks can be executed through explicit skills or called through the JSON API.

The system also separates the answer model from the retrieval model. The answer component can connect to online LLM APIs, including OpenAI-compatible providers, DeepSeek, Berget AI, and OpenRouter. It can also connect to local model servers such as Ollama, LM Studio, or vLLM. This means the demo can use an online model for better generation quality, while privacy-sensitive or local-only settings can switch to local models. The retrieval component can independently use a local embedding model, so the answer model and embedding model do not have to come from the same provider.

## 3. Information Retrieval Extension

The main IR extension in this project is layered retrieval. The system does not mix all documents into one undifferentiated document pool. Instead, it separates context into three layers:

- `notes/`: personal knowledge cards, representing my own understanding.
- `sources/`: course materials, papers, textbooks, or assignment requirements, representing more authoritative reference material.
- `memory/`: temporary ideas, unresolved questions, and pending updates collected during study.

The key idea is provenance-aware retrieval. Each retrieved chunk keeps metadata such as `source_type`, `file_path`, `chunk_id`, and `score`. After answering, the agent prints `Used context`, so the user can inspect whether the answer was based on personal notes, source material, or temporary memory.

The current system supports a local keyword and character n-gram retrieval fallback, and it also supports local semantic retrieval through Ollama embeddings. The default embedding setup uses a local Ollama service with the `bge-m3:latest` model, which is small enough to run on many personal computers. This means the system can build a vector index for local notes without uploading them to an online service. If Ollama or the embedding model is unavailable, the system falls back to keyword and character-level retrieval, so the basic workflow remains runnable.

This model separation makes the system flexible. An online LLM can be used to generate high-quality answers, while a local embedding model protects the retrieval process over personal notes. Alternatively, in a fully local setup, both the LLM and embedding model can run locally. For Chinese, English, and mixed Chinese-English notes, character-level retrieval also helps the system find relevant content even without embeddings. Future versions may extend retrieval to wiki pages, web search, or online papers, but that would require additional handling of source reliability, citation, and hallucination risks. Therefore, the current version focuses on inspectable and controllable retrieval over a local knowledge base.

## 4. Novel Agent Loop: Memory Consolidation

The most novel part of this project is not a single RAG answer, but the memory consolidation loop. In many chatbots, memory remains in conversation history. In this agent, temporary learning ideas can be transformed into maintainable knowledge cards.

The workflow is:

```text
temporary idea
  -> pending queue
  -> proposed Markdown diff
  -> human approval
  -> backup
  -> note update
  -> reindex
  -> future retrieval
```

When the user enters `idea: ...`, the system does not immediately edit any notes. Instead, it saves the idea into a pending queue. The user can then run `preview update` to inspect a proposed Markdown diff. Only after explicit user approval does the system create a backup, write the update, mark the idea as processed, and rebuild the retrieval index. In this way, new knowledge moves from temporary memory into long-term knowledge cards and can be retrieved in future answers.

This workflow makes agent actions safer and better suited to learning. It does not interrupt the user's current thinking process, but it also prevents useful ideas from being lost. At the same time, it allows the agent to help maintain the knowledge base while keeping the user in control of actual file changes.

## 5. Implemented Features

The current prototype implements a runnable local study-secretary workflow. The main features include RAG answering with source display, temporary idea capture through `idea:`, pending queue inspection and status management, diff preview for note updates, user-approved writing, backups and rollback, review reminders based on note metadata, daily study planning, concept graph inspection, and a structured JSON API for external tools. The system also provides multiple answer modes, such as explain, exam, note, review, and debug, and can generate review questions when an LLM is configured.

The project also keeps interfaces for future expansion. The CLI is the current main demo interface, the JSON API can be called by other agents or scripts, and the desktop and Obsidian integration are future directions. Together, these features show a complete loop: retrieve context, generate an answer, save learning ideas, approve knowledge-base updates, and include the updated content in future retrieval.

## 6. Limitations and Future Work

The current system is still a prototype. First, the test corpus is small, and I have not performed a strict IR evaluation with metrics such as precision, recall, or a user study. Second, web retrieval and online source integration are not yet implemented; if added later, they will require careful handling of source reliability and citation. Third, the desktop interface and Obsidian integration are currently future directions, while the main working interface is still the CLI and JSON API.

In the future, I would like to extend this into an Obsidian plugin or a cross-platform study agent. The goal would be for users to save ideas, inspect pending updates, approve note changes, and schedule reviews directly while writing notes. The current project already prepares for this through the structured API, skill registry, and Markdown-friendly note workflow.

## 7. Reflection on AI Coding Tools

In this project, I used AI tools to help me understand what an agent should include, how the system could be organized, and how to generate the project scaffold and many of the scripts. AI was very helpful for rapid prototyping, explaining code, and generating repetitive modules. However, I also had to redo parts of the project several times, because AI often suggested the simplest solution for the immediate problem rather than a design that was systematic and maintainable in the long term.

For example, the early skill design was only a set of scripts that behaved somewhat like skills. They could run, but the structure was not unified. Later, when I wanted to reorganize them into a real `agent_skills/` module, I found that many interfaces and responsibilities had to be redesigned. This made me realize that before using AI, the human developer still needs to understand the direction and boundaries of the task. AI is useful for implementation, drafting code, and debugging, but it should not fully replace architectural decisions. This is especially important in agent projects, because without a clear design for memory, tools, retrieval, and approval workflows, the system can easily become a pile of unrelated features.

## Links

- GitHub repository: https://github.com/hytung214-ai/adaptive-ir-study-secretary
- Demo video: `demo.mkv` in the repository root

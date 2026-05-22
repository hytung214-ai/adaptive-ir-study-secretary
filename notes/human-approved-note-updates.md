---
title: Human Approved Note Updates
created: 2026-05-22
updated: 2026-05-22
last_reviewed: 2026-05-20
familiarity: 2
difficulty: 3
importance: 5
review_count: 1
next_review: 2026-05-22
tags:
  - safety
  - note-update
  - agent-action
prerequisites:
  - Memory Consolidation
related:
  - Source Provenance
  - Layered Retrieval
---

# Human Approved Note Updates

Human approved note updates are a safety pattern for agents that can modify user files.

The agent should not directly rewrite a knowledge card just because it found a related idea. Instead, it should:

1. Find the pending idea.
2. Select a likely related note.
3. Generate a proposed Markdown diff.
4. Ask the user for explicit approval.
5. Create a backup before writing.
6. Rebuild the retrieval index after the update.

This pattern makes agent actions inspectable and reversible. It also supports the course requirement that actions can count as information retrieval when they help the system find, maintain, or improve context.

Related ideas: [[Memory Consolidation]], [[Source Provenance]], [[AI Agent]].

中文理解：这个功能适合用来说明“安全的 agent action”。agent 可以帮用户更新知识库，但必须先展示 diff、等待确认、创建备份，然后才能写入文件。

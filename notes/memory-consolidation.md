---
title: Memory Consolidation
created: 2026-05-22
updated: 2026-05-22
last_reviewed: 2026-05-18
familiarity: 1
difficulty: 4
importance: 5
review_count: 0
next_review: 2026-05-22
tags:
  - memory
  - agent
  - knowledge-management
prerequisites:
  - AI Agent
  - Layered Retrieval
related:
  - Human Approved Note Updates
  - RAG
---

# Memory Consolidation

Memory consolidation is the process of turning temporary user ideas into durable knowledge.

In this study secretary agent, the user can save an idea with `idea: ...`. The idea first goes into a pending queue instead of directly changing a knowledge card.

The agent can then propose a Markdown update, show a diff, ask for approval, create a backup, apply the update, and rebuild the retrieval index.

This creates a learning loop:

```text
temporary idea -> pending queue -> preview diff -> approved note update -> reindex -> future retrieval
```

The loop matters because the agent does not only answer questions. It helps the user preserve new understanding so that later answers can use that updated personal context.

Related ideas: [[Human Approved Note Updates]], [[Layered Retrieval]], [[RAG]].

中文理解：memory consolidation 是这个项目最适合 demo 的创新点。用户临时想到的内容不会消失在聊天历史里，而是可以经过确认后进入知识卡片，并在之后的问题中被重新检索到。

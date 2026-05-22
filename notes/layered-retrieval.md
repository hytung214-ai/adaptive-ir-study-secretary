---
title: Layered Retrieval
created: 2026-05-22
updated: 2026-05-22
last_reviewed: 2026-05-19
familiarity: 2
difficulty: 3
importance: 5
review_count: 1
next_review: 2026-05-22
tags:
  - IR
  - retrieval
  - agent
prerequisites:
  - RAG
  - AI Agent
related:
  - Memory Consolidation
  - Source Provenance
  - Human Approved Note Updates
---

# Layered Retrieval

Layered retrieval means the agent searches different knowledge sources separately instead of mixing everything into one flat document pool.

In this project, the three retrieval layers are:

- `notes/`: the user's personal understanding and knowledge cards.
- `sources/`: course material, assignment requirements, and authoritative references.
- `memory/`: temporary ideas, pending updates, and unresolved questions.

The main benefit is source provenance. When the agent answers a question, it can explain whether the answer came from personal notes, course material, or temporary memory.

This is different from a simple chatbot because the answer is grounded in retrieved evidence. It is also different from a basic RAG demo because the agent preserves the role of each source layer.

Related ideas: [[RAG]], [[Memory Consolidation]], [[Source Provenance]].

中文理解：分层检索的重点不是“找几个相似文本”而已，而是让 agent 知道上下文来自哪里。个人笔记代表用户自己的理解，课程材料代表权威要求，memory 代表还没有整理进知识库的临时想法。

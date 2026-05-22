---
title: Evidence Strength
created: 2026-05-22
updated: 2026-05-22
last_reviewed: 2026-05-19
familiarity: 2
difficulty: 2
importance: 3
review_count: 0
next_review: 2026-05-24
tags:
  - evaluation
  - evidence
  - retrieval
prerequisites:
  - Source Provenance
related:
  - Layered Retrieval
  - RAG
---

# Evidence Strength

Evidence strength is a lightweight label that explains how relevant a retrieved source appears to be.

In the demo, evidence strength is based on retrieval score. A high score suggests the chunk is closely related to the query, while a weak score means the chunk may only partially support the answer.

Evidence strength is not the same as factual correctness. It is a retrieval signal that helps the user judge whether the answer has enough local support.

This is useful for evaluation because the demo can show not only the final answer, but also which sources were retrieved and how strongly they matched the query.

Related ideas: [[Source Provenance]], [[Layered Retrieval]], [[RAG]].

中文理解：evidence strength 可以帮助演示“这个答案是不是有依据”。它不是最终真理判断，而是一个检索相关性的提示。

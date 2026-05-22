---
title: Source Provenance
created: 2026-05-22
updated: 2026-05-22
last_reviewed: 2026-05-21
familiarity: 3
difficulty: 2
importance: 4
review_count: 1
next_review: 2026-05-23
tags:
  - IR
  - evidence
  - grounding
prerequisites:
  - Layered Retrieval
related:
  - RAG
  - Evidence Strength
  - Human Approved Note Updates
---

# Source Provenance

Source provenance means keeping track of where retrieved context came from.

For this project, each retrieved chunk keeps metadata such as:

- `source_type`
- `file_path`
- `chunk_id`
- `score`

The answer then prints source references under `Used context`. This makes the agent easier to inspect because the user can see which card, course source, or memory item influenced the answer.

Source provenance is important for learning tasks. If an answer is based only on temporary memory, the user may want to verify it. If it is based on course material, it may carry more authority.

Related ideas: [[Layered Retrieval]], [[RAG]], [[Evidence Strength]].

中文理解：source provenance 让 agent 的回答更透明。它不是只给一个流畅答案，而是说明答案用了哪些上下文、来自哪一层、相关度大概是多少。

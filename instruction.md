# Adaptive IR Study Secretary Agent — Project Instructions
# 自适应信息检索学习秘书智能体——项目指令

## 0. Project Goal
## 0. 项目目标

Build an AI agent that acts as a personal study secretary.
构建一个扮演个人学习秘书角色的 AI agent。

The agent should use Information Retrieval methods to retrieve context from personal notes, course materials, and memory.
该 agent 应该使用信息检索方法，从个人笔记、课程资料和 memory 中检索上下文。

The agent should help the user answer questions, store ideas, update knowledge cards, schedule reviews, and generate daily study plans.
该 agent 应该帮助用户回答问题、暂存想法、更新知识卡片、安排复习，并生成每日学习计划。

The system should be practical, runnable, and suitable for a course assignment about extending an AI agent with IR-based context improvement.
该系统应该实用、可运行，并适合用于一个关于“用基于 IR 的上下文改进来扩展 AI agent”的课程作业。

The project should be implemented as a local Python project first, preferably with a command-line interface.
该项目应该首先实现为一个本地 Python 项目，最好使用命令行界面。

Do not build a complex web frontend unless the core system is already finished.
除非核心系统已经完成，否则不要构建复杂的网页前端。

---

## 1. Core Concept
## 1. 核心概念

The agent is not just a chatbot.
该 agent 不只是一个聊天机器人。

It should combine LLM reasoning, layered information retrieval, temporary memory, pending update queue, human-approved note updates, review reminders, and daily planning.
它应该结合 LLM 推理、分层信息检索、临时记忆、待处理更新队列、用户批准的笔记更新、复习提醒和每日计划。

The agent should treat different knowledge sources differently.
该 agent 应该区别对待不同类型的知识来源。

Personal notes are the user's main understanding layer.
个人笔记是用户的主要理解层。

Course materials are the authoritative reference layer.
课程资料是权威参考层。

Memory is the temporary buffer for user ideas, corrections, and pending updates.
Memory 是用户想法、修正和待处理更新的临时缓冲区。

---

# Layer 1: Basic IR Layer
# 第一层：基础 IR 层

## 1.1 Layered Retrieval
## 1.1 分层检索

Implement retrieval from three separate sources.
实现从三个独立来源中进行检索。

```text
notes/
sources/
memory/
```

The agent should not mix all documents into one undifferentiated pool.
该 agent 不应该把所有文档混成一个不加区分的文档池。

It should retrieve separately from personal notes, course materials, and memory.
它应该分别从个人笔记、课程资料和 memory 中检索。

```text
notes/      # user's personal Markdown knowledge cards
sources/    # course materials, assignment requirements, lecture notes
memory/     # saved user insights, pending ideas, unresolved questions
```

```text
notes/      # 用户个人 Markdown 知识卡片
sources/    # 课程资料、作业要求、讲义笔记
memory/     # 已保存的用户理解、待处理想法、未解决问题
```

The retrieval result should preserve metadata.
检索结果应该保留元数据。

```json
{
  "source_type": "note | source_material | memory",
  "file_path": "notes/rag.md",
  "chunk_id": "chunk_003",
  "content": "...",
  "score": 0.82
}
```

## 1.2 Source Display
## 1.2 来源显示

Every answer must display the sources it used.
每个回答都必须显示它使用了哪些来源。

Example output:
示例输出：

```text
Used context:
- notes/rag.md#chunk_003
- sources/assignment.txt#chunk_001
- memory/pending_ideas.json#idea_005
```

```text
使用的上下文：
- notes/rag.md#chunk_003
- sources/assignment.txt#chunk_001
- memory/pending_ideas.json#idea_005
```

The goal is to prove that the answer is grounded in retrieved context, not generated blindly by the LLM.
目标是证明回答基于检索到的上下文，而不是由 LLM 盲目生成。

## 1.3 RAG Answering
## 1.3 RAG 回答

The agent should answer questions using this pipeline.
该 agent 应该使用以下流程回答问题。

```text
User question
→ retrieve from notes
→ retrieve from sources
→ retrieve from memory
→ merge ranked context
→ send question + context to LLM
→ generate grounded answer
→ display answer + sources
```

```text
用户问题
→ 从 notes 中检索
→ 从 sources 中检索
→ 从 memory 中检索
→ 合并并排序上下文
→ 将问题 + 上下文发送给 LLM
→ 生成有依据的回答
→ 显示回答 + 来源
```

---

# Layer 2: Required Assignment Layer
# 第二层：本任务必做层

## 2.1 Basic Agent Functions
## 2.1 Agent 基本功能

The agent should support basic user interaction.
该 agent 应该支持基础用户交互。

It should accept user input from the terminal.
它应该从终端接收用户输入。

It should classify the user input into task types.
它应该把用户输入分类为不同任务类型。

```text
ask_question
save_idea
show_pending_updates
update_card
show_review_plan
show_daily_plan
```

A simple rule-based classifier is acceptable for the MVP.
MVP 阶段可以使用简单的基于规则的分类器。

LLM-based classification can be added later.
之后可以再加入基于 LLM 的分类。

## 2.2 Temporary Memory Storage
## 2.2 临时记忆存储

The user should be able to save a temporary idea without immediately updating notes.
用户应该能够暂存一个想法，而不必立刻更新笔记。

Example command:
示例命令：

```text
idea: IR in agents mainly helps find reliable context and prevents the LLM from answering only by generation.
```

```text
idea: IR 在 agent 中主要帮助找到可靠上下文，并防止 LLM 只依靠生成来回答。
```

The system should save this idea into memory.
系统应该把这个想法保存进 memory。

Each saved idea should include metadata.
每个保存的想法都应该包含元数据。

```json
{
  "id": "idea_001",
  "created_at": "2026-05-17 21:30",
  "idea": "IR in agents mainly helps find reliable context and prevents the LLM from answering only by generation.",
  "related_note": "notes/agent.md",
  "related_concepts": ["AI agent", "IR", "RAG"],
  "source": "user_feedback",
  "status": "pending",
  "priority": "normal"
}
```

```json
{
  "id": "idea_001",
  "created_at": "2026-05-17 21:30",
  "idea": "IR 在 agent 中主要帮助找到可靠上下文，并防止 LLM 只依靠生成来回答。",
  "related_note": "notes/agent.md",
  "related_concepts": ["AI agent", "IR", "RAG"],
  "source": "user_feedback",
  "status": "pending",
  "priority": "normal"
}
```

## 2.3 Pending Queue
## 2.3 待处理队列

Implement a pending queue for ideas that may need to be updated into notes.
为可能需要更新进笔记的想法实现一个待处理队列。

The pending queue should support adding an item, listing pending items, marking an item as updated, marking an item as ignored, and postponing an item.
该待处理队列应该支持添加事项、列出待处理事项、标记为已更新、标记为已忽略，以及推迟处理。

The pending queue is not optional.
待处理队列不是可选功能。

It is the mechanism behind delayed note updates.
它是延迟笔记更新背后的机制。

## 2.4 Card Update Reminder
## 2.4 卡片更新提醒

The agent should be able to show pending ideas that may need to be added to knowledge cards.
该 agent 应该能够显示可能需要加入知识卡片的待处理想法。

Example command:
示例命令：

```text
show pending
```

Example output:
示例输出：

```text
Pending note updates:
1. idea_001 → suggested note: notes/agent.md
2. idea_002 → suggested note: notes/rag.md
```

```text
待处理笔记更新：
1. idea_001 → 建议卡片：notes/agent.md
2. idea_002 → 建议卡片：notes/rag.md
```

The system should ask whether the user wants to update the related card now.
系统应该询问用户是否现在更新相关卡片。

## 2.5 Human-Approved Card Updating
## 2.5 用户批准的卡片更新

The agent must not silently overwrite personal notes.
该 agent 绝不能静默覆盖个人笔记。

The update workflow must follow these steps.
更新流程必须遵循以下步骤。

```text
select pending idea
→ find related note
→ generate proposed Markdown update
→ show proposed update or diff
→ ask user for approval
→ if approved, backup old note
→ write updated note
→ mark idea as updated
```

```text
选择待处理想法
→ 找到相关笔记
→ 生成建议的 Markdown 更新
→ 显示建议更新或 diff
→ 请求用户批准
→ 如果用户批准，则备份旧笔记
→ 写入更新后的笔记
→ 将该想法标记为已更新
```

The user must remain in control.
用户必须始终保留最终控制权。

## 2.6 Review Reminder
## 2.6 复习提醒

The agent should generate review reminders based on note metadata.
该 agent 应该根据笔记元数据生成复习提醒。

Each Markdown note may contain YAML metadata.
每个 Markdown 笔记可以包含 YAML 元数据。

```yaml
---
title: AI Agent
created: 2026-05-17
updated: 2026-05-17
last_reviewed: 2026-05-17
familiarity: 2
difficulty: 3
importance: 4
review_count: 1
next_review: 2026-05-18
tags:
  - IR
  - Agent
  - RAG
---
```

A simple spaced-review rule is enough.
使用简单的间隔复习规则就足够。

```text
new card review intervals:
Day 1 → Day 3 → Day 7 → Day 14 → Day 30
```

```text
新卡片复习间隔：
第 1 天 → 第 3 天 → 第 7 天 → 第 14 天 → 第 30 天
```

If familiarity is low, schedule earlier review.
如果熟悉程度低，就提前安排复习。

If familiarity is high, schedule later review.
如果熟悉程度高，就延后安排复习。

If a card has been significantly updated, schedule earlier review.
如果一张卡片被重大更新，也应该提前安排复习。

## 2.7 Daily Study Plan
## 2.7 每日学习计划

The agent should generate a daily study plan.
该 agent 应该生成每日学习计划。

Example command:
示例命令：

```text
daily plan
```

The plan should include due review cards, pending note updates, unresolved questions, and suggested new concepts.
该计划应该包括到期复习卡片、待处理笔记更新、未解决问题和建议学习的新概念。

The daily plan should avoid overload.
每日计划应该避免过载。

Use a simple load-control rule.
使用简单的学习负荷控制规则。

```text
max 3 review cards per day
max 2 pending ideas per day
max 1 unresolved question per day
max 1 new concept per day
```

```text
每天最多 3 张复习卡片
每天最多 2 条待处理想法
每天最多 1 个未解决问题
每天最多 1 个新概念
```

---

# Layer 3: Required Enhancement Layer
# 第三层：必做提升层

These features are required enhancements and should be implemented after Layer 1 and Layer 2.
这些功能是必做提升项，应该在第一层和第二层完成后实现。

## 3.1 Unresolved Question Pool
## 3.1 未解决问题池

The agent should store questions that the user has not fully understood yet.
该 agent 应该保存用户尚未完全理解的问题。

Example command:
示例命令：

```text
unresolved: Why does cosine similarity use dot product?
```

```text
unresolved: 为什么 cosine similarity 使用 dot product？
```

Example stored item:
示例存储项：

```json
{
  "id": "question_001",
  "question": "Why does cosine similarity use dot product?",
  "related_note": "notes/tfidf.md",
  "related_concepts": ["cosine similarity", "dot product", "vector space model"],
  "status": "unresolved",
  "created_at": "2026-05-17",
  "next_action": "review with lecture notes"
}
```

```json
{
  "id": "question_001",
  "question": "为什么 cosine similarity 使用 dot product？",
  "related_note": "notes/tfidf.md",
  "related_concepts": ["cosine similarity", "dot product", "vector space model"],
  "status": "unresolved",
  "created_at": "2026-05-17",
  "next_action": "结合讲义复习"
}
```

Unresolved questions should appear in the daily study plan.
未解决问题应该出现在每日学习计划中。

## 3.2 Concept Dependency Graph
## 3.2 概念依赖图

The agent should maintain a lightweight concept dependency graph.
该 agent 应该维护一个轻量级概念依赖图。

This can be implemented through note metadata first.
这可以先通过笔记元数据实现。

Example YAML fields:
示例 YAML 字段：

```yaml
prerequisites:
  - embedding
  - cosine similarity
related:
  - RAG
  - vector database
```

The agent should use these dependencies to generate better study plans.
该 agent 应该使用这些依赖关系来生成更合理的学习计划。

If the user wants to study RAG, but the note metadata says RAG requires embeddings and cosine similarity, then the agent should recommend reviewing those prerequisite concepts first.
如果用户想学习 RAG，但笔记元数据表明 RAG 需要 embedding 和 cosine similarity，那么 agent 应该建议用户先复习这些前置概念。

## 3.3 Version Backup and Rollback
## 3.3 版本备份与回滚

Before updating any note, the agent must create a backup.
在更新任何笔记之前，agent 必须创建备份。

Example backup path:
示例备份路径：

```text
backups/rag_2026-05-17_2130.md
```

The agent should support rollback.
该 agent 应该支持回滚。

Example command:
示例命令：

```text
rollback notes/rag.md
```

The goal is to make note updating safe.
目标是让笔记更新变得安全。

---

# Layer 4: Optional Enhancement Layer
# 第四层：选做提升层

These features are valuable but optional.
这些功能有价值，但属于选做。

They should be implemented only after the required layers are working.
它们应该只在必做层已经可以运行后再实现。

## 4.1 Evidence-Strength Labeling
## 4.1 证据强度标记

The agent can label the role of each source.
该 agent 可以标记每个来源的作用。

Example:
示例：

```text
Evidence used:
- Core understanding: notes/rag.md
- Standard reference: sources/lecture03.txt
- Recent supplement: memory/pending_ideas.json
```

```text
使用的证据：
- 理解核心：notes/rag.md
- 标准参考：sources/lecture03.txt
- 近期补充：memory/pending_ideas.json
```

This should reflect the layered retrieval design.
这应该体现分层检索设计。

## 4.2 Source Notes and Potential Conflict Warning
## 4.2 来源备注与潜在冲突提示

The agent should not present retrieval confidence as factual correctness.
该 agent 不应该把检索置信度包装成事实正确性。

Instead, the agent should make sources transparent and show whether retrieved sources appear to supplement or conflict with each other.
相反，agent 应该透明展示来源，并说明检索到的来源之间是否像是在互相补充或存在潜在冲突。

Example:
示例：

```text
Source notes:
- Source summary: Retrieved 2 note result(s), 1 source-material result(s).
- Relevance note: evidence strength reflects retrieval relevance, not factual correctness.
- Conflict notes:
  - No obvious conflict detected across retrieved sources.
- Supplement notes:
  - Memory results are treated as recent supplements, not stable references.
```

```text
来源备注：
- 来源摘要：检索到 2 条个人笔记和 1 条课程资料。
- 相关性备注：证据强度代表检索相关性，不代表事实正确性。
- 冲突备注：
  - 没有在检索来源之间发现明显冲突。
- 补充备注：
  - memory 结果应视为近期补充，而不是稳定参考。
```

For the MVP, conflict detection can be conservative and should label uncertain cases as potential conflicts rather than final judgments.
MVP 阶段的冲突检测可以保守一些，应把不确定情况标记为潜在冲突，而不是最终判断。

## 4.3 Answer Mode Selection
## 4.3 回答模式选择

The agent can support different answer modes.
该 agent 可以支持不同回答模式。

Answer modes require a configured answer model.
回答模式需要先配置回答模型。

If no online LLM or local LLM is configured, the UI should disable these options or explain that the user must run `answer setup` first.
如果没有配置在线 LLM 或本地 LLM，界面应该禁用这些选项，或说明用户需要先运行 `answer setup`。

Suggested modes:
建议模式：

```text
explain
exam
note
review
debug
```

Example commands:
示例命令：

```text
mode explain: What is RAG?
mode exam: Explain inverted index.
mode note: Create a card for cosine similarity.
mode review: Quiz me on embeddings.
mode debug: Check this Python error.
```

```text
mode explain: 什么是 RAG？
mode exam: 解释 inverted index。
mode note: 为 cosine similarity 创建一张卡片。
mode review: 用 embeddings 考我。
mode debug: 检查这个 Python 报错。
```

Each mode can use a different prompt template.
每个模式可以使用不同的 prompt 模板。

## 4.4 Note-Card Quality Check
## 4.4 笔记卡片质量检查

The agent can check whether a note card is complete.
该 agent 可以检查一张笔记卡片是否完整。

Example command:
示例命令：

```text
check-card notes/rag.md
```

The quality check should inspect whether the card has a definition, intuitive explanation, examples, sources, related concepts, and review metadata.
质量检查应该检查卡片是否有定义、直觉解释、例子、来源、相关概念和复习元数据。

Example output:
示例输出：

```text
Missing:
- No concrete example.
- No prerequisite concepts.
- No source reference.
```

```text
缺失项：
- 没有具体例子。
- 没有前置概念。
- 没有来源引用。
```

## 4.5 Automatic Review Question Generation
## 4.5 自动生成复习题

The agent can generate review questions from a card.
该 agent 可以根据卡片生成复习题。

Automatic review question generation requires a configured answer model.
自动生成复习题需要先配置回答模型。

Without an answer model, this option should be disabled rather than replaced by a weak rule-based substitute.
没有回答模型时，这个选项应该被禁用，而不是用很弱的规则版替代。

Example command:
示例命令：

```text
generate questions notes/rag.md
```

Output:
输出：

```text
Q1: What is the role of retrieval in RAG?
Q2: Why is source grounding important?
Q3: How is memory different from course material?
```

```text
问题 1：retrieval 在 RAG 中的作用是什么？
问题 2：为什么 source grounding 很重要？
问题 3：memory 和课程资料有什么区别？
```

The user's answers can later update familiarity metadata.
用户的回答之后可以用于更新熟悉程度元数据。

---

# Layer 5: Future Enhancement Layer
# 第五层：未来提升层

These features should be mentioned in README or report as future work.
这些功能应该在 README 或报告中作为未来工作提及。

They do not need to be implemented in the MVP.
它们不需要在 MVP 中实现。

## 5.1 Assignment Task Decomposition
## 5.1 作业任务分解

The agent can read assignment requirements and break them into a task list.
该 agent 可以读取作业要求，并将其拆解成任务清单。

For the MVP, this can be replaced by a manually written `tasks.json`.
在 MVP 阶段，可以用手动编写的 `tasks.json` 代替。

## 5.2 Update Summary
## 5.2 更新摘要

After updating a card, the agent can generate an update summary.
更新卡片后，agent 可以生成更新摘要。

Example:
示例：

```text
Updated notes/rag.md:
- Added explanation of retrieval as grounding.
- Added relation between RAG and agent context.
- Added one review question.
```

```text
已更新 notes/rag.md：
- 增加了 retrieval 作为 grounding 的解释。
- 增加了 RAG 和 agent context 的关系。
- 增加了一道复习题。
```

## 5.3 Multi-Source Conflict Arbitration
## 5.3 多源冲突仲裁

The agent can detect and handle conflicts between personal notes, course materials, and memory.
该 agent 可以检测并处理个人笔记、课程资料和 memory 之间的冲突。

Example:
示例：

```text
Conflict detected:
- Your note says X.
- Course material says Y.
Suggested action: keep your interpretation, but add a course-material caveat.
```

```text
检测到冲突：
- 你的笔记说 X。
- 课程资料说 Y。
建议操作：保留你的理解，但加入课程资料中的限定说明。
```

This is advanced and should be future work unless the core system is already finished.
这是高级功能，除非核心系统已经完成，否则应该作为未来工作。

---

# Integration Direction: Shared Core, Client and Plugin Later
# 集成方向：共享核心，后续同时支持客户端与插件

The first implementation target should be a local command-line interface.
第一阶段的实现目标应该是本地命令行界面。

The long-term target is to support both a standalone visual client and note-software plugins.
长期目标是同时支持独立可视化客户端和笔记软件插件。

The preferred first plugin target is Obsidian.
首选的第一个插件目标是 Obsidian。

The standalone client should support Linux and Windows, similar in spirit to coding-agent clients such as Codex or Claude Code.
独立客户端应该支持 Linux 和 Windows，产品形态上可以参考 Codex 或 Claude Code 这样的 coding-agent 客户端。

The Obsidian plugin should provide a native in-vault experience.
Obsidian 插件应该提供原生 vault 内体验。

However, Obsidian should not be hard-coded into the core agent.
但是，不应该把 Obsidian 硬编码进核心 agent。

The project should separate the core IR agent from interface adapters and note software adapters.
项目应该把核心 IR agent、界面适配层和笔记软件适配层分开。

```text
User Input from CLI / Standalone Client / Obsidian Plugin
→ Interface Adapter or Local API
→ Core Agent
→ Retrieval / Memory / Queue / Planning / Note Update
→ Note Store Adapter
→ Notes
```

```text
来自 CLI / 独立客户端 / Obsidian 插件的用户输入
→ 交互接口适配层或本地 API
→ 核心 Agent
→ 检索 / Memory / 队列 / 计划 / 笔记更新
→ 笔记存储适配层
→ 笔记
```

The core modules should remain independent from any specific note software.
核心模块应该独立于任何特定笔记软件。

Stable core modules include:
稳定的核心模块包括：

```text
agent.py
retriever.py
indexer.py
memory.py
queue_manager.py
note_updater.py
backup_manager.py
review_scheduler.py
daily_planner.py
concept_graph.py
```

Software-specific modules should be replaceable.
和具体软件相关的模块应该是可替换的。

Examples:
示例：

```text
CLI interface
Standalone desktop client
Obsidian plugin interface
Logseq plugin interface
Notion API interface
Local HTTP API interface
```

```text
Markdown note store
Obsidian vault note store
Logseq note store
Notion note store
```

The standalone client and the Obsidian plugin should share the same core API and rendering schema.
独立客户端和 Obsidian 插件应该共享同一个核心 API 和渲染结构。

The standalone client can provide the full workbench: chat/task panel, source side panel, pending update queue, model settings, and buttons to open files in Obsidian.
独立客户端可以提供完整工作台：聊天/任务面板、来源侧栏、待处理更新队列、模型设置，以及在 Obsidian 中打开文件的按钮。

The Obsidian plugin can provide native commands, side panes, hover citations, and insert-answer/update-note workflows inside the vault.
Obsidian 插件可以在 vault 内提供原生命令、侧边栏、引用 hover、插入回答和更新笔记流程。

## Obsidian-Compatible Design
## Obsidian 兼容设计

The MVP should still be a CLI project, but it should be designed to be Obsidian-compatible from the beginning.
MVP 仍然应该是 CLI 项目，但从一开始就应该按照兼容 Obsidian 的方式设计。

This means:
这意味着：

- Notes should be normal Markdown files.
- 笔记应该是普通 Markdown 文件。
- Note metadata should use YAML frontmatter.
- 笔记元数据应该使用 YAML frontmatter。
- The system should preserve existing frontmatter, tags, headings, and links when updating notes.
- 系统更新笔记时应该保留已有 frontmatter、标签、标题和链接。
- Obsidian wikilinks such as `[[RAG]]` and `[[Embedding]]` should be supported or at least preserved.
- 应该支持或至少保留 Obsidian 的 wikilink，例如 `[[RAG]]` 和 `[[Embedding]]`。
- File paths should preferably be vault-relative paths.
- 文件路径最好使用相对于 vault 的路径。
- Daily plans can later be written as Obsidian daily notes.
- 每日计划以后可以写成 Obsidian daily note。
- Backups and agent memory can be stored outside the vault first, or inside hidden folders such as `.agent_backups/` and `.agent_memory/`.
- 备份和 agent memory 可以先放在 vault 外，也可以放进 `.agent_backups/` 和 `.agent_memory/` 这样的隐藏文件夹。

## Note Store Abstraction
## 笔记存储抽象

The project should introduce a note store abstraction so that future note software can be supported by changing adapters rather than rewriting the core agent.
项目应该引入笔记存储抽象，这样未来支持其他笔记软件时，只需要更换适配器，而不需要重写核心 agent。

Suggested interface:
建议接口：

```python
class NoteStore:
    def list_notes(self):
        ...

    def read_note(self, path):
        ...

    def write_note(self, path, content):
        ...

    def backup_note(self, path):
        ...

    def parse_metadata(self, content):
        ...

    def extract_links(self, content):
        ...
```

The first implementation can be `MarkdownNoteStore`.
第一个实现可以是 `MarkdownNoteStore`。

Future implementations can include:
未来可以加入：

```text
ObsidianNoteStore
LogseqNoteStore
NotionNoteStore
```

This keeps the project portable.
这能让项目保持可迁移性。

The agent should be an IR-supported personal knowledge agent, not a one-off script tied to a single note application.
该 agent 应该是一个由 IR 支持的个人知识 agent，而不是绑定某一个笔记软件的一次性脚本。

## General-Agent Orchestration Interface
## 通用型 Agent 调度接口

The study secretary agent should also be usable as a specialized sub-agent.
学习秘书 agent 也应该可以作为一个专业子 agent 被调用。

In a future system, a general-purpose agent may receive the user's high-level request, decide that the request is related to personal knowledge management or study planning, and delegate the task to this project.
在未来系统中，一个通用型 agent 可能先接收用户的高层请求，判断该请求与个人知识管理或学习计划相关，然后把任务委派给本项目。

Example future architecture:
未来架构示例：

```text
User
→ General Agent
→ Task Router
   → Study Secretary Agent
   → Coding Agent
   → Search Agent
   → Calendar Agent
→ Aggregated Answer
```

```text
用户
→ 通用型 Agent
→ 任务路由器
   → 学习秘书 Agent
   → 编程 Agent
   → 搜索 Agent
   → 日历 Agent
→ 汇总回答
```

Therefore, the project should not only expose a human CLI.
因此，本项目不应该只暴露给人类使用的 CLI。

It should also expose a structured machine-callable interface.
它也应该暴露一个结构化的、机器可调用的接口。

Suggested task format:
建议任务格式：

```json
{
  "task": "ask",
  "query": "IR 如何帮助 agent？",
  "language": "zh-en",
  "use_llm": true
}
```

Suggested response format:
建议响应格式：

```json
{
  "status": "ok",
  "answer": "...",
  "sources": [
    {
      "source_type": "note",
      "file_path": "notes/agent.md",
      "chunk_id": "chunk_001",
      "score": 0.41
    }
  ]
}
```

The first structured interface can be a Python module such as `agent_api.py`.
第一个结构化接口可以是一个 Python 模块，例如 `agent_api.py`。

The second structured interface can be a JSON command mode.
第二个结构化接口可以是 JSON 命令模式。

Example:
示例：

```bash
python main.py --json '{"task": "ask", "query": "What is RAG?"}'
```

A local HTTP API can be future work.
本地 HTTP API 可以作为未来工作。

Example future endpoints:
未来接口示例：

```text
POST /ask
POST /idea
POST /pending
POST /update/preview
POST /daily-plan
```

The goal is to make the Study Secretary Agent callable from CLI, Obsidian, a general agent, scripts, or a local service without rewriting the core logic.
目标是让学习秘书 agent 可以被 CLI、Obsidian、通用型 agent、脚本或本地服务调用，而不需要重写核心逻辑。

---

# Multi-Language Requirement
# 多语言需求

The system should support multiple languages, especially Chinese and English.
系统应该支持多语言，尤其是中文和英文。

The user may ask questions in Chinese, English, or a mixture of both.
用户可能使用中文、英文或中英混合提问。

The notes may also contain Chinese, English, or mixed-language content.
笔记也可能包含中文、英文或中英混合内容。

The default answer language should follow the user's input language.
默认回答语言应该跟随用户输入语言。

If the user asks in Chinese, the agent should answer in Chinese.
如果用户用中文提问，agent 应该用中文回答。

If the user asks in English, the agent should answer in English.
如果用户用英文提问，agent 应该用英文回答。

If the user mixes Chinese and English, the agent can answer in the dominant language while preserving important technical terms.
如果用户中英混合，agent 可以使用主要语言回答，同时保留重要技术术语。

Technical terms such as `retrieval`, `embedding`, `RAG`, `agent`, `cosine similarity`, and `frontmatter` may be preserved in English when that is clearer.
对于 `retrieval`、`embedding`、`RAG`、`agent`、`cosine similarity`、`frontmatter` 等技术词，如果英文更清楚，可以保留英文。

## Multi-Language Retrieval
## 多语言检索

The retrieval layer should be designed for bilingual notes.
检索层应该按照双语笔记设计。

For the MVP, simple keyword or TF-IDF retrieval is acceptable, but it should handle Chinese and English text reasonably.
在 MVP 阶段，可以使用简单关键词或 TF-IDF 检索，但应该尽量合理处理中英文文本。

Later, embeddings should be used to improve cross-language semantic retrieval.
之后应该使用 embedding 来提升跨语言语义检索。

The system should preserve the original language of retrieved chunks.
系统应该保留检索片段的原始语言。

The agent should not translate personal notes before storing or updating them unless the user explicitly asks for translation.
除非用户明确要求翻译，否则 agent 不应该在存储或更新个人笔记前擅自翻译。

## Multi-Language Commands
## 多语言命令

The CLI should support English commands first.
CLI 应该先支持英文命令。

Common Chinese aliases can be added after the core commands work.
核心命令可用之后，可以加入常用中文别名。

Examples:
示例：

```text
ask: What is RAG?
问: 什么是 RAG？

idea: Retrieval helps agents ground answers.
想法: retrieval 可以帮助 agent 让回答有依据。

show pending
显示待处理

daily plan
今日计划
```

This feature is important because the user may study technical material in English while writing personal understanding in Chinese.
这个功能很重要，因为用户可能用英文学习技术材料，同时用中文写个人理解。

---

# Recommended Project Structure
# 推荐项目结构

Use the following structure.
使用以下结构。

```text
adaptive-ir-study-secretary/
├── README.md
├── report.md
├── requirements.txt
├── .env.example
├── main.py
├── agent.py
├── agent_api.py
├── llm_client.py
├── prompts.py
├── note_store.py
├── indexer.py
├── retriever.py
├── memory.py
├── queue_manager.py
├── note_updater.py
├── review_scheduler.py
├── daily_planner.py
├── concept_graph.py
├── backup_manager.py
├── interfaces/
│   └── cli.py
├── adapters/
│   └── markdown_note_store.py
├── sources/
│   └── assignment.txt
├── notes/
│   ├── agent.md
│   └── rag.md
├── memory/
│   ├── pending_ideas.json
│   ├── unresolved_questions.json
│   └── review_state.json
├── index/
│   └── vector_index.pkl
├── backups/
├── logs/
└── examples/
    └── demo_script.md
```

---

# Implementation Requirements
# 实现要求

## Model Interfaces
## 模型接口

The answer model and retrieval model should be configured independently.
回答模型和检索模型应该分开配置。

At startup, the CLI should let the user choose one of these answer-model modes.
启动时，CLI 应该允许用户选择以下回答模型模式之一。

```text
online LLM API
local LLM through Ollama or another OpenAI-compatible local server
no LLM, retrieval preview only
```

```text
通过在线 API 调用 LLM
通过 Ollama 或其他 OpenAI-compatible 本地服务调用本地 LLM
不使用 LLM，仅显示检索预览
```

The user should also be able to switch, disable, or inspect the answer model during a session.
用户在使用过程中也应该能够切换、关闭或查看回答模型状态。

```text
answer setup
answer off
answer status
```

The retrieval model should be separately controllable.
检索模型也应该单独控制。

```text
local embedding through Ollama, preferably bge-m3:latest
keyword or character-gram fallback only
```

```text
通过 Ollama 调用本地 embedding，首选 bge-m3:latest
只使用关键词或字符 gram 降级检索
```

The user should also be able to switch, disable, or inspect semantic retrieval during a session.
用户在使用过程中也应该能够切换、关闭或查看语义检索状态。

```text
retrieval setup
retrieval off
retrieval status
```

Use a provider-based LLM API interface.
使用基于 provider 的 LLM API 接口。

The interface should not be hard-coded to a single model provider.
接口不应该硬编码绑定到某一个模型服务商。

The system should support OpenAI-compatible providers first, and should be designed to support other providers such as Berget AI, Claude, Gemini, DeepSeek, and future APIs through adapters.
系统应该优先支持 OpenAI-compatible provider，同时应该通过适配器支持 Berget AI、Claude、Gemini、DeepSeek 和未来其他 API。

OpenAI, Berget AI, DeepSeek, OpenRouter, Groq, Together, Fireworks, Mistral, xAI, Perplexity, SiliconFlow, Moonshot/Kimi, DashScope/Qwen, Zhipu/BigModel, LM Studio, Ollama, and vLLM can use the OpenAI-compatible adapter when their API supports chat completions.
当 API 支持 chat completions 时，OpenAI、Berget AI、DeepSeek、OpenRouter、Groq、Together、Fireworks、Mistral、xAI、Perplexity、SiliconFlow、Moonshot/Kimi、DashScope/Qwen、Zhipu/BigModel、LM Studio、Ollama 和 vLLM 可以使用 OpenAI-compatible 适配器。

Claude should use an Anthropic adapter.
Claude 应该使用 Anthropic 适配器。

Gemini should use a Google Gemini adapter.
Gemini 应该使用 Google Gemini 适配器。

The API key should be read from environment variables.
API key 应该从环境变量中读取。

Use `.env.example` to show required variables.
使用 `.env.example` 展示所需变量。

```text
LLM_PROVIDER=openai_compatible
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini

# OpenAI-compatible aliases can also be supported.
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini

# DeepSeek can use the OpenAI-compatible adapter.
# LLM_PROVIDER=deepseek
# LLM_MODEL=deepseek-chat

# Berget AI can use the OpenAI-compatible adapter.
# LLM_PROVIDER=berget
# LLM_MODEL=gemma-4-31B-it

# Other OpenAI-compatible profiles:
# openrouter, groq, together, fireworks, mistral, xai,
# perplexity, siliconflow, kimi, qwen, zhipu,
# lmstudio, ollama, vllm, custom.

# Claude / Anthropic.
# LLM_PROVIDER=anthropic
# ANTHROPIC_API_KEY=your_anthropic_key_here
# ANTHROPIC_MODEL=claude-3-5-haiku-latest

# Gemini / Google.
# LLM_PROVIDER=gemini
# GEMINI_API_KEY=your_gemini_key_here
# GEMINI_MODEL=gemini-2.0-flash

EMBEDDING_PROVIDER=ollama
EMBEDDING_BASE_URL=http://localhost:11434
EMBEDDING_MODEL=bge-m3:latest
```

The actual `.env` file should not be committed.
实际的 `.env` 文件不应该被提交。

The project may call an online API for high-quality LLM generation, but embedding-based semantic retrieval should prefer a local embedding model when available.
项目可以调用在线 API 以获得高质量 LLM 生成，但基于 embedding 的语义检索应优先使用可用的本地 embedding 模型。

However, the project should still have graceful local fallback behavior.
但是，项目仍然应该具备良好的本地降级行为。

Without an API key, the system should still support:
没有 API key 时，系统仍应该支持：

```text
CLI interaction
local keyword retrieval
source display
temporary memory
pending queue
daily plan placeholder or rule-based daily plan
safe note update workflow
```

```text
CLI 交互
本地关键词检索
来源展示
临时 memory
待处理队列
每日计划占位或规则版每日计划
安全笔记更新流程
```

With an API key, the system should support:
配置 API key 后，系统应该支持：

```text
LLM-grounded answers
answer modes
automatic review question generation
better related-note suggestions
better proposed note updates
better bilingual answer generation
```

```text
基于 LLM 的 grounded answer
回答模式
自动生成复习题
更好的相关笔记推荐
更好的笔记更新建议
更好的双语回答生成
```

## Retrieval
## 检索

Use embeddings for semantic retrieval.
使用 embedding 进行语义检索。

A simple local vector store is acceptable.
可以使用简单的本地向量存储。

For the MVP, storing vectors in a pickle file or JSON file is acceptable.
在 MVP 阶段，可以将向量存储在 pickle 文件或 JSON 文件中。

FAISS or Chroma can be used if simple enough.
如果足够简单，也可以使用 FAISS 或 Chroma。

Do not over-engineer the vector database.
不要过度设计向量数据库。

The preferred local embedding backend is Ollama with `bge-m3:latest`.
首选本地 embedding backend 是 Ollama 的 `bge-m3:latest`。

If the local embedding service is not available, the system should fall back to keyword or character-gram retrieval.
如果本地 embedding 服务不可用，系统应该回落到关键词或字符 gram 检索。

## Document Processing
## 文档处理

Support Markdown and plain text files.
支持 Markdown 和纯文本文件。

PDF support is optional.
PDF 支持是可选的。

Chunk documents into small passages.
将文档切分成小片段。

Each chunk should preserve file path, source type, chunk id, content, and embedding.
每个 chunk 应该保留文件路径、来源类型、chunk id、内容和 embedding。

## Safety
## 安全性

Never overwrite notes without user approval.
绝不能在没有用户批准的情况下覆盖笔记。

Always create a backup before writing to a note.
在写入笔记之前，总是先创建备份。

Show the proposed update before applying it.
应用更新之前，先展示建议更新。

## Interface
## 界面

A terminal interface is enough.
终端界面就足够。

Example interaction:
示例交互：

```text
User: ask: Explain how agents relate to IR.
Agent: [answers with sources]

User: idea: IR helps agents find reliable context instead of relying only on generation.
Agent: Saved to pending queue. Suggested related note: notes/agent.md.

User: show pending
Agent: Shows pending ideas.

User: update idea_001
Agent: Shows proposed update for notes/agent.md.
Agent: Do you approve this update? yes/no

User: yes
Agent: Backup created. Note updated.

User: daily plan
Agent: Shows today's review cards, pending updates, unresolved questions, and suggested study task.
```

```text
用户：ask: 解释 agents 和 IR 的关系。
Agent：[基于来源回答]

用户：idea: IR 帮助 agents 找到可靠上下文，而不是只依赖生成。
Agent：已保存到待处理队列。建议相关笔记：notes/agent.md。

用户：show pending
Agent：显示待处理想法。

用户：update idea_001
Agent：显示对 notes/agent.md 的建议更新。
Agent：你是否批准这个更新？yes/no

用户：yes
Agent：已创建备份。笔记已更新。

用户：daily plan
Agent：显示今天的复习卡片、待处理更新、未解决问题和建议学习任务。
```

---

# README Requirements
# README 要求

The README should clearly explain what the project is.
README 应该清楚解释这个项目是什么。

The README should explain why this is an IR-based agent.
README 应该解释为什么这是一个基于 IR 的 agent。

The README should explain the main features.
README 应该解释主要功能。

The README should explain the five-layer design.
README 应该解释五层设计。

The README should explain how to install the project.
README 应该解释如何安装项目。

The README should explain how to configure the API key.
README 应该解释如何配置 API key。

The README should explain how to run the project.
README 应该解释如何运行项目。

The README should include demo commands.
README 应该包含演示命令。

The README should include limitations.
README 应该包含局限性。

The README should include future work.
README 应该包含未来工作。

The README should include a short architecture diagram in text form.
README 应该包含一个简短的文本形式架构图。

```text
User
→ Agent
→ Layered Retriever
   → notes/
   → sources/
   → memory/
→ LLM
→ Answer with sources
→ Memory / Pending Queue / Note Update / Review Scheduler
```

```text
用户
→ Agent
→ 分层检索器
   → notes/
   → sources/
   → memory/
→ LLM
→ 带来源的回答
→ Memory / 待处理队列 / 笔记更新 / 复习调度器
```

---

# Report Requirements
# 报告要求

The report should be concise and academic.
报告应该简洁，并采用学术风格。

It should explain the motivation.
它应该解释研究动机。

It should explain the system design.
它应该解释系统设计。

It should explain why this is related to Information Retrieval.
它应该解释为什么该项目与信息检索相关。

It should explain the layered retrieval design.
它应该解释分层检索设计。

It should explain memory and pending queue.
它应该解释 memory 和待处理队列。

It should explain human-in-the-loop note updating.
它应该解释人在回路中的笔记更新。

It should explain review reminder and daily planning.
它应该解释复习提醒和每日计划。

It should explain demo and evaluation.
它应该解释演示和评价。

It should explain limitations and future work.
它应该解释局限性和未来工作。

It should include reflection on using AI coding tools.
它应该包含对使用 AI 编程工具的反思。

The report should emphasize that the novelty is not building a new LLM.
报告应该强调，创新点不是构建一个新的 LLM。

The report should emphasize that the novelty is building a structured IR-supported study secretary agent.
报告应该强调，创新点是构建一个结构化的、由 IR 支持的学习秘书 agent。

The report should emphasize that the system separates personal notes, course materials, and memory.
报告应该强调，系统区分个人笔记、课程资料和 memory。

The report should emphasize that the system uses user-approved updates to safely evolve personal knowledge cards.
报告应该强调，系统通过用户批准的更新机制安全地演化个人知识卡片。

---

# Minimum Demo Script
# 最小演示脚本

Prepare a demo that shows the full workflow.
准备一个展示完整流程的 demo。

The demo should start the agent.
Demo 应该展示启动 agent。

The demo should ask a question about AI agents and IR.
Demo 应该询问一个关于 AI agents 和 IR 的问题。

The demo should show that the answer uses retrieved sources.
Demo 应该显示回答使用了检索来源。

The demo should save a new idea into memory.
Demo 应该把一个新想法保存进 memory。

The demo should show the pending queue.
Demo 应该显示待处理队列。

The demo should update a note after user approval.
Demo 应该在用户批准后更新一张笔记。

The demo should show that a backup was created.
Demo 应该显示已经创建备份。

The demo should generate a review reminder.
Demo 应该生成复习提醒。

The demo should generate a daily plan.
Demo 应该生成每日计划。

This demo is enough to show the main value of the system.
这个 demo 足以展示系统的主要价值。

---

# Development Priority
# 开发优先级

Implement the basic terminal interface first.
首先实现基础终端界面。

Implement the LLM client second.
第二步实现 LLM 客户端。

Implement document loading and chunking third.
第三步实现文档加载和切分。

Implement embedding and vector index fourth.
第四步实现 embedding 和向量索引。

Implement layered retrieval fifth.
第五步实现分层检索。

Implement source-grounded answering sixth.
第六步实现基于来源的回答。

Implement temporary memory and pending queue seventh.
第七步实现临时记忆和待处理队列。

Implement human-approved note updating eighth.
第八步实现用户批准的笔记更新。

Implement backup and rollback ninth.
第九步实现备份和回滚。

Implement review reminder tenth.
第十步实现复习提醒。

Implement daily plan eleventh.
第十一步实现每日计划。

Implement unresolved question pool twelfth.
第十二步实现未解决问题池。

Implement concept dependency graph thirteenth.
第十三步实现概念依赖图。

Implement optional enhancement features last.
最后实现选做提升功能。

Do not start with advanced features before the core pipeline works.
不要在核心流程跑通之前开始做高级功能。

The first milestone should be a runnable RAG agent with source display.
第一个里程碑应该是一个可运行的、带来源显示的 RAG agent。

The second milestone should be memory plus pending queue.
第二个里程碑应该是 memory 加待处理队列。

The third milestone should be safe note updating.
第三个里程碑应该是安全笔记更新。

The fourth milestone should be review reminders and daily planning.
第四个里程碑应该是复习提醒和每日计划。

---

# Definition of Done
# 完成标准

The project is considered complete when the code runs from the terminal.
当代码可以从终端运行时，项目才算满足第一条完成标准。

The project is considered complete when the agent can answer questions using retrieved context.
当 agent 可以使用检索到的上下文回答问题时，项目才算满足第二条完成标准。

The project is considered complete when the answer displays sources.
当回答显示来源时，项目才算满足第三条完成标准。

The project is considered complete when the agent can save ideas into memory.
当 agent 可以把想法保存进 memory 时，项目才算满足第四条完成标准。

The project is considered complete when the agent can show a pending queue.
当 agent 可以显示待处理队列时，项目才算满足第五条完成标准。

The project is considered complete when the agent can propose a note update.
当 agent 可以提出笔记更新建议时，项目才算满足第六条完成标准。

The project is considered complete when the agent only updates notes after user approval.
当 agent 只在用户批准后更新笔记时，项目才算满足第七条完成标准。

The project is considered complete when the agent creates backups before note updates.
当 agent 在更新笔记前创建备份时，项目才算满足第八条完成标准。

The project is considered complete when the agent can generate review reminders.
当 agent 可以生成复习提醒时，项目才算满足第九条完成标准。

The project is considered complete when the agent can generate a daily study plan.
当 agent 可以生成每日学习计划时，项目才算满足第十条完成标准。

The project is considered complete when the README explains how to run everything.
当 README 解释清楚如何运行所有内容时，项目才算满足第十一条完成标准。

The project is considered complete when the demo video can show the full workflow.
当 demo 视频能够展示完整流程时，项目才算满足第十二条完成标准。

---

# Important Design Principle
# 重要设计原则

Keep the system simple but complete.
保持系统简单但完整。

A working small system is better than a large unfinished system.
一个能运行的小系统胜过一个做不完的大系统。

Focus on showing the core loop.
重点展示核心闭环。

```text
retrieve context
→ answer with sources
→ store user insight
→ remind later
→ update card with approval
→ schedule review
→ plan next study session
```

```text
检索上下文
→ 带来源回答
→ 存储用户理解
→ 稍后提醒
→ 经用户批准更新卡片
→ 安排复习
→ 计划下一次学习
```

This loop is the core of the project.
这个闭环是项目的核心。

# Adaptive IR Study Secretary Development Schedule
# 自适应 IR 学习秘书开发计划

This schedule uses half-day blocks.
本计划以半天为一个开发时间段。

The recommended target is to finish a course-ready version in 2 days, then use the remaining time to improve Obsidian compatibility and documentation quality.
推荐目标是在 2 天内完成课程可交付版本，再用后续时间完善 Obsidian 兼容性和文档质量。

---

## Day 1 Morning: Project Skeleton and CLI MVP
## 第 1 天上午：项目骨架与 CLI MVP

Goal:
目标：

Build a runnable local command-line project.
搭建一个可以从命令行运行的本地项目。

Tasks:
任务：

- Create the project structure.
- 创建项目结构。
- Add `main.py`, `agent.py`, `interfaces/cli.py`.
- 添加 `main.py`、`agent.py`、`interfaces/cli.py`。
- Add basic command parsing.
- 添加基础命令解析。
- Support commands such as `ask:`, `idea:`, `show pending`, `daily plan`, and `exit`.
- 支持 `ask:`、`idea:`、`show pending`、`daily plan`、`exit` 等命令。
- Create sample `notes/`, `sources/`, `memory/`, `backups/`, and `examples/` folders.
- 创建示例 `notes/`、`sources/`、`memory/`、`backups/`、`examples/` 文件夹。

Deliverable:
交付物：

- The project can start from the terminal.
- 项目可以从终端启动。
- The CLI can classify basic user input.
- CLI 可以分类基础用户输入。

---

## Day 1 Afternoon: Document Loading and Layered Retrieval
## 第 1 天下午：文档加载与分层检索

Goal:
目标：

Implement the first complete IR loop.
实现第一个完整 IR 闭环。

Tasks:
任务：

- Implement `note_store.py` and `adapters/markdown_note_store.py`.
- 实现 `note_store.py` 和 `adapters/markdown_note_store.py`。
- Implement Markdown and text loading.
- 实现 Markdown 和纯文本加载。
- Implement chunking with metadata.
- 实现带元数据的文档切分。
- Add basic bilingual text handling for Chinese, English, and mixed-language notes.
- 添加基础双语文本处理，支持中文、英文和中英混合笔记。
- Implement `indexer.py`.
- 实现 `indexer.py`。
- Implement `retriever.py`.
- 实现 `retriever.py`。
- Use a simple local retrieval fallback first, such as TF-IDF or keyword scoring.
- 先使用简单的本地检索 fallback，例如 TF-IDF 或关键词打分。
- Make the local fallback work reasonably for both English word matching and Chinese character or phrase matching.
- 让本地 fallback 对英文词匹配和中文字符/短语匹配都尽量可用。
- Add optional local embedding retrieval through Ollama `bge-m3:latest`.
- 添加通过 Ollama `bge-m3:latest` 实现的可选本地 embedding 检索。
- Preserve source type: `notes`, `sources`, and `memory`.
- 保留来源类型：`notes`、`sources`、`memory`。
- Display retrieved source paths and chunk ids.
- 显示检索到的来源路径和 chunk id。

Deliverable:
交付物：

- `ask:` can retrieve context from separate layers.
- `ask:` 可以从不同层检索上下文。
- Chinese and English questions can both retrieve local context.
- 中文和英文问题都可以检索本地上下文。
- Answers or placeholder answers display used sources.
- 回答或占位回答会显示使用的来源。

---

## Day 2 Morning: LLM Client, Memory, and Pending Queue
## 第 2 天上午：LLM 客户端、Memory 与待处理队列

Goal:
目标：

Make the agent useful for question answering and idea capture.
让 agent 可以用于问答和想法暂存。

Tasks:
任务：

- Implement `llm_client.py` with a provider-based API interface.
- 实现基于 provider 的 API 接口 `llm_client.py`。
- Support OpenAI-compatible providers first, including OpenAI and DeepSeek.
- 优先支持 OpenAI-compatible provider，包括 OpenAI 和 DeepSeek。
- Add provider profiles for Berget AI and other common OpenAI-compatible APIs.
- 添加 Berget AI 和其他常见 OpenAI-compatible API 的 provider profile。
- Add adapter entry points for Claude / Anthropic and Gemini / Google.
- 添加 Claude / Anthropic 和 Gemini / Google 的适配入口。
- Add `.env.example`.
- 添加 `.env.example`。
- Add graceful behavior when no API key is configured.
- 在未配置 API key 时提供可用的降级行为。
- Make online API usage optional for local-only features; high-quality generated answers need an online API or local LLM, while semantic retrieval can use local Ollama embeddings.
- 对本地功能而言在线 API 可选；高质量生成回答需要在线 API 或本地 LLM，而语义检索可以使用本地 Ollama embedding。
- Add answer-language behavior: answer Chinese questions in Chinese, English questions in English, and preserve key technical terms.
- 添加回答语言行为：中文问题用中文回答，英文问题用英文回答，并保留关键技术术语。
- Implement `memory.py`.
- 实现 `memory.py`。
- Implement `queue_manager.py`.
- 实现 `queue_manager.py`。
- Save `idea:` inputs into `memory/pending_ideas.json`.
- 将 `idea:` 输入保存到 `memory/pending_ideas.json`。
- Support `show pending`.
- 支持 `show pending`。
- Support pending item statuses: `pending`, `updated`, `ignored`, `postponed`.
- 支持 pending item 状态：`pending`、`updated`、`ignored`、`postponed`。

Deliverable:
交付物：

- The agent can answer with retrieved context and sources.
- agent 可以基于检索上下文和来源回答问题。
- The agent can handle basic Chinese and English input.
- agent 可以处理基础中文和英文输入。
- The agent can save and list pending ideas.
- agent 可以保存和列出待处理想法。

---

## Day 2 Afternoon: Safe Note Updating, Backup, Review, and Daily Plan
## 第 2 天下午：安全笔记更新、备份、复习与每日计划

Goal:
目标：

Complete the main study-secretary workflow.
完成主要学习秘书工作流。

Tasks:
任务：

- Implement `note_updater.py`.
- 实现 `note_updater.py`。
- Generate proposed Markdown updates from pending ideas.
- 根据待处理想法生成 Markdown 更新建议。
- Show the proposed update or diff before writing.
- 写入前展示建议更新或 diff。
- Require explicit user approval.
- 要求用户明确批准。
- Implement `backup_manager.py`.
- 实现 `backup_manager.py`。
- Create backups before note writes.
- 写入笔记前创建备份。
- Support rollback command.
- 支持 rollback 命令。
- Implement `review_scheduler.py`.
- 实现 `review_scheduler.py`。
- Implement `daily_planner.py`.
- 实现 `daily_planner.py`。
- Include due review cards, pending ideas, unresolved questions, and one suggested concept.
- 包含到期复习卡片、待处理想法、未解决问题和一个建议概念。

Deliverable:
交付物：

- The agent can safely propose and apply note updates.
- agent 可以安全地建议并应用笔记更新。
- The agent creates backups before writing.
- agent 写入前会创建备份。
- The agent can generate review reminders and a daily plan.
- agent 可以生成复习提醒和每日计划。

---

## Day 3 Morning: Obsidian-Compatible Improvements and Structured Agent API
## 第 3 天上午：Obsidian 兼容性增强与结构化 Agent API

Goal:
目标：

Make the Markdown workflow friendly to Obsidian vaults and make the agent callable by other agents or tools.
让 Markdown 工作流适合 Obsidian vault，并让该 agent 可以被其他 agent 或工具调用。

Tasks:
任务：

- Add configurable notes path or vault path.
- 添加可配置的 notes 路径或 vault 路径。
- Add `agent_api.py` as a structured Python API for machine callers.
- 添加 `agent_api.py`，作为面向机器调用方的结构化 Python API。
- Support task inputs such as `{"task": "ask", "query": "What is RAG?"}`.
- 支持 `{"task": "ask", "query": "What is RAG?"}` 这样的任务输入。
- Return structured results with `status`, `answer`, `sources`, and optional `error`.
- 返回包含 `status`、`answer`、`sources` 和可选 `error` 的结构化结果。
- Add a JSON CLI mode for scripts and future general-agent orchestration.
- 添加 JSON CLI 模式，供脚本和未来通用型 agent 调度。
- Example: `python main.py --json '{"task": "ask", "query": "IR 如何帮助 agent？"}'`
- 示例：`python main.py --json '{"task": "ask", "query": "IR 如何帮助 agent？"}'`
- Preserve YAML frontmatter during note updates.
- 更新笔记时保留 YAML frontmatter。
- Preserve Obsidian wikilinks such as `[[RAG]]`.
- 保留 Obsidian wikilink，例如 `[[RAG]]`。
- Extract tags, links, prerequisites, and related concepts.
- 抽取标签、链接、前置概念和相关概念。
- Implement `concept_graph.py`.
- 实现 `concept_graph.py`。
- Add an option to output daily plan as Obsidian-friendly Markdown.
- 添加将 daily plan 输出为 Obsidian 友好 Markdown 的选项。
- Keep mixed Chinese-English note content intact during parsing and updating.
- 在解析和更新时保持中英混合笔记内容不被破坏。
- Document how a future general-purpose agent can route study-related tasks to this agent.
- 记录未来通用型 agent 如何把学习相关任务路由给本 agent。

Deliverable:
交付物：

- The project can be pointed at an Obsidian-style Markdown folder.
- 项目可以指向一个 Obsidian 风格的 Markdown 文件夹。
- The project can be called through a structured Python or JSON interface.
- 项目可以通过结构化 Python 或 JSON 接口调用。
- Note updates do not break frontmatter or wikilinks.
- 笔记更新不会破坏 frontmatter 或 wikilink。

---

## Day 3 Afternoon: Demo Script and README
## 第 3 天下午：演示脚本与 README

Goal:
目标：

Prepare the project for demo and documentation review. The report is intentionally deferred.
准备项目演示和文档审阅。报告在本阶段有意暂缓。

Tasks:
任务：

- Write `README.md`.
- 编写 `README.md`。
- Explain the IR-based agent design.
- 解释基于 IR 的 agent 设计。
- Explain the five-layer architecture.
- 解释五层架构。
- Add install and run instructions.
- 添加安装和运行说明。
- Add demo commands.
- 添加演示命令。
- Write `examples/demo_script.md`.
- 编写 `examples/demo_script.md`。
- Mention the dual UI direction: standalone Linux/Windows client plus Obsidian plugin.
- 提到双 UI 方向：独立 Linux/Windows 客户端加 Obsidian 插件。
- Document bilingual usage examples in Chinese and English.
- 记录中英文双语使用示例。
- Explain which features require an API key and which features can run locally.
- 解释哪些功能需要 API key，哪些功能可以本地运行。

Deliverable:
交付物：

- The project has a complete demo path.
- 项目有完整演示路径。
- README and demo script are ready for review.
- README 和 demo script 可以进入审阅。
- `report.md` is deferred to a later phase.
- `report.md` 延后到之后阶段。

---

## Day 4 Morning: Testing, Cleanup, and Reliability
## 第 4 天上午：测试、整理与可靠性

Goal:
目标：

Make the project stable enough for demo recording.
让项目稳定到可以录制 demo。

Tasks:
任务：

- Run the full demo from a clean state.
- 从干净状态运行完整 demo。
- Fix command parsing edge cases.
- 修复命令解析边界情况。
- Check backup and rollback behavior.
- 检查备份与回滚行为。
- Check missing API key behavior.
- 检查缺少 API key 时的行为。
- Check empty notes or empty memory behavior.
- 检查空 notes 或空 memory 时的行为。
- Ensure generated files do not overwrite user notes without approval.
- 确保生成文件不会在未批准时覆盖用户笔记。

Deliverable:
交付物：

- The demo workflow is reliable.
- demo 流程稳定可靠。
- Main failure cases have friendly messages.
- 主要失败情况都有友好提示。

---

## Day 4 Afternoon: Optional Polish
## 第 4 天下午：可选润色

Goal:
目标：

Improve quality if the required system is already complete.
如果必做系统已经完成，则提升质量。

Tasks:
任务：

- Add evidence-strength labels.
- 添加证据强度标签。
- Add source notes, supplement notes, and conservative potential conflict warnings.
- 添加来源备注、补充备注和保守的潜在冲突提示。
- Add answer modes such as `explain`, `exam`, `note`, and `review`, enabled only when an answer model is configured.
- 添加 `explain`、`exam`、`note`、`review` 等回答模式，但只在配置回答模型后启用。
- Keep note-card quality check as a later optional item.
- 将笔记卡片质量检查保留为后续可选项。
- Add automatic review question generation, enabled only when an answer model is configured.
- 添加自动复习题生成，但只在配置回答模型后启用。
- Improve README examples and report wording.
- 改进 README 示例和报告措辞。

Deliverable:
交付物：

- Optional features are added only if they do not risk the core demo.
- 只有在不影响核心 demo 的前提下才加入选做功能。

---

## Minimum Submission Target
## 最低提交目标

The project should at least finish Day 1 and Day 2.
项目至少应该完成第 1 天和第 2 天内容。

This gives a complete course-ready MVP:
这会形成一个课程可交付的完整 MVP：

- Runnable CLI.
- 可运行 CLI。
- Basic Chinese-English support.
- 基础中英文支持。
- Layered retrieval.
- 分层检索。
- Source display.
- 来源展示。
- Memory and pending queue.
- Memory 与待处理队列。
- Human-approved note update.
- 用户批准的笔记更新。
- Backup before writing.
- 写入前备份。
- Review reminder.
- 复习提醒。
- Daily plan.
- 每日计划。

## Recommended Final Target
## 推荐最终目标

The ideal target is to finish Day 1 through Day 3.
理想目标是完成第 1 天到第 3 天内容。

This gives both a course-ready project and a clear path toward a standalone visual client plus Obsidian plugin integration.
这样既能得到课程可交付项目，也能清楚展示未来开发独立可视化客户端和 Obsidian 插件的路径。

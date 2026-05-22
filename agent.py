from __future__ import annotations

from dataclasses import dataclass

from agent_skills import SkillContext, build_skill_registry, describe_skills, parse_cli_skill
from agent_skills.registry import run_invocation, run_skill
from backup_manager import BackupManager
from config import AppConfig
from concept_graph import ConceptGraph
from daily_planner import DailyPlanner
from embedding_client import EmbeddingClient, EmbeddingConfig
from llm_client import LLMClient
from memory import MemoryStore
from note_updater import NoteUpdater
from queue_manager import PendingQueue
from retriever import LayeredRetriever
from review_scheduler import ReviewScheduler


@dataclass
class AgentResponse:
    text: str
    should_exit: bool = False


class StudySecretaryAgent:
    """Composition root and dispatcher; task behavior lives in agent_skills."""

    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or AppConfig.load()
        self.memory = MemoryStore(self.config.memory_path)
        self.pending_queue = PendingQueue(self.memory)
        self.retriever = self._build_retriever(self.config.retrieval_mode)
        self.review_scheduler = ReviewScheduler(self.config.notes_paths[0])
        self.daily_planner = DailyPlanner(self.memory, self.review_scheduler)
        self.llm = LLMClient()
        self.note_updater = NoteUpdater(BackupManager(self.config.backups_path))
        self.concept_graph = ConceptGraph(self.config.notes_paths[0])
        self.skills = build_skill_registry()

    @property
    def skill_context(self) -> SkillContext:
        return SkillContext(
            config=self.config,
            memory=self.memory,
            pending_queue=self.pending_queue,
            retriever=self.retriever,
            review_scheduler=self.review_scheduler,
            daily_planner=self.daily_planner,
            llm=self.llm,
            note_updater=self.note_updater,
            concept_graph=self.concept_graph,
        )

    def handle(self, user_input: str) -> AgentResponse:
        command = user_input.strip()
        if not command:
            return AgentResponse("Please enter a command.")

        lowered = command.lower()
        if lowered in {"exit", "quit", ":q"}:
            return AgentResponse("Goodbye.", should_exit=True)
        if lowered in {"back", "b", "cancel"}:
            return AgentResponse(
                "You are already at the main prompt. Use `help`, `answer setup`, "
                "`retrieval setup`, or `exit`."
            )
        if lowered in {"help", "?"}:
            return AgentResponse(self.help_text())
        if lowered in {"skills", "show skills"}:
            return AgentResponse(describe_skills(self.skills))
        if lowered in {"llm status", "answer status"}:
            return AgentResponse(self.llm.status())
        if lowered == "retrieval status":
            return AgentResponse(self.retrieval_status())
        if lowered in {
            "api setup",
            "api off",
            "answer setup",
            "answer off",
            "retrieval setup",
            "retrieval off",
        }:
            return AgentResponse("This command is handled by the CLI runtime.")

        try:
            invocation = parse_cli_skill(command)
            if invocation:
                result = run_invocation(self.skill_context, self.skills, invocation)
                return AgentResponse(result.text)
        except (PermissionError, ValueError) as exc:
            return AgentResponse(str(exc))

        return AgentResponse(
            "I did not recognize that command. Type `help` to see available commands."
        )

    def run_skill(self, name: str, args: dict | None = None):
        return run_skill(self.skill_context, self.skills, name, args or {})

    def configure_retrieval(
        self,
        retrieval_mode: str,
        embedding_model: str | None = None,
        embedding_base_url: str | None = None,
    ) -> str:
        self.config.retrieval_mode = retrieval_mode
        if embedding_model:
            self.config.embedding_model = embedding_model
        if embedding_base_url:
            self.config.embedding_base_url = embedding_base_url

        self.retriever = self._build_retriever(retrieval_mode)
        count = self.retriever.build_index()
        warning = self.retriever.indexer.last_warning
        if warning:
            return f"Retrieval mode set to {retrieval_mode}. Indexed {count} chunks. Warning: {warning}"
        return f"Retrieval mode set to {retrieval_mode}. Indexed {count} chunks."

    def retrieval_status(self) -> str:
        model = self.config.embedding_model if self.config.retrieval_mode == "local_embedding" else "none"
        return (
            f"retrieval_mode={self.config.retrieval_mode}, "
            f"embedding_provider={self.config.embedding_provider}, "
            f"embedding_model={model}, "
            f"embedding_base_url={self.config.embedding_base_url}"
        )

    def _build_retriever(self, retrieval_mode: str) -> LayeredRetriever:
        embedding_client = None
        if retrieval_mode == "local_embedding":
            embedding_client = EmbeddingClient(
                EmbeddingConfig(
                    provider=self.config.embedding_provider,
                    model=self.config.embedding_model,
                    base_url=self.config.embedding_base_url,
                    max_chars=self.config.embedding_max_chars,
                )
            )
        return LayeredRetriever(
            layers=self.config.layers(),
            index_path=self.config.index_path,
            retrieval_mode=retrieval_mode,
            embedding_client=embedding_client,
        )

    def help_text(self) -> str:
        lines = [
            "Available commands:",
            "- api setup",
            "- api off",
            "- answer setup",
            "- answer off",
            "- answer status",
            "- retrieval setup",
            "- retrieval off",
            "- retrieval status",
            "- skills",
            "- skill <name> [text]",
            "- ask: <question>",
            "- run: <read-only shell command>",
            "- !<read-only shell command>",
        ]
        if self.llm.is_configured:
            lines.extend(
                [
                    "- mode explain: <question>",
                    "- mode exam: <question>",
                    "- mode note: <question>",
                    "- mode review: <topic>",
                    "- mode debug: <problem>",
                    "- generate questions <note_path_or_concept>",
                ]
            )
        else:
            lines.extend(
                [
                    "- mode explain/exam/note/review/debug: requires answer model",
                    "- generate questions <note_path_or_concept>: requires answer model",
                ]
            )
        lines.extend(
            [
                "- idea: <temporary idea>",
                "- unresolved: <question you have not fully understood>",
                "- show pending",
                "- show all pending",
                "- preview update <idea_id>",
                "- update <idea_id>",
                "- mark updated <idea_id>",
                "- ignore <idea_id>",
                "- postpone <idea_id>",
                "- rollback <note_path>",
                "- daily plan",
                "- show reviews",
                "- concept <name>",
                "- reindex",
                "- llm status",
                "- help",
                "- exit",
            ]
        )
        return "\n".join(lines)

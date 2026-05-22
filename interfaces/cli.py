from __future__ import annotations

import getpass
import subprocess
import sys

from agent import StudySecretaryAgent
from llm_client import OPENAI_COMPATIBLE_PROVIDER_DEFAULTS


PROVIDER_CHOICES = [
    "berget",
    "openai",
    "deepseek",
    "openrouter",
    "groq",
    "together",
    "fireworks",
    "mistral",
    "xai",
    "perplexity",
    "siliconflow",
    "kimi",
    "qwen",
    "zhipu",
    "anthropic",
    "gemini",
    "ollama",
    "lmstudio",
    "vllm",
    "custom",
]

CONTROL_HINT = "Type `back`/`cancel` to return, or `exit`/`quit` to quit."


class BackRequested(Exception):
    pass


class ExitRequested(Exception):
    pass


def run_cli(agent: StudySecretaryAgent) -> None:
    print("Adaptive IR Study Secretary")
    try:
        configure_answer_model_interactively(agent)
        configure_retrieval_interactively(agent)
    except ExitRequested:
        print("\nGoodbye.")
        return
    print("Use `ask: <question>` to answer with retrieved context.")
    print("Use `answer setup/off/status` to change the answer model during the session.")
    print("Use `retrieval setup/off/status` to change semantic retrieval during the session.")
    print("Type `help` for commands, `exit` to quit.")

    while True:
        try:
            user_input = input("\nUser: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return

        lowered = user_input.strip().lower()
        if lowered in {"api setup", "answer setup"}:
            try:
                configure_answer_model_interactively(agent, ask_connect=False)
            except ExitRequested:
                print("\nGoodbye.")
                return
            continue
        if lowered in {"api off", "answer off"}:
            agent.llm.disable_runtime_api()
            print(f"\nAgent: Answer model disabled. {agent.llm.status()}")
            continue
        if lowered in {"answer status", "llm status"}:
            print(f"\nAgent: {agent.llm.status()}")
            continue
        if lowered == "retrieval setup":
            try:
                configure_retrieval_interactively(agent, ask_connect=False)
            except ExitRequested:
                print("\nGoodbye.")
                return
            continue
        if lowered == "retrieval off":
            print(f"\nAgent: {agent.configure_retrieval('keyword')}")
            continue
        if lowered == "retrieval status":
            print(f"\nAgent: {agent.retrieval_status()}")
            continue
        if lowered.startswith("update "):
            try:
                handle_update_command(agent, user_input)
            except ExitRequested:
                print("\nGoodbye.")
                return
            continue
        if lowered.startswith("rollback "):
            note_path = user_input.strip().split(maxsplit=1)[1]
            try:
                confirm = prompt_text(f"Rollback {note_path} to latest backup? [y/N]: ").strip().lower()
            except BackRequested:
                print("\nAgent: Rollback cancelled.")
                continue
            except ExitRequested:
                print("\nGoodbye.")
                return
            if confirm in {"y", "yes"}:
                result = agent.run_skill(
                    "rollback_note",
                    {"note_path": note_path, "approved": True},
                )
                print(f"\nAgent: {result.text}")
            else:
                print("\nAgent: Rollback cancelled.")
            continue

        if should_show_thinking_status(user_input, agent):
            print("\nAgent: Thinking... press Ctrl+C to stop this generation.")
        try:
            response = agent.handle(user_input)
        except KeyboardInterrupt:
            print("\nAgent: Generation stopped. The session is still running.")
            continue
        print(f"\nAgent: {response.text}")
        if response.should_exit:
            return


def configure_answer_model_interactively(agent: StudySecretaryAgent, ask_connect: bool = True) -> None:
    while True:
        print("Answer model setup:")
        print("1. Online LLM API")
        print("2. Local LLM via Ollama")
        print("3. No LLM, retrieval preview only")
        print(CONTROL_HINT)
        default = "3" if ask_connect else "1"
        try:
            choice = prompt_text(f"Choose answer model [{default}]: ").strip().lower()
        except BackRequested:
            if ask_connect:
                agent.llm.disable_runtime_api()
                print("Answer setup skipped. Using retrieval preview mode.")
                print(f"Answer status: {agent.llm.status()}")
            else:
                print("Answer setup cancelled.")
            return
        choice = choice or default
        if choice in {"3", "none", "no", "n"}:
            agent.llm.disable_runtime_api()
            print("Answer model disabled. Using retrieval preview mode.")
            print(f"Answer status: {agent.llm.status()}")
            return
        if choice in {"2", "local", "ollama"}:
            try:
                configure_local_llm(agent)
                return
            except BackRequested:
                continue
        try:
            configure_online_llm(agent)
            return
        except BackRequested:
            continue


def configure_online_llm(agent: StudySecretaryAgent) -> None:
    provider = choose_provider()
    default_model = default_model_for(provider)
    default_base_url = default_base_url_for(provider)
    model_prompt = f"Model [{default_model}]: " if default_model else "Model: "
    model = prompt_text(model_prompt).strip() or default_model

    base_url = ""
    if provider == "custom":
        raw_base_url = prompt_text("Base URL, for example https://api.example.com/v1: ").strip()
        base_url = normalize_base_url(raw_base_url, "")
    elif default_base_url:
        override = prompt_text(f"Base URL [{default_base_url}] (press Enter to keep): ").strip()
        base_url = normalize_base_url(override, default_base_url)

    api_key = read_api_key().strip()
    if not api_key:
        agent.llm.disable_runtime_api()
        print("No API key entered. Using local fallback mode.")
        print(f"LLM status: {agent.llm.status()}")
        return

    agent.llm.configure_runtime(
        provider=provider,
        api_key=api_key,
        model=model,
        base_url=base_url,
    )
    print("Online LLM configured for this session only. The key was not saved.")
    print(f"Answer status: {agent.llm.status()}")
    print("Now use `ask: <question>` to call the online model with retrieved context.")


def configure_local_llm(agent: StudySecretaryAgent) -> None:
    default_model = "llama3.1"
    default_base_url = "http://localhost:11434/v1"
    model = choose_ollama_model(default_model, "LLM")
    base_url = choose_ollama_base_url(default_base_url, "OpenAI-compatible")
    agent.llm.configure_local_ollama(
        model=model,
        base_url=base_url,
    )
    print("Local LLM configured for this session.")
    print(f"Answer status: {agent.llm.status()}")
    print("Now use `ask: <question>` to call the local model with retrieved context.")


def configure_retrieval_interactively(agent: StudySecretaryAgent, ask_connect: bool = True) -> None:
    while True:
        print("Retrieval model setup:")
        print("1. Local embedding via Ollama")
        print("2. Keyword fallback only")
        print(CONTROL_HINT)
        default = "1"
        try:
            choice = prompt_text(f"Choose retrieval mode [{default}]: ").strip().lower() or default
        except BackRequested:
            if ask_connect:
                print("Retrieval setup skipped. Using current retrieval configuration.")
            else:
                print("Retrieval setup cancelled.")
            return
        if choice in {"2", "keyword", "off", "no", "n"}:
            print(f"Agent: {agent.configure_retrieval('keyword')}")
            return

        default_model = agent.config.embedding_model or "bge-m3:latest"
        try:
            model = choose_ollama_model(default_model, "embedding")
            base_url = choose_ollama_base_url(agent.config.embedding_base_url, "embedding")
        except BackRequested:
            continue
        print(
            "Building embedding index. If Ollama is unavailable, keyword fallback remains available."
        )
        print(
            f"Agent: {agent.configure_retrieval('local_embedding', model, base_url)}"
        )
        return


def normalize_base_url(raw_value: str, default: str) -> str:
    value = raw_value.strip()
    if value in {"", "?", "help"}:
        return default
    if value.startswith(("http://", "https://")):
        return value
    print(f"Unrecognized base URL `{value}`. Using default: {default}")
    return default


def choose_ollama_model(default_model: str, purpose: str) -> str:
    label = purpose.upper() if purpose.lower() == "llm" else purpose.title()
    models = order_ollama_models(list_ollama_models(), purpose)
    if models:
        print(f"Installed Ollama models for {purpose}:")
        for index, model_name in enumerate(models, start=1):
            marker = " (default)" if model_name == default_model else ""
            print(f"{index}. {model_name}{marker}")
        print("Type a number, a model name, or press Enter to use the default.")
        print(CONTROL_HINT)
        raw = prompt_text(f"{label} model [{default_model}]: ").strip()
        if not raw:
            return default_model
        if raw.isdigit():
            index = int(raw)
            if 1 <= index <= len(models):
                return models[index - 1]
            print(f"Model number `{raw}` is out of range. Using default: {default_model}")
            return default_model
        return raw

    print("Could not read installed Ollama models with `ollama list`.")
    print("You can still type a model name manually.")
    print(CONTROL_HINT)
    raw = prompt_text(f"{label} model [{default_model}]: ").strip()
    if raw.isdigit():
        print(f"No numbered model list is available. Using default: {default_model}")
        return default_model
    return raw or default_model


def list_ollama_models() -> list[str]:
    try:
        result = subprocess.run(
            ["ollama", "list"],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.SubprocessError):
        return []

    if result.returncode != 0:
        return []

    models: list[str] = []
    for line in result.stdout.splitlines()[1:]:
        parts = line.split()
        if parts:
            models.append(parts[0])
    return models


def order_ollama_models(models: list[str], purpose: str) -> list[str]:
    if purpose.lower() == "embedding":
        return sorted(models, key=lambda name: (not looks_like_embedding_model(name), name))
    if purpose.lower() == "llm":
        return sorted(models, key=lambda name: (looks_like_embedding_model(name), name))
    return models


def looks_like_embedding_model(model_name: str) -> bool:
    lowered = model_name.lower()
    hints = ("embed", "embedding", "bge", "e5", "mxbai", "nomic", "snowflake")
    return any(hint in lowered for hint in hints)


def choose_ollama_base_url(default_base_url: str, label: str) -> str:
    choice = prompt_text(f"Use default local Ollama {label} URL ({default_base_url})? [Y/n]: ").strip().lower()
    if choice in {"", "y", "yes"}:
        return default_base_url
    raw_value = prompt_text(f"Custom Ollama {label} base URL [{default_base_url}]: ").strip()
    return normalize_base_url(raw_value, default_base_url)


def choose_provider() -> str:
    print("Online provider options:")
    for index, provider in enumerate(PROVIDER_CHOICES, start=1):
        print(f"{index}. {provider}")

    print(CONTROL_HINT)
    raw = prompt_text("Choose provider [1=berget]: ").strip()
    if not raw:
        return "berget"
    if raw.isdigit():
        index = int(raw)
        if 1 <= index <= len(PROVIDER_CHOICES):
            return PROVIDER_CHOICES[index - 1]
    return raw.lower()


def default_model_for(provider: str) -> str:
    if provider in OPENAI_COMPATIBLE_PROVIDER_DEFAULTS:
        return OPENAI_COMPATIBLE_PROVIDER_DEFAULTS[provider][1]
    if provider in {"anthropic", "claude"}:
        return "claude-3-5-haiku-latest"
    if provider in {"gemini", "google"}:
        return "gemini-2.0-flash"
    return ""


def default_base_url_for(provider: str) -> str:
    if provider in OPENAI_COMPATIBLE_PROVIDER_DEFAULTS:
        return OPENAI_COMPATIBLE_PROVIDER_DEFAULTS[provider][0]
    if provider in {"anthropic", "claude"}:
        return "https://api.anthropic.com"
    if provider in {"gemini", "google"}:
        return "https://generativelanguage.googleapis.com/v1beta"
    return ""


def read_api_key() -> str:
    return prompt_secret("API key (hidden, back/cancel supported): ")


def handle_update_command(agent: StudySecretaryAgent, user_input: str) -> None:
    parts = user_input.strip().split(maxsplit=1)
    if len(parts) < 2:
        print("\nAgent: Please provide an idea id, for example `update idea_001`.")
        return
    item_id = parts[1].strip()
    preview = agent.run_skill("preview_note_update", {"id": item_id})
    print(f"\nAgent: {preview.text}")
    try:
        confirm = prompt_text("Apply this update? [y/N]: ").strip().lower()
    except BackRequested:
        print("\nAgent: Update cancelled. No files were changed.")
        return
    except ExitRequested:
        raise
    if confirm in {"y", "yes"}:
        result = agent.run_skill(
            "apply_note_update",
            {"id": item_id, "approved": True},
        )
        print(f"\nAgent: {result.text}")
    else:
        print("\nAgent: Update cancelled. No files were changed.")


def should_show_thinking_status(user_input: str, agent: StudySecretaryAgent) -> bool:
    if not agent.llm.is_configured:
        return False
    lowered = user_input.strip().lower()
    return (
        lowered.startswith("ask:")
        or lowered.startswith("mode ")
        or lowered.startswith("generate questions ")
        or lowered.startswith("review questions ")
        or lowered.startswith("skill retrieve_answer")
        or lowered.startswith("skill generate_review_questions")
    )


def prompt_text(prompt: str) -> str:
    try:
        value = input(prompt)
    except KeyboardInterrupt as exc:
        print()
        raise BackRequested() from exc
    except EOFError as exc:
        raise ExitRequested() from exc
    check_control_command(value)
    return value


def prompt_secret(prompt: str) -> str:
    try:
        if sys.stdin.isatty() and sys.stdout.isatty():
            value = getpass.getpass(prompt)
        else:
            value = input("API key: ")
    except KeyboardInterrupt as exc:
        print()
        raise BackRequested() from exc
    except EOFError as exc:
        raise ExitRequested() from exc
    check_control_command(value)
    return value


def check_control_command(value: str) -> None:
    lowered = value.strip().lower()
    if lowered in {"back", "b", "cancel"}:
        raise BackRequested()
    if lowered in {"exit", "quit", ":q"}:
        raise ExitRequested()

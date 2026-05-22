from __future__ import annotations

import shlex
import subprocess
from pathlib import Path
from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec, require_text


READ_ONLY_COMMANDS = {
    "cat",
    "du",
    "file",
    "find",
    "git",
    "head",
    "ls",
    "pwd",
    "rg",
    "sed",
    "tail",
    "tree",
    "wc",
}

READ_ONLY_GIT_SUBCOMMANDS = {
    "branch",
    "diff",
    "log",
    "show",
    "status",
}

FORBIDDEN_SHELL_CHARS = set("|&;<>`$")


class RunShellCommandSkill:
    spec = SkillSpec(
        name="run_shell_command",
        description="Run a restricted read-only shell command in the project workspace.",
        input_fields=["command"],
        output="Command output or a safety explanation.",
        source="local command runner",
        requires_approval=False,
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        command = require_text(args, "command")
        argv = parse_safe_command(command)
        workspace = Path.cwd()

        completed = subprocess.run(
            argv,
            cwd=workspace,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )
        output = format_command_output(argv, completed.returncode, completed.stdout, completed.stderr)
        return SkillResult(output, data={"command": argv, "returncode": completed.returncode})


def parse_safe_command(command: str) -> list[str]:
    if any(char in command for char in FORBIDDEN_SHELL_CHARS):
        raise PermissionError(
            "Shell operators are disabled in the desktop command skill. "
            "Run one simple read-only command at a time."
        )

    try:
        argv = shlex.split(command)
    except ValueError as exc:
        raise ValueError(f"Could not parse command: {exc}") from exc

    if not argv:
        raise ValueError("Missing command.")

    program = argv[0]
    if program not in READ_ONLY_COMMANDS:
        allowed = ", ".join(sorted(READ_ONLY_COMMANDS))
        raise PermissionError(f"`{program}` is not allowed. Read-only commands: {allowed}")

    if program == "git":
        validate_git_command(argv)

    validate_project_local_args(argv)
    return argv


def validate_git_command(argv: list[str]) -> None:
    if len(argv) < 2:
        raise PermissionError("Only read-only git subcommands are allowed.")
    subcommand = argv[1]
    if subcommand not in READ_ONLY_GIT_SUBCOMMANDS:
        allowed = ", ".join(sorted(READ_ONLY_GIT_SUBCOMMANDS))
        raise PermissionError(f"`git {subcommand}` is not allowed. Read-only git commands: {allowed}")


def validate_project_local_args(argv: list[str]) -> None:
    for arg in argv[1:]:
        if arg.startswith("-"):
            continue
        candidate = Path(arg)
        if candidate.is_absolute() or ".." in candidate.parts:
            raise PermissionError("Command paths must stay inside the project workspace.")


def format_command_output(
    argv: list[str],
    returncode: int,
    stdout: str,
    stderr: str,
    limit: int = 12000,
) -> str:
    text = stdout.strip()
    error = stderr.strip()
    sections = [f"$ {' '.join(shlex.quote(part) for part in argv)}", f"exit code: {returncode}"]
    if text:
        sections.append(text)
    if error:
        sections.append(f"stderr:\n{error}")
    output = "\n\n".join(sections)
    if len(output) > limit:
        return output[:limit].rstrip() + "\n\n[output truncated]"
    return output

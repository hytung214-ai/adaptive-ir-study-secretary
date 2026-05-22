# Submission Checklist

Use this checklist before recording the demo or submitting the project.

## Code

- `python -m compileall .` passes.
- `python main.py` starts the CLI.
- `python main.py --json '{"task": "ask", "query": "IR 如何帮助 agent？"}'` returns JSON.
- No real API keys are stored in `.env.example`, README, or demo files.
- `memory/pending_ideas.json` is clean unless the demo intentionally needs sample data.
- `memory/unresolved_questions.json` is clean unless the demo intentionally needs sample data.

## Demo

- The demo shows layered retrieval and source display.
- The demo shows the skill list or a direct skill call.
- The demo saves an idea into memory.
- The demo shows the pending queue.
- The demo previews a note update before writing.
- The demo asks for approval before writing.
- The demo creates a backup before writing.
- The demo shows rollback.
- The demo shows daily plan.
- The demo shows review reminders.
- The demo shows concept graph metadata.
- The demo shows structured JSON API mode.

## Documentation

- README explains what the project is.
- README explains why the system is IR-based.
- README includes architecture.
- README includes install and run instructions.
- README includes API configuration.
- README includes demo commands.
- README includes limitations and future work.
- `examples/demo_script.md` has a complete demo path.
- `docs/obsidian_integration_notes.md` explains future Obsidian UI behavior.

## Report Placeholder

The report is intentionally not written yet in this phase.

When writing the report later, cover:

- Motivation.
- System design.
- IR relevance.
- Layered retrieval.
- Memory and pending queue.
- Human-in-the-loop note updating.
- Review reminders and daily planning.
- Demo and evaluation.
- Limitations and future work.
- Reflection on AI coding tools.

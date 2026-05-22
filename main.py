import argparse
import json
import sys

from agent_api import run_task
from agent import StudySecretaryAgent
from interfaces.cli import run_cli


def main() -> None:
    parser = argparse.ArgumentParser(description="Adaptive IR Study Secretary")
    parser.add_argument("--json", help="Run one structured JSON task and exit.")
    args = parser.parse_args()

    if args.json:
        payload = json.loads(args.json)
        result = run_task(payload)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if not sys.stdin.isatty() and len(sys.argv) == 1:
        # Keep normal piped demo behavior unchanged; the CLI still reads stdin.
        pass

    agent = StudySecretaryAgent()
    run_cli(agent)


if __name__ == "__main__":
    main()

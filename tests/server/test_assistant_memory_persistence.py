from __future__ import annotations

import subprocess
import sys

_MEMORY_ACTION = """
import sys
from pathlib import Path
from ultron.server import assistant_tools, ultron_safety

ultron_safety.DB_PATH = Path(sys.argv[1])
action, fact = sys.argv[2:]
if action == "remember":
    result = assistant_tools.run("remember", {"fact": fact}, f"remember {fact}")
    print(result == f"Remembered: {fact}")
elif action == "recall":
    result = assistant_tools.run("recall", {}, "what do you remember?")
    print(fact in result["remembered"])
else:
    result = assistant_tools.run("forget", {"fact": fact}, f"forget {fact}")
    print(result == "Forgot 1 thing(s).")
"""


def test_assistant_memory_survives_three_process_restarts(tmp_path):
    database = tmp_path / "ultron.db"

    def run_action(action: str, fact: str) -> bool:
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                _MEMORY_ACTION,
                str(database),
                action,
                fact,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() == "True"

    for cycle in range(3):
        fact = f"JARVIS isolated memory restart check {cycle}"
        assert run_action("remember", fact)
        assert run_action("recall", fact)
        assert run_action("forget", fact)
        assert not run_action("recall", fact)

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def memory_file(tmp_path: Path) -> Path:
    p = tmp_path / "MEMORY.md"
    p.write_text("## Knowledge\n\n- User prefers dark mode\n")
    return p


def test_memory_read(memory_file: Path):
    from ultron.tools.memory_manage import MemoryManageTool

    tool = MemoryManageTool(memory_path=memory_file)
    result = tool.execute(action="read")
    assert "dark mode" in result.content


def test_memory_add(memory_file: Path):
    from ultron.tools.memory_manage import MemoryManageTool

    tool = MemoryManageTool(memory_path=memory_file)
    result = tool.execute(action="add", entry="User works at Acme Corp")
    assert result.success
    assert "Acme Corp" in memory_file.read_text()


def test_memory_remove(memory_file: Path):
    from ultron.tools.memory_manage import MemoryManageTool

    tool = MemoryManageTool(memory_path=memory_file)
    tool.execute(action="add", entry="temporary fact")
    result = tool.execute(action="remove", entry="temporary fact")
    assert result.success
    assert "temporary fact" not in memory_file.read_text()


def test_memory_create_if_missing(tmp_path: Path):
    from ultron.tools.memory_manage import MemoryManageTool

    path = tmp_path / "MEMORY.md"
    tool = MemoryManageTool(memory_path=path)
    result = tool.execute(action="add", entry="new fact")
    assert result.success
    assert path.exists()
    assert "new fact" in path.read_text()


def test_memory_lifecycle_survives_process_restarts(tmp_path: Path):
    path = tmp_path / "MEMORY.md"
    path.write_text("## Knowledge\n\n- unrelated retained fact\n")
    script = """
import sys
from ultron.tools.memory_manage import MemoryManageTool

tool = MemoryManageTool(memory_path=sys.argv[1])
action, fact = sys.argv[2:]
if action == "read":
    print(str(fact in tool.execute(action="read").content))
else:
    print(str(tool.execute(action=action, entry=fact).success))
"""

    def run_process(action: str, fact: str) -> str:
        result = subprocess.run(
            [sys.executable, "-c", script, str(path), action, fact],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    for cycle in range(3):
        fact = f"Temporary restart check {cycle}: likes green tea"
        assert run_process("add", fact) == "True"
        assert run_process("read", fact) == "True"
        assert run_process("remove", fact) == "True"
        assert run_process("read", fact) == "False"

    assert "unrelated retained fact" in path.read_text()

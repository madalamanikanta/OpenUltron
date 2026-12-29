"""Ultron opens apps on a Mac too: ``os.startfile`` exists on Windows only, so
"open Chrome" used to fail there with ``module 'os' has no attribute 'startfile'``."""

import os

import pytest

from ultron.server import assistant_tools, pc_control


def _mac(monkeypatch, tmp_path, *apps):
    """Pretend to be a Mac with *apps* installed. Returns what was asked to open."""
    for name in apps:
        (tmp_path / f"{name}.app").mkdir()
    monkeypatch.setattr(pc_control, "_MAC", True)
    monkeypatch.setattr(pc_control, "_app_dirs", lambda: [tmp_path])
    monkeypatch.setattr(pc_control, "_running", lambda app: None)
    opened = []
    monkeypatch.setattr(pc_control, "open_path", opened.append)
    monkeypatch.setattr(
        pc_control, "_match_processes", lambda app: [object()] if opened else []
    )
    return opened


def test_mac_opens_installed_apps_without_startfile(monkeypatch, tmp_path):
    opened = _mac(monkeypatch, tmp_path, "Google Chrome", "Microsoft Edge", "Spotify")

    chrome = pc_control.run("open_app", {"name": "Chrome"}, "open chrome")
    spotify = pc_control.run("open_app", {"name": "Spotify"}, "open spotify")

    assert (chrome, spotify) == ("Opened Google Chrome.", "Opened Spotify.")
    assert opened == [
        str(tmp_path / "Google Chrome.app"),
        str(tmp_path / "Spotify.app"),
    ]


def test_mac_prefers_whole_words_then_the_shortest_name(monkeypatch, tmp_path):
    # "Codex" must not open CodexBar because the folder happened to list it first.
    _mac(
        monkeypatch,
        tmp_path,
        "CodexBar",
        "Codex",
        "Visual Studio",
        "Visual Studio Code",
    )

    assert (
        pc_control.run("open_app", {"name": "Codex"}, "open codex") == "Opened Codex."
    )
    assert (
        pc_control.run("open_app", {"name": "Code"}, "open code")
        == "Opened Visual Studio Code."
    )


def test_mac_names_an_app_the_model_heard_from_the_alias_list_too(
    monkeypatch, tmp_path
):
    # "the Edge browser" is in _ALIASES with a Windows target (msedge); on a Mac the
    # installed app has to answer for it.
    opened = _mac(monkeypatch, tmp_path, "Microsoft Edge")

    assert (
        pc_control.run(
            "open_app", {"name": "the Edge browser"}, "open the edge browser"
        )
        == "Opened Microsoft Edge."
    )
    assert opened == [str(tmp_path / "Microsoft Edge.app")]


def test_mac_unknown_app_is_not_reported_as_opened(monkeypatch, tmp_path):
    opened = _mac(monkeypatch, tmp_path)

    out = pc_control.run("open_app", {"name": "Zork"}, "open zork")

    assert (
        out.startswith("I couldn't find an app called Zork") and "Start Menu" not in out
    )
    assert opened == []


def test_windows_open_app_reports_failure_when_no_window_appears(monkeypatch):
    opened = []
    monkeypatch.setattr(pc_control, "_MAC", False)
    monkeypatch.setattr(pc_control, "_running", lambda _app: None)
    monkeypatch.setattr(pc_control, "open_path", opened.append)
    monkeypatch.setattr(pc_control, "_wait_for_app", lambda _app: False)

    result = pc_control.run("open_app", {"name": "Notepad"}, "open notepad")

    assert opened == ["notepad"]
    assert result == "I couldn't verify that Notepad opened."


def test_windows_open_app_reports_success_only_after_window_is_found(monkeypatch):
    opened = []
    monkeypatch.setattr(pc_control, "_MAC", False)
    monkeypatch.setattr(pc_control, "_running", lambda _app: None)
    monkeypatch.setattr(pc_control, "open_path", opened.append)
    monkeypatch.setattr(pc_control, "_wait_for_app", lambda _app: True)

    result = pc_control.run("open_app", {"name": "Notepad"}, "open notepad")

    assert opened == ["notepad"]
    assert result == "Opened Notepad."


def test_close_app_reports_success_only_after_process_exits(monkeypatch):
    class Process:
        info = {"name": "notepad.exe"}
        terminated = False

        def terminate(self):
            self.terminated = True

    process = Process()
    monkeypatch.setattr(pc_control, "_match_processes", lambda _name: [process])
    monkeypatch.setattr(
        pc_control.psutil, "wait_procs", lambda procs, timeout: ([process], [])
    )

    assert pc_control.execute("close_app", {"name": "Notepad"}) == "Closed Notepad."
    assert process.terminated


def test_close_app_reports_failure_if_process_still_runs(monkeypatch):
    class Process:
        def terminate(self):
            pass

    process = Process()
    monkeypatch.setattr(pc_control, "_match_processes", lambda _name: [process])
    monkeypatch.setattr(
        pc_control.psutil, "wait_procs", lambda procs, timeout: ([], [process])
    )

    assert pc_control.execute("close_app", {"name": "Notepad"}) == (
        "I couldn't verify that Notepad closed; 1 process(es) are still running."
    )


def test_close_app_reports_failure_when_no_matching_process_exists(monkeypatch):
    monkeypatch.setattr(pc_control, "_match_processes", lambda _name: [])

    assert pc_control.execute("close_app", {"name": "Notepad"}) == (
        "I couldn't close Notepad: no matching app is running."
    )


@pytest.mark.parametrize(
    ("verified", "expected"),
    [
        (True, "Opened"),
        (False, "I couldn't verify that"),
    ],
)
def test_open_folder_reports_only_verified_results(
    monkeypatch, tmp_path, verified, expected
):
    folder = tmp_path / "OpenUltron"
    folder.mkdir()
    opened = []
    monkeypatch.setattr(assistant_tools, "find_folders", lambda _name: [folder])
    monkeypatch.setattr(assistant_tools.os, "startfile", opened.append, raising=False)
    monkeypatch.setattr(
        assistant_tools, "_wait_for_folder", lambda _folder: verified
    )

    result = assistant_tools.open_folder("OpenUltron")

    assert opened == [folder]
    assert result.startswith(expected)


def test_folder_verification_requires_exact_explorer_address(
    monkeypatch, tmp_path
):
    import sys
    import types
    from contextlib import nullcontext

    class Control:
        ControlTypeName = "EditControl"
        Name = "Address Bar"

        def __init__(self, value="", children=()):
            self.value = value
            self.children = list(children)

        def GetValuePattern(self):
            return type("Pattern", (), {"Value": self.value})()

        def GetChildren(self):
            return self.children

    expected = tmp_path / "OpenUltron"
    root = Control(children=[Control(str(expected))])
    automation = types.ModuleType("uiautomation")
    automation.ControlFromHandle = lambda _hwnd: root
    automation.UIAutomationInitializerInThread = nullcontext
    comtypes = types.ModuleType("comtypes")
    comtypes.COMError = type("COMError", (Exception,), {})
    desktop = types.ModuleType("ultron.server.desktop_control")
    desktop._windows = lambda _exes: [1]
    monkeypatch.setitem(sys.modules, "uiautomation", automation)
    monkeypatch.setitem(sys.modules, "comtypes", comtypes)
    monkeypatch.setitem(sys.modules, "ultron.server.desktop_control", desktop)

    assert assistant_tools._folder_is_open(expected)
    root.children[0].value = str(tmp_path / "Other")
    assert not assistant_tools._folder_is_open(expected)


def test_installed_apps_count_as_shortcuts_for_the_no_model_path(monkeypatch, tmp_path):
    # "open X" for a well-known app skips the model; on a Mac every installed app
    # counts as known.
    from ultron.server import ultron_brain as b

    _mac(monkeypatch, tmp_path, "Spotify")
    ran = []
    monkeypatch.setattr(
        b, "_run_tool", lambda conv, name, args, said: ran.append((name, args)) or "ran"
    )

    assert b._instant("t", "open Spotify") == "ran"
    assert ran == [("open_app", {"name": "Spotify"})]


@pytest.mark.skipif(os.name == "nt", reason="Windows has no executable bit")
def test_mac_programs_ask_before_running(monkeypatch, tmp_path):
    # `open` runs .command/.terminal files and launches .app bundles: as risky as
    # .exe, so each needs a yes.
    for name in (
        "setup.command",
        "Evil.app",
        "host.terminal",
        "run.sh",
        "installer",
        "notes.txt",
    ):
        (tmp_path / name).touch()
    for name in ("run.sh", "installer"):  # `open` runs any executable-bit file
        (tmp_path / name).chmod(0o755)

    for name in ("setup.command", "Evil.app", "host.terminal", "run.sh", "installer"):
        monkeypatch.setattr(assistant_tools, "_LAST_FILES", [tmp_path / name])
        out = assistant_tools.run("open_file", {"number": 1}, "open file 1")
        assert "confirm" in out, name

    monkeypatch.setattr(assistant_tools, "_LAST_FILES", [tmp_path / "notes.txt"])
    monkeypatch.setattr(assistant_tools, "open_path", lambda target: None)
    assert (
        assistant_tools.run("open_file", {"number": 1}, "open file 1")
        == "Opened notes.txt."
    )

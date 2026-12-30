"""`ultron serve` reads cloud-keys.env, as the launchers do."""

import importlib
import os

from ultron.core import paths


def test_serve_reads_the_key_file(monkeypatch, tmp_path):
    monkeypatch.setattr(paths, "get_config_dir", lambda: tmp_path)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cloud-keys.env").write_text(
        "# c\nZZ_NEW=a=b\nZZ_SET=file\nZZ_EMPTY=\nZZ_DOUBLE=\"abc\"\nZZ_SINGLE='d e'\n"
    )
    monkeypatch.setenv("ZZ_SET", "shell")
    monkeypatch.setenv("ZZ_NEW", "")
    monkeypatch.delenv("ZZ_NEW")
    importlib.import_module("ultron.cli.serve")._load_cloud_env()
    assert os.environ["ZZ_NEW"] == "a=b" and os.environ["ZZ_SET"] == "shell"
    assert "ZZ_EMPTY" not in os.environ
    assert os.environ["ZZ_DOUBLE"] == "abc" and os.environ["ZZ_SINGLE"] == "d e"
    monkeypatch.delenv("ZZ_DOUBLE")
    monkeypatch.delenv("ZZ_SINGLE")
    monkeypatch.delenv("ZZ_NEW")


def test_serve_reads_project_env_without_overriding_process_env(
    monkeypatch, tmp_path
):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "NVIDIA_API_KEY=nvapi-project-key\n"
        "ULTRON_PROVIDER='nvidia'\n"
        "ZZ_ENV_PRIORITY=project\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ZZ_ENV_PRIORITY", "process")
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.delenv("ULTRON_PROVIDER", raising=False)

    importlib.import_module("ultron.cli.serve")._load_cloud_env()

    assert os.environ["NVIDIA_API_KEY"] == "nvapi-project-key"
    assert os.environ["ULTRON_PROVIDER"] == "nvidia"
    assert os.environ["ZZ_ENV_PRIORITY"] == "process"


def test_serve_keeps_explicitly_empty_local_model_settings(monkeypatch, tmp_path):
    monkeypatch.setattr(paths, "get_config_dir", lambda: tmp_path)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cloud-keys.env").write_text(
        "OMNIROUTE_LOCAL_FALLBACK=\nULTRON_VISION_MODEL=\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("OMNIROUTE_LOCAL_FALLBACK", raising=False)
    monkeypatch.delenv("ULTRON_VISION_MODEL", raising=False)

    importlib.import_module("ultron.cli.serve")._load_cloud_env()

    assert os.environ["OMNIROUTE_LOCAL_FALLBACK"] == ""
    assert os.environ["ULTRON_VISION_MODEL"] == ""

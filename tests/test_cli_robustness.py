"""Hồi quy cho lỗi CLI học viên có thể gặp khi chạy trên Windows hoặc điền tài liệu."""

from __future__ import annotations

import os
import subprocess
import sys

import httpx
import pytest

from voice_agent import cli
from voice_agent.cli import count_todos
from voice_agent.config import load_config

from .conftest import ROOT


def test_count_todos_counts_unfilled_cells_only():
    text = "Fail nếu còn chữ `TODO`.\n| STT | TODO | TODO |\nTODO: viết phần này"
    assert count_todos(text) == 3


def test_count_todos_ignores_explanation_in_backticks():
    assert count_todos("`voice-agent submission-check` fail nếu còn chữ `TODO`.") == 0


def test_templates_only_have_unfilled_cells_not_instruction_todo():
    """Sau khi điền hết ô bảng, câu hướng dẫn không được làm submission-check fail."""
    for rel in ("ARCHITECTURE.md", "docs/EVALUATION.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        head = text.split("\n## ", 1)[0]
        assert count_todos(head) == 0, rel


def test_cli_output_survives_non_utf8_console(tmp_path):
    """Redirect/pipe trên Windows (cp1252) không được làm CLI crash vì ký tự ✓ ✗."""
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "OPENAI_API_KEY": "sk-test-not-a-real-key"}
    env.pop("PYTHONUTF8", None)
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "eval"],
        cwd=ROOT,
        env=env,
        capture_output=True,
    )
    assert b"UnicodeEncodeError" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode == 0


@pytest.mark.parametrize(("xkiro_status", "exit_code"), [(200, 0), (401, 1)])
def test_online_check_authenticates_xkiro_and_openai_separately(
    base_env, monkeypatch, xkiro_status, exit_code
):
    cfg = load_config({**base_env, "LLM_PROVIDER": "xkiro", "XKIRO_API_KEY": "test-xkiro-key"})
    monkeypatch.setattr(cli, "load_config", lambda: cfg)
    requests = {}

    def get(url, *, headers, timeout):
        requests[url] = headers["Authorization"]
        return httpx.Response(xkiro_status if url.endswith("/usage") else 200)

    monkeypatch.setattr(httpx, "get", get)
    assert cli.main(["check", "--online"]) == exit_code
    assert requests == {
        "https://api.openai.com/v1/models": f"Bearer {base_env['OPENAI_API_KEY']}",
        "https://api.xkiro.com/v1/usage": "Bearer test-xkiro-key",
    }

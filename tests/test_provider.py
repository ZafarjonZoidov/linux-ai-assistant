"""OpenCode provayderi: buyruq tuzish, JSON tahlili, xato holatlari."""

from __future__ import annotations

import json

import pytest

from core.model_manager import ModelManager
from core.opencode_provider import CommandResult, OpenCodeProvider
from core.provider_interface import Message, ProviderError


def make_provider(stdout="", returncode=0, stderr=""):
    calls = {}

    def runner(args, cwd, timeout):
        calls["args"] = list(args)
        calls["cwd"] = cwd
        calls["timeout"] = timeout
        return CommandResult(returncode, stdout, stderr)

    provider = OpenCodeProvider(runner=runner, model_manager=ModelManager(runner=lambda t: []))
    return provider, calls


def text_event(text: str) -> str:
    return json.dumps(
        {"type": "text", "part": {"type": "text", "text": text}},
        ensure_ascii=False,
    )


def test_build_command_has_no_shell_and_uses_flags():
    provider, _ = make_provider()
    args = provider.build_command("opencode/x-free", "salom")
    assert args[0] == "opencode"
    assert args[1] == "run"
    assert "--format" in args and "json" in args
    assert "--model" in args
    assert args[-1] == "salom"


def test_parses_text_events_and_ignores_others():
    stdout = "\n".join(
        [
            json.dumps({"type": "step_start", "part": {}}),
            text_event("Birinchi qator"),
            text_event("Ikkinchi qator"),
            json.dumps({"type": "step_finish", "part": {}}),
        ]
    )
    provider, calls = make_provider(stdout=stdout)
    answer = provider.complete([Message("user", "salom")], "opencode/x-free")
    assert answer == "Birinchi qator\nIkkinchi qator"
    assert calls["timeout"] == 120.0
    assert calls["args"][-1].startswith("Siz Linux AI Assistant")


def test_error_line_with_exit_zero_is_reported():
    # Tekshirilgan xatti-harakat: noma'lum model exit 0 bilan xato matni beradi.
    provider, _ = make_provider(stdout="Error: Model unavailable: opencode/nope\n")
    with pytest.raises(ProviderError) as excinfo:
        provider.complete([Message("user", "hi")], "opencode/nope")
    assert "Model unavailable" in excinfo.value.user_text()


def test_nonzero_exit_raises_with_stderr():
    provider, _ = make_provider(stdout="", stderr="boom", returncode=2)
    with pytest.raises(ProviderError) as excinfo:
        provider.complete([Message("user", "hi")], "opencode/x-free")
    assert "kod 2" in excinfo.value.message
    assert "boom" in excinfo.value.user_text()


def test_empty_answer_raises():
    provider, _ = make_provider(stdout=json.dumps({"type": "step_start", "part": {}}))
    with pytest.raises(ProviderError) as excinfo:
        provider.complete([Message("user", "hi")], "opencode/x-free")
    assert "bo'sh javob" in excinfo.value.message


def test_empty_messages_rejected():
    provider, _ = make_provider()
    with pytest.raises(ProviderError):
        provider.complete([], "opencode/x-free")


def test_timeout_is_converted_to_provider_error():
    import subprocess

    def runner(args, cwd, timeout):
        raise subprocess.TimeoutExpired(cmd=args, timeout=timeout)

    provider = OpenCodeProvider(runner=runner, model_manager=ModelManager(runner=lambda t: []))
    with pytest.raises(ProviderError) as excinfo:
        provider.complete([Message("user", "hi")], "opencode/x-free", timeout=5)
    assert "timeout" in excinfo.value.message.lower()


def test_plain_text_fallback_is_reported_as_error():
    provider, _ = make_provider(stdout="opencode: not authenticated\n")
    with pytest.raises(ProviderError):
        provider.complete([Message("user", "hi")], "opencode/x-free")


def test_availability_depends_on_executable(monkeypatch):
    import core.opencode_provider as module

    monkeypatch.setattr(module.shutil, "which", lambda name: "/usr/bin/opencode")
    provider, _ = make_provider()
    assert provider.is_available() is True

    monkeypatch.setattr(module.shutil, "which", lambda name: None)
    assert provider.is_available() is False

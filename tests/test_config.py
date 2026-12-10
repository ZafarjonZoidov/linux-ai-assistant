"""core.config — sozlamalarni saqlash va o'qish testlari."""

from __future__ import annotations

import json

from core.config import LANGUAGES, Settings, SettingsStore


def test_missing_file_returns_defaults(tmp_path):
    store = SettingsStore(tmp_path / "settings.json")
    settings = store.load()
    assert settings.provider == "opencode"
    assert settings.language == "uz"
    assert settings.require_confirmation is True
    assert settings.allow_shell_commands is False


def test_save_and_load_roundtrip(tmp_path):
    path = tmp_path / "settings.json"
    store = SettingsStore(path)
    original = Settings(model="test/model", language="ru", voice_enabled=True)
    store.save(original)

    assert path.exists()
    loaded = store.load()
    assert loaded == original
    assert json.loads(path.read_text(encoding="utf-8"))["model"] == "test/model"


def test_broken_json_falls_back_to_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{not valid json", encoding="utf-8")
    assert SettingsStore(path).load() == Settings()


def test_invalid_values_are_ignored(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        json.dumps(
            {
                "model": "ok/model",
                "language": "klingon",
                "voice_enabled": "yes",
                "unknown_field": 42,
            }
        ),
        encoding="utf-8",
    )
    loaded = SettingsStore(path).load()
    assert loaded.model == "ok/model"
    assert loaded.language == "uz"
    assert loaded.voice_enabled is False


def test_supported_languages():
    assert {"uz", "en", "ru"} <= set(LANGUAGES)

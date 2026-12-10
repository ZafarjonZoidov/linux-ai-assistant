"""AiEngine va ModelManager testlari (provayder mock bilan)."""

from __future__ import annotations

import pytest

from core.ai_engine import AiEngine
from core.model_manager import DEFAULT_CAPABILITIES, VERIFIED_CAPABILITIES, ModelManager
from core.provider_interface import Message, ModelCapabilities, ProviderError, ProviderInterface


class MockProvider(ProviderInterface):
    name = "mock"

    def __init__(self, reply: str = "javob", available: bool = True) -> None:
        self.reply = reply
        self.available = available
        self.received: list[Message] | None = None
        self.model: str | None = None

    def is_available(self) -> bool:
        return self.available

    def list_models(self) -> list[str]:
        return ["mock/model"]

    def capabilities(self, model: str) -> ModelCapabilities:
        return ModelCapabilities(text=True, verified=True)

    def complete(self, messages, model, timeout=120.0, attachments=()):
        self.received = list(messages)
        self.model = model
        return self.reply


def test_complete_delegates_to_provider():
    provider = MockProvider("Salom!")
    engine = AiEngine(provider=provider, model_manager=ModelManager(runner=lambda t: []))
    answer = engine.complete([Message("user", "qalaysan")], "mock/model")
    assert answer == "Salom!"
    assert provider.model == "mock/model"
    assert provider.received[0].content == "qalaysan"


def test_history_limit_keeps_last_messages():
    provider = MockProvider()
    engine = AiEngine(provider=provider, model_manager=ModelManager(runner=lambda t: []), history_limit=3)
    messages = [Message("user", f"xabar {i}") for i in range(10)]
    engine.complete(messages, "mock/model")
    assert len(provider.received) == 3
    assert provider.received[-1].content == "xabar 9"


def test_empty_message_rejected():
    engine = AiEngine(provider=MockProvider(), model_manager=ModelManager(runner=lambda t: []))
    with pytest.raises(ProviderError):
        engine.complete([Message("user", "   ")], "mock/model")


def test_empty_model_rejected():
    engine = AiEngine(provider=MockProvider(), model_manager=ModelManager(runner=lambda t: []))
    with pytest.raises(ProviderError) as excinfo:
        engine.complete([Message("user", "salom")], "  ")
    assert "Model tanlanmagan" in excinfo.value.message


def test_availability_error_when_provider_missing():
    engine = AiEngine(provider=MockProvider(available=False), model_manager=ModelManager(runner=lambda t: []))
    assert engine.availability_error() is not None
    engine2 = AiEngine(provider=MockProvider(), model_manager=ModelManager(runner=lambda t: []))
    assert engine2.availability_error() is None


def test_model_manager_parses_runner_and_caches():
    manager = ModelManager(runner=lambda timeout: ["a/one", "b/two"])
    models = manager.available_models()
    assert models[:2] == ["a/one", "b/two"]
    assert manager.available_models() is not models  # nusxa qaytadi
    assert manager._cache is not None


def test_model_manager_falls_back_to_verified():
    manager = ModelManager(runner=lambda timeout: [])
    models = manager.available_models()
    assert "opencode/deepseek-v4.1-flash-free" in models


def test_capabilities_are_conservative():
    manager = ModelManager(runner=lambda timeout: [])
    assert manager.capabilities("unknown/model") == DEFAULT_CAPABILITIES
    assert manager.capabilities("unknown/model").vision is False
    assert manager.capabilities("opencode/nemotron-3.5-super-vl-free").vision is True
    assert VERIFIED_CAPABILITIES["opencode/deepseek-v4.1-flash-free"].streaming is False
    assert "tekshirilgan" in manager.describe("opencode/deepseek-v4.1-flash-free")

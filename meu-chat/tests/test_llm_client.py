"""Testes do cliente LLM com respostas e falhas simuladas (sem chamada real)."""

from types import SimpleNamespace
from typing import Any

import httpx
import openai
import pytest

from config import AppConfig
from llm_client import LLMServiceError, generate_script_from_messages


def _make_config(**overrides: Any) -> AppConfig:
    defaults = dict(
        base_url="https://mock-llm.local/v1",
        api_key="chave-simulada-123",
        model="modelo-simulado",
        timeout=10.0,
        verify_ssl=False,
        server_name="127.0.0.1",
        server_port=8080,
        max_tokens=500,
        temperature=0.7,
        top_p=None,
        log_level="INFO",
    )
    defaults.update(overrides)
    return AppConfig(**defaults)


class _DummyHttpxClient:
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


def test_generate_script_success_and_payload_params(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, Any] = {}

    class _FakeCompletions:
        def create(self, **kwargs: Any) -> Any:
            captured.update(kwargs)
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="  Roteiro simulado gerado  "))]
            )

    class _FakeOpenAI:
        def __init__(self, **kwargs: Any) -> None:
            self.chat = SimpleNamespace(completions=_FakeCompletions())

    monkeypatch.setattr(httpx, "Client", _DummyHttpxClient)
    monkeypatch.setattr(openai, "OpenAI", _FakeOpenAI)

    cfg = _make_config(max_tokens=600, temperature=0.3, top_p=None)
    result = generate_script_from_messages(cfg, [{"role": "user", "content": "Oi"}])

    assert result == "Roteiro simulado gerado"
    assert captured["model"] == "modelo-simulado"
    assert captured["max_tokens"] == 600
    assert captured["temperature"] == 0.3
    assert "top_p" not in captured


def test_generate_script_empty_content_raises_service_error(monkeypatch: pytest.MonkeyPatch) -> None:
    class _FakeCompletions:
        def create(self, **kwargs: Any) -> Any:
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="   "))]
            )

    class _FakeOpenAI:
        def __init__(self, **kwargs: Any) -> None:
            self.chat = SimpleNamespace(completions=_FakeCompletions())

    monkeypatch.setattr(httpx, "Client", _DummyHttpxClient)
    monkeypatch.setattr(openai, "OpenAI", _FakeOpenAI)

    with pytest.raises(LLMServiceError) as exc_info:
        generate_script_from_messages(_make_config(), [{"role": "user", "content": "Oi"}])

    assert "vazia" in str(exc_info.value).lower()


def test_generate_script_connection_error_raises_service_error(monkeypatch: pytest.MonkeyPatch) -> None:
    request = httpx.Request("POST", "https://mock-llm.local/v1/chat/completions")

    class _FakeCompletions:
        def create(self, **kwargs: Any) -> Any:
            raise openai.APIConnectionError(request=request)

    class _FakeOpenAI:
        def __init__(self, **kwargs: Any) -> None:
            self.chat = SimpleNamespace(completions=_FakeCompletions())

    monkeypatch.setattr(httpx, "Client", _DummyHttpxClient)
    monkeypatch.setattr(openai, "OpenAI", _FakeOpenAI)

    with pytest.raises(LLMServiceError) as exc_info:
        generate_script_from_messages(_make_config(), [{"role": "user", "content": "Oi"}])

    assert "chave-simulada-123" not in str(exc_info.value)
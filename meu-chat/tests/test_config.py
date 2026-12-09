"""Testes unitários para carregamento e validação de configuração (sem LLM)."""

import pytest

from config import ConfigError, load_config


def _set_base_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo-endpoint.local/v1")
    monkeypatch.setenv("LLM_API_KEY", "chave-ficticia-teste")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")


def test_load_config_valid_with_optional_params(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_base_env(monkeypatch)
    monkeypatch.setenv("LLM_TIMEOUT", "120")
    monkeypatch.setenv("LLM_VERIFY_SSL", "true")
    monkeypatch.setenv("LLM_MAX_TOKENS", "800")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.5")
    monkeypatch.setenv("LLM_TOP_P", "0.9")
    monkeypatch.setenv("LOG_LEVEL", "debug")

    cfg = load_config()

    assert cfg.base_url == "https://exemplo-endpoint.local/v1"
    assert cfg.api_key == "chave-ficticia-teste"
    assert cfg.model == "modelo-teste"
    assert cfg.timeout == 120.0
    assert cfg.verify_ssl is True
    assert cfg.max_tokens == 800
    assert cfg.temperature == 0.5
    assert cfg.top_p == 0.9
    assert cfg.log_level == "DEBUG"


@pytest.mark.parametrize(
    ("missing_var", "expected_fragment"),
    [
        ("LLM_BASE_URL", "LLM_BASE_URL"),
        ("LLM_API_KEY", "LLM_API_KEY"),
        ("LLM_MODEL", "LLM_MODEL"),
    ],
)
def test_load_config_missing_required_vars(
    monkeypatch: pytest.MonkeyPatch, missing_var: str, expected_fragment: str
) -> None:
    _set_base_env(monkeypatch)
    monkeypatch.delenv(missing_var, raising=False)

    with pytest.raises(ConfigError) as exc_info:
        load_config()

    assert expected_fragment in str(exc_info.value)


@pytest.mark.parametrize(
    ("env_name", "bad_value"),
    [
        ("LLM_TIMEOUT", "0"),
        ("LLM_TIMEOUT", "-5"),
        ("LLM_TIMEOUT", "abc"),
        ("LLM_MAX_TOKENS", "0"),
        ("LLM_MAX_TOKENS", "dez"),
        ("LLM_TEMPERATURE", "-0.1"),
        ("LLM_TEMPERATURE", "2.5"),
        ("LLM_TOP_P", "1.2"),
        ("LOG_LEVEL", "INVALIDO"),
    ],
)
def test_load_config_invalid_values(
    monkeypatch: pytest.MonkeyPatch, env_name: str, bad_value: str
) -> None:
    _set_base_env(monkeypatch)
    monkeypatch.setenv(env_name, bad_value)

    with pytest.raises(ConfigError):
        load_config()
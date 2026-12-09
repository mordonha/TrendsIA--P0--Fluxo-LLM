"""Carregamento e validação das configurações de ambiente da aplicação."""

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


class ConfigError(Exception):
    """Erro lançado quando alguma configuração obrigatória está ausente ou inválida."""


@dataclass(frozen=True)
class AppConfig:
    """Parâmetros validados de conexão com o LLM, geração, logs e servidor web."""

    base_url: str
    api_key: str
    model: str
    timeout: float
    verify_ssl: bool
    server_name: str
    server_port: int
    max_tokens: int | None = None
    temperature: float | None = None
    top_p: float | None = None
    log_level: str = "INFO"


_VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def _parse_optional_int(raw_value: str | None, var_name: str, min_value: int) -> int | None:
    """Converte variável opcional para inteiro >= min_value ou retorna None se vazia."""
    cleaned = (raw_value or "").strip()
    if not cleaned:
        return None
    try:
        parsed = int(cleaned)
    except ValueError as exc:
        raise ConfigError(f"{var_name} inválido ('{cleaned}'). Informe um número inteiro.") from exc
    if parsed < min_value:
        raise ConfigError(f"{var_name} inválido ('{parsed}'). Informe um valor maior ou igual a {min_value}.")
    return parsed


def _parse_optional_float_in_range(
    raw_value: str | None,
    var_name: str,
    min_value: float,
    max_value: float,
) -> float | None:
    """Converte variável opcional para float dentro de [min_value, max_value] ou retorna None."""
    cleaned = (raw_value or "").strip()
    if not cleaned:
        return None
    try:
        parsed = float(cleaned)
    except ValueError as exc:
        raise ConfigError(f"{var_name} inválido ('{cleaned}'). Informe um número decimal.") from exc
    if not (min_value <= parsed <= max_value):
        raise ConfigError(
            f"{var_name} fora do intervalo permitido ({min_value} a {max_value}): recebido '{parsed}'."
        )
    return parsed


def _parse_log_level(raw_value: str | None) -> str:
    """Valida e normaliza LOG_LEVEL (padrão: INFO)."""
    cleaned = (raw_value or "INFO").strip().upper()
    if cleaned not in _VALID_LOG_LEVELS:
        raise ConfigError(
            f"LOG_LEVEL inválido ('{cleaned}'). Use um de: DEBUG, INFO, WARNING, ERROR, CRITICAL."
        )
    return cleaned


def load_config() -> AppConfig:
    """Lê variáveis de ambiente e retorna uma configuração validada."""
    base_url = (os.getenv("LLM_BASE_URL") or "").strip()
    api_key = (os.getenv("LLM_API_KEY") or "").strip()
    model = (os.getenv("LLM_MODEL") or "").strip()
    raw_timeout = (os.getenv("LLM_TIMEOUT") or "300").strip()
    raw_verify = (os.getenv("LLM_VERIFY_SSL") or "false").strip().lower()
    server_name = (os.getenv("GRADIO_SERVER_NAME") or "0.0.0.0").strip()
    raw_port = (os.getenv("GRADIO_SERVER_PORT") or "8080").strip()

    if not base_url:
        raise ConfigError("Configuração ausente: defina LLM_BASE_URL no ambiente ou arquivo .env.")
    if not api_key:
        raise ConfigError("Credencial ausente: defina LLM_API_KEY no ambiente ou arquivo .env.")
    if not model:
        raise ConfigError("Configuração ausente: defina LLM_MODEL no ambiente ou arquivo .env.")

    try:
        timeout = float(raw_timeout)
        if timeout <= 0:
            raise ValueError
    except ValueError as exc:
        raise ConfigError(f"LLM_TIMEOUT inválido ('{raw_timeout}'). Informe um número positivo.") from exc

    try:
        server_port = int(raw_port)
        if not (1 <= server_port <= 65535):
            raise ValueError
    except ValueError as exc:
        raise ConfigError(f"GRADIO_SERVER_PORT inválido ('{raw_port}').") from exc

    max_tokens = _parse_optional_int(os.getenv("LLM_MAX_TOKENS"), "LLM_MAX_TOKENS", min_value=1)
    temperature = _parse_optional_float_in_range(
        os.getenv("LLM_TEMPERATURE"),
        "LLM_TEMPERATURE",
        min_value=0.0,
        max_value=2.0,
    )
    top_p = _parse_optional_float_in_range(
        os.getenv("LLM_TOP_P"),
        "LLM_TOP_P",
        min_value=0.0,
        max_value=1.0,
    )
    log_level = _parse_log_level(os.getenv("LOG_LEVEL"))

    verify_ssl = raw_verify in {"1", "true", "yes", "sim"}
    return AppConfig(
        base_url=base_url,
        api_key=api_key,
        model=model,
        timeout=timeout,
        verify_ssl=verify_ssl,
        server_name=server_name,
        server_port=server_port,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=top_p,
        log_level=log_level,
    )
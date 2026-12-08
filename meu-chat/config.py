""" Carregamento e validação das configurações de ambiente da aplicação."""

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
    """Parâmetros validados de conexão com o LLM e servidor web."""

    base_url: str
    api_key: str
    model: str
    timeout: float
    verify_ssl: bool
    server_name: str
    server_port: int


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

    verify_ssl = raw_verify in {"1", "true", "yes", "sim"}
    return AppConfig(
        base_url=base_url,
        api_key=api_key,
        model=model,
        timeout=timeout,
        verify_ssl=verify_ssl,
        server_name=server_name,
        server_port=server_port,
    )
"""Comunicação programática com o LLM e tratamento controlado de erros."""

from typing import Any

import httpx
import openai

from config import AppConfig


class LLMServiceError(Exception):
    """Erro controlado relacionado à autenticação, rede ou resposta do serviço LLM."""


def _build_completion_payload(config: AppConfig, messages: list[dict[str, str]]) -> dict[str, Any]:
    """Monta os argumentos da requisição ao endpoint chat.completions."""
    payload: dict[str, Any] = {
        "model": config.model,
        "messages": messages,
    }
    if config.max_tokens is not None:
        payload["max_tokens"] = config.max_tokens
    if config.temperature is not None:
        payload["temperature"] = config.temperature
    if config.top_p is not None:
        payload["top_p"] = config.top_p
    return payload


def generate_script_from_messages(config: AppConfig, messages: list[dict[str, str]]) -> str:
    """Envia mensagens ao endpoint OpenAI-compatible e valida a resposta recebida."""
    http_client = httpx.Client(verify=config.verify_ssl, timeout=config.timeout)
    client = openai.OpenAI(
        base_url=config.base_url,
        api_key=config.api_key,
        http_client=http_client,
        timeout=config.timeout,
    )
    payload = _build_completion_payload(config, messages)

    try:
        response = client.chat.completions.create(**payload)
    except openai.AuthenticationError as exc:
        raise LLMServiceError("Credencial inválida ou não autorizada no serviço LLM.") from exc
    except openai.APITimeoutError as exc:
        raise LLMServiceError("Tempo limite (timeout) excedido ao aguardar resposta do modelo.") from exc
    except openai.APIConnectionError as exc:
        raise LLMServiceError("Falha de comunicação com o servidor LLM. Verifique a rede e LLM_BASE_URL.") from exc
    except openai.APIStatusError as exc:
        raise LLMServiceError(f"Serviço LLM indisponível ou retornou erro HTTP {exc.status_code}.") from exc
    except Exception as exc:
        raise LLMServiceError("Erro inesperado durante a chamada ao modelo LLM.") from exc
    finally:
        http_client.close()

    choices = getattr(response, "choices", None)
    if not choices:
        raise LLMServiceError("Resposta em formato inesperado: 'choices' ausente ou vazio.")

    message = getattr(choices[0], "message", None)
    content = getattr(message, "content", None)
    if not content or not str(content).strip():
        raise LLMServiceError("O modelo retornou uma resposta vazia.")

    return str(content).strip()
"""Comunicação programática com o LLM e tratamento controlado de erros."""

import logging
import time
from typing import Any

import httpx
import openai

from config import AppConfig

logger = logging.getLogger("trendsai_fluxo_llm.llm_client")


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
    start_time = time.monotonic()

    logger.info(
        "Enviando solicitação ao LLM | modelo=%s | mensagens=%d | max_tokens=%s | temperature=%s | top_p=%s",
        config.model,
        len(messages),
        config.max_tokens if config.max_tokens is not None else "default",
        config.temperature if config.temperature is not None else "default",
        config.top_p if config.top_p is not None else "default",
    )

    try:
        response = client.chat.completions.create(**payload)
    except openai.AuthenticationError as exc:
        logger.warning("Falha de autenticação ao acessar o serviço LLM.")
        raise LLMServiceError("Credencial inválida ou não autorizada no serviço LLM.") from exc
    except openai.APITimeoutError as exc:
        logger.warning("Timeout excedido ao aguardar resposta do serviço LLM.")
        raise LLMServiceError("Tempo limite (timeout) excedido ao aguardar resposta do modelo.") from exc
    except openai.APIConnectionError as exc:
        logger.warning("Falha de conexão com o serviço LLM.")
        raise LLMServiceError("Falha de comunicação com o servidor LLM. Verifique a rede e LLM_BASE_URL.") from exc
    except openai.APIStatusError as exc:
        logger.warning("Resposta com erro HTTP %s do serviço LLM.", exc.status_code)
        raise LLMServiceError(f"Serviço LLM indisponível ou retornou erro HTTP {exc.status_code}.") from exc
    except Exception as exc:
        logger.error("Erro inesperado na comunicação com o LLM: %s", type(exc).__name__)
        raise LLMServiceError("Erro inesperado durante a chamada ao modelo LLM.") from exc
    finally:
        http_client.close()

    choices = getattr(response, "choices", None)
    if not choices:
        logger.warning("Resposta do LLM sem 'choices' válidos.")
        raise LLMServiceError("Resposta em formato inesperado: 'choices' ausente ou vazio.")

    message = getattr(choices[0], "message", None)
    content = getattr(message, "content", None)
    if not content or not str(content).strip():
        logger.warning("Resposta do LLM retornou conteúdo vazio.")
        raise LLMServiceError("O modelo retornou uma resposta vazia.")

    elapsed_ms = int((time.monotonic() - start_time) * 1000)
    cleaned_content = str(content).strip()
    logger.info("Resposta do LLM recebida com sucesso | chars=%d | duracao_ms=%d", len(cleaned_content), elapsed_ms)
    return cleaned_content
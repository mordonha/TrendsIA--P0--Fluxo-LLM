"""Testes de fluxo do CLI e mascaramento seguro de segredos em logs."""

import io
import logging
from pathlib import Path

import pytest

import cli as cli_module
from llm_client import LLMServiceError
from logging_setup import setup_logging


def test_run_cli_success_and_writes_output(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("LLM_BASE_URL", "https://mock-llm.local/v1")
    monkeypatch.setenv("LLM_API_KEY", "segredo-nao-deve-vazar")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")

    md_in = tmp_path / "entrada.md"
    md_in.write_text("# Roteiro Teste\n- Item A", encoding="utf-8")
    md_out = tmp_path / "saida.md"

    monkeypatch.setattr(
        cli_module,
        "generate_script_from_messages",
        lambda config, messages: "## Roteiro Gerado\n- Gancho",
    )

    exit_code = cli_module.run_cli(["-a", str(md_in), "-i", "Tom direto", "-o", str(md_out)])

    assert exit_code == 0
    assert md_out.exists()
    assert "## Roteiro Gerado" in md_out.read_text(encoding="utf-8")


def test_run_cli_controlled_error_returns_exit_code_1(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("LLM_BASE_URL", "https://mock-llm.local/v1")
    monkeypatch.setenv("LLM_API_KEY", "segredo-nao-deve-vazar")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")

    md_in = tmp_path / "entrada.md"
    md_in.write_text("# Tema", encoding="utf-8")

    def _boom(config, messages):
        raise LLMServiceError("Serviço indisponível no momento.")

    monkeypatch.setattr(cli_module, "generate_script_from_messages", _boom)

    exit_code = cli_module.run_cli(["-a", str(md_in)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Serviço indisponível no momento." in captured.err
    assert "segredo-nao-deve-vazar" not in captured.err


def test_logging_redacts_secret_patterns() -> None:
    logger = setup_logging("INFO")
    buffer = io.StringIO()
    for handler in logger.handlers:
        if isinstance(handler, logging.StreamHandler):
            handler.stream = buffer

    logger.info("Tentativa com api_key=sk-super-secreta-999 e token=abc123")

    log_text = buffer.getvalue()
    assert "sk-super-secreta-999" not in log_text
    assert "abc123" not in log_text
    assert "[REDACTED]" in log_text
"""Interface via linha de comando (CLI) para geração de roteiros a partir de .md."""

import argparse
import logging
import os
import sys
from pathlib import Path

from config import ConfigError, load_config
from llm_client import LLMServiceError, generate_script_from_messages
from logging_setup import setup_logging
from md_loader import InputValidationError, load_markdown_input
from prompt_builder import build_script_messages

logger = logging.getLogger("trendsai_fluxo_llm.cli")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Interpreta os argumentos passados pelo terminal."""
    parser = argparse.ArgumentParser(
        description="Gera um roteiro audiovisual a partir de um texto temático em Markdown (.md)."
    )
    parser.add_argument(
        "-a",
        "--arquivo",
        type=str,
        default=None,
        help="Caminho do arquivo temático (.md).",
    )
    parser.add_argument(
        "-t",
        "--texto",
        type=str,
        default=None,
        help="Texto temático direto caso não informe um arquivo .md.",
    )
    parser.add_argument(
        "-i",
        "--instrucoes",
        type=str,
        default="",
        help="Diretrizes adicionais (ex.: público-alvo, tempo de vídeo, tom).",
    )
    parser.add_argument(
        "-o",
        "--saida",
        type=str,
        default=None,
        help="Caminho opcional para salvar o roteiro gerado em arquivo .md.",
    )
    return parser.parse_args(argv)


def run_cli(argv: list[str] | None = None) -> int:
    """Executa o fluxo completo via terminal e retorna código de saída (0 ou 1)."""
    setup_logging(os.getenv("LOG_LEVEL"))
    args = parse_args(argv)

    try:
        config = load_config()
        setup_logging(config.log_level)

        source_type = "arquivo_md" if args.arquivo else "texto_direto"
        md_content = load_markdown_input(args.arquivo, args.texto)
        logger.info("Entrada validada | origem=%s | chars=%d", source_type, len(md_content))

        messages = build_script_messages(md_content, args.instrucoes)
        script = generate_script_from_messages(config, messages)
    except (ConfigError, InputValidationError, LLMServiceError) as exc:
        logger.warning("Execução interrompida por erro controlado: %s", exc)
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.error("Falha inesperada na execução do CLI: %s", type(exc).__name__)
        print("Erro: falha inesperada durante a execução via terminal.", file=sys.stderr)
        return 1

    if args.saida:
        output_path = Path(args.saida)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(script + "\n", encoding="utf-8")
        logger.info("Roteiro salvo em arquivo de saída | chars=%d", len(script))
        print(f"Roteiro salvo em: {output_path}")

    print("\n" + script)
    return 0


if __name__ == "__main__":
    raise SystemExit(run_cli())
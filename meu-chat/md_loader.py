"""Leitura e validação da entrada textual a partir de arquivos .md ou texto direto."""

from pathlib import Path


class InputValidationError(Exception):
    """Erro lançado quando o arquivo .md ou o texto de entrada é inválido."""


def load_markdown_input(md_file_path: str | None, fallback_text: str | None = None) -> str:
    """Valida e retorna o conteúdo temático a partir de um arquivo .md ou texto direto."""
    if md_file_path:
        path = Path(md_file_path)
        if not path.exists() or not path.is_file():
            raise InputValidationError(f"Arquivo não encontrado: '{md_file_path}'.")
        if path.suffix.lower() != ".md":
            raise InputValidationError(
                f"Extensão inválida ('{path.suffix or 'sem extensão'}'). Envie um arquivo .md."
            )
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            raise InputValidationError("O arquivo .md está vazio. Preencha o texto temático antes de continuar.")
        return content

    text = (fallback_text or "").strip()
    if not text:
        raise InputValidationError("Entrada vazia: informe um arquivo .md ou escreva um texto temático.")
    return text
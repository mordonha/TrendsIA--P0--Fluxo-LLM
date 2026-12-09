"""Testes unitários para leitura e validação de arquivos .md e texto direto."""

from pathlib import Path

import pytest

from md_loader import InputValidationError, load_markdown_input


def test_load_markdown_input_valid_file(tmp_path: Path) -> None:
    md_file = tmp_path / "nota.md"
    md_file.write_text("# Título\n\nConteúdo de teste.", encoding="utf-8")

    content = load_markdown_input(str(md_file), fallback_text=None)
    assert content == "# Título\n\nConteúdo de teste."


def test_load_markdown_input_valid_direct_text() -> None:
    content = load_markdown_input(None, fallback_text="  Tema direto para roteiro  ")
    assert content == "Tema direto para roteiro"


def test_load_markdown_input_empty_raises() -> None:
    with pytest.raises(InputValidationError):
        load_markdown_input(None, fallback_text="   ")


def test_load_markdown_input_missing_file_raises(tmp_path: Path) -> None:
    missing = tmp_path / "nao_existe.md"
    with pytest.raises(InputValidationError):
        load_markdown_input(str(missing), fallback_text=None)


def test_load_markdown_input_wrong_extension_raises(tmp_path: Path) -> None:
    txt_file = tmp_path / "notas.txt"
    txt_file.write_text("Algum texto", encoding="utf-8")

    with pytest.raises(InputValidationError) as exc_info:
        load_markdown_input(str(txt_file), fallback_text=None)

    assert ".txt" in str(exc_info.value)


def test_load_markdown_input_empty_md_file_raises(tmp_path: Path) -> None:
    empty_md = tmp_path / "vazio.md"
    empty_md.write_text("  \n  ", encoding="utf-8")

    with pytest.raises(InputValidationError):
        load_markdown_input(str(empty_md), fallback_text=None)
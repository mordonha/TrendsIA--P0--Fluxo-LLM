"""Testes unitários para montagem de mensagens de roteirização."""

from prompt_builder import SYSTEM_PROMPT, build_script_messages


def test_build_script_messages_without_extra_instructions() -> None:
    messages = build_script_messages("# Tema X\nPonto 1")

    assert len(messages) == 2
    assert messages[0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert messages[1]["role"] == "user"
    assert "# Tema X\nPonto 1" in messages[1]["content"]
    assert "Diretrizes adicionais" not in messages[1]["content"]


def test_build_script_messages_with_extra_instructions() -> None:
    messages = build_script_messages("Conteúdo base", extra_instructions="Público iniciante, 90s")

    assert "Conteúdo base" in messages[1]["content"]
    assert "Diretrizes adicionais" in messages[1]["content"]
    assert "Público iniciante, 90s" in messages[1]["content"]
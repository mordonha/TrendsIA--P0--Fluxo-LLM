"""Preparação das mensagens estruturadas para geração de roteiro audiovisual."""

SYSTEM_PROMPT = (
    "Você é um assistente de criação de roteiros audiovisuais para creators. "
    "A partir do texto temático em Markdown fornecido, extraia os pontos principais, "
    "organize a sequência narrativa e gere um roteiro claro para gravação contendo: "
    "1) Abertura/Gancho, 2) Desenvolvimento em tópicos com sugestão de fala e apoio visual, e "
    "3) Encerramento/Chamada para ação. Baseie-se estritamente no texto fornecido."
)


def build_script_messages(markdown_content: str, extra_instructions: str = "") -> list[dict[str, str]]:
    """Monta a lista de mensagens (system e user) enviada ao modelo."""
    notes = (extra_instructions or "").strip()
    user_blocks = [f"Texto temático (.md):\n\n{markdown_content}"]
    if notes:
        user_blocks.append(f"Diretrizes adicionais (público-alvo, tempo de vídeo, tom):\n{notes}")

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "\n\n---\n\n".join(user_blocks)},
    ]
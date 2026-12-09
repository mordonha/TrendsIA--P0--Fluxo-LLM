"""Interface web com Gradio para geração de roteiros audiovisuais a partir de .md."""

import logging
import os

import gradio as gr

from config import ConfigError, load_config
from llm_client import LLMServiceError, generate_script_from_messages
from logging_setup import setup_logging
from md_loader import InputValidationError, load_markdown_input
from prompt_builder import build_script_messages

setup_logging(os.getenv("LOG_LEVEL"))
logger = logging.getLogger("trendsai_fluxo_llm.app")


def generate_audiovisual_script(md_file: str | None, raw_markdown_text: str, extra_instructions: str) -> str:
    """Orquestra validação, montagem de prompt e chamada ao LLM para a interface Gradio."""
    try:
        config = load_config()
        setup_logging(config.log_level)

        source_type = "arquivo_md" if md_file else "texto_direto"
        md_content = load_markdown_input(md_file, raw_markdown_text)
        logger.info("Solicitação web validada | origem=%s | chars=%d", source_type, len(md_content))

        messages = build_script_messages(md_content, extra_instructions)
        return generate_script_from_messages(config, messages)
    except (ConfigError, InputValidationError, LLMServiceError) as exc:
        logger.warning("Falha controlada na interface web: %s", exc)
        return f"⚠️ Não foi possível gerar o roteiro: {exc}"
    except Exception as exc:
        logger.error("Erro inesperado na interface web: %s", type(exc).__name__)
        return "⚠️ Ocorreu uma falha inesperada ao processar sua solicitação."


def build_interface() -> gr.Blocks:
    """Constrói e retorna a interface Gradio."""
    with gr.Blocks(title="Assistente de Roteiros Audiovisuais — P0 Avançado") as demo:
        gr.Markdown("# Assistente de Roteiros Audiovisuais a partir de `.md`")
        gr.Markdown(
            "Envie um arquivo `.md` temático (ou cole o conteúdo em Markdown) e informe "
            "diretrizes opcionais como público-alvo e tempo de vídeo."
        )

        with gr.Row():
            md_file = gr.File(label="Arquivo temático (.md)", file_types=[".md"], type="filepath")
            extra_instructions = gr.Textbox(
                label="Diretrizes adicionais (público-alvo, tempo de vídeo, tom)",
                placeholder="Ex.: Público iniciante em dados, vídeo de até 2 minutos, tom didático.",
                lines=3,
            )

        raw_markdown_text = gr.Textbox(
            label="Ou cole o texto temático (.md) aqui",
            placeholder="# Título do Tema\n\n- Ponto 1...\n- Ponto 2...",
            lines=8,
        )

        submit_btn = gr.Button("Gerar roteiro", variant="primary")
        output_box = gr.Markdown(label="Roteiro gerado")

        submit_btn.click(
            fn=generate_audiovisual_script,
            inputs=[md_file, raw_markdown_text, extra_instructions],
            outputs=output_box,
        )

    return demo


if __name__ == "__main__":
    try:
        initial_cfg = load_config()
        setup_logging(initial_cfg.log_level)
        server_name = initial_cfg.server_name
        server_port = initial_cfg.server_port
    except ConfigError as exc:
        logger.warning("Aviso de configuração na inicialização: %s", exc)
        server_name = "0.0.0.0"
        server_port = 8080

    logger.info("Iniciando interface Gradio em %s:%d", server_name, server_port)
    app = build_interface()
    app.launch(server_name=server_name, server_port=server_port)
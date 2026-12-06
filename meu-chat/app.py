# Dependências instaladas no ambiente virtual isolado (.venv)
import gradio as gr
import openai

# Cliente configurado para falar com o endpoint do Devel via interface compatível com OpenAI
client = openai.OpenAI(
  base_url = 'https://llm-internal.softex:9001/v1',
  api_key = 'anything',
  http_client = openai.DefaultHttpxClient(verify = False),  # Certificado autogerado no ambiente interno exige verify=False
  timeout = 300,  # Espera de até 5 min para respostas mais longas do modelo
)

# Mensagem inicial de apresentação e orientação exibida ao abrir a interface
# Mantém o fluxo como um pseudo-chat focado no problema do usuário
MENSAGEM_INICIAL = (
  'Olá! Serei seu assistente de roteiros para seu trabalho de creator content. '
  'Escreva um tema do conhecimento de interesse, seu público-alvo e o tempo de '
  'vídeo para que eu possa ajudar na elaboração do roteiro.'
)


def montar_prompt_roteiro(question):
  """Monta o prompt instruindo o modelo a atuar como roteirista para creators."""
  return (
    'Você é um assistente de criação de roteiros audiovisuais para creators. '
    'Com base na solicitação do usuário (tema, público-alvo e tempo estimado de vídeo), '
    'estruture um roteiro claro com abertura/gancho, desenvolvimento em tópicos e encerramento.\n\n'
    f'Solicitação do usuário: {question}'
  )


def answer(question, history):
  """Envia a solicitação formatada ao modelo e retorna o texto do roteiro gerado."""
  prompt_pronto = montar_prompt_roteiro(question)
  response = client.chat.completions.create(
    model = 'qwen3.5:9b-q4_K_M',
    messages = [{'role': 'user', 'content': prompt_pronto}]
  )
  return response.choices[0].message.content


# Inicia a interface Gradio populando o Chatbot com a mensagem inicial do assistente
gr.ChatInterface(
  fn = answer,
  title = 'Assistente de Roteiros Audiovisuais — P0 Básico',
  chatbot = gr.Chatbot(
    value = [{'role': 'assistant', 'content': MENSAGEM_INICIAL}],
    show_label = False,
    buttons = []
  )
).launch(
  server_name = '0.0.0.0',  # Permite acesso externo quando rodar dentro do container
  server_port = 8080,  # Porta esperada pelo container no portal
  theme = gr.themes.Soft(),
  footer_links = []
)
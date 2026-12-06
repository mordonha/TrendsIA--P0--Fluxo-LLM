# Instalações via ambiente especifico - ambiente virtual isolado `venv`
import gradio as gr
import openai

# Construção de objeto-cliente para manipulação de API/openai
# API para comunicação com modelos de ML/LLM <> Devel
# Devel possui compatibilidade com a API da openAI
client = openai.OpenAI(
  base_url = 'https://llm-internal.softex:9001/v1',
  api_key = 'anything',
  http_client = openai.DefaultHttpxClient(verify = False), # certificado de API autogerado, exigencia de flag False na conexão
  timeout = 300, # 5min de espera para cobrir respostas demoradas
)

# Função lógica da resposta comunicada ao modelo
def answer(question, history):
  response = client.chat.completions.create(
    model = 'qwen3.5:9b-q4_K_M',
    messages = [{'role': 'user', 'content': question}]
  )
  return response.choices[0].message.content

gr.ChatInterface(
  fn = answer,
  title = 'Chat com a LLM do Devel',
  chatbot = gr.Chatbot(show_label = False, buttons = [])
).launch(
  server_name = '0.0.0.0', # aceita conexões de fora do container
  server_port = 8080, # porta do Container
  theme = gr.themes.Soft(),
  footer_links = []
)
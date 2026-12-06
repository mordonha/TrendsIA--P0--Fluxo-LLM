# Gerador de Roteiros Audiovisuais com LLM — P0 (Nível Básico)

Aplicação em Python que integra um Modelo de Linguagem (LLM) por meio de interface programática para transformar informações extraídas de textos temáticos em um roteiro estruturado para gravação de conteúdo audiovisual.

> **Tag da etapa:** `p0-basico`

---

## 1. Problema e Objetivo

- **Pergunta motriz:** _Como fazer um modelo de linguagem resolver um problema real, do zero, sem depender de um tutorial passo a passo?_
- **Problema:** Organizar e adaptar informações de textos temáticos em um formato prático para gravação de vídeos ou áudios.
- **Solução (Nível Básico):** Primeiro fluxo funcional da aplicação em Python conectada ao servidor LLM institucional (`qwen3.5:9b-q4_K_M`) via API compatível com OpenAI (`openai` SDK), empacotada para execução local ou via container Docker no ambiente da capacitação.

---

## 2. Estrutura Atual do Repositório

```text
TrendsAI--Fluxo-LLM/
├── meu-chat/
│   ├── app.py              # Aplicação Python com cliente OpenAI e interface Gradio
│   ├── Dockerfile          # Definição da imagem Docker para execução no ambiente Devel
│   └── requirements.txt    # Dependências declaradas do projeto (gradio, openai)
├── .gitignore              # Exclusão de ambientes virtuais (.venv) e artefatos pesados (*.tar)
├── LICENSE                 # Licença do projeto
└── README.md               # Documentação do projeto
```

_(Nota: Na evolução para o Nível Intermediário, o código será modularizado em componentes com responsabilidades separadas — entrada, configuração, preparação do prompt, chamada ao modelo e tratamento da resposta — além de tratamento explícito de erros.)_

---

## 3. Pré-requisitos e Dependências

- Python 3.12+ (ou Docker para execução em container)
- Acesso à rede interna onde o servidor LLM está hospedado (`https://llm-internal.softex:9001/v1`)
- Bibliotecas Python declaradas em `requirements.txt`:
  - `gradio==6.32.0`
  - `openai==3.50.0`

---

## 4. Instalação e Execução

### Opção A — Execução local com ambiente virtual (`venv`)

```bash
# 1. Acesse a pasta da aplicação
cd meu-chat

# 2. Crie e ative o ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Linux/macOS/WSL
# source .venv/Scripts/activate  # Git Bash (Windows)

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute a aplicação
python app.py
```

Após iniciar, a interface ficará disponível localmente em `http://localhost:8080`.

### Opção B — Execução via Docker (Devel LLM Portal)

```bash
# 1. Acesse a pasta da aplicação
cd meu-chat

# 2. Gere a imagem Docker
docker build -t seuidentificador:latest .

# 3. Exporte a imagem para arquivo .tar (não versionar no Git)
docker save --output seuidentificador.tar seuidentificador:latest
```

No portal da plataforma (`Devel LLM Portal`), envie o arquivo `.tar` informando a porta interna `8080` e inicie o container.

---

## 5. Como Usar (Exemplo Básico)

1. Abra a interface da aplicação no navegador.
2. Envie um texto temático acompanhado da solicitação de roteirização, por exemplo:
   > _"Extraia as principais ideias do texto abaixo e organize um roteiro para gravação de conteúdo audiovisual com abertura, tópicos principais e encerramento: [cole aqui o texto temático]"_
3. A aplicação encaminha a solicitação ao modelo `qwen3.5:9b-q4_K_M` e exibe o roteiro estruturado como resposta.

---

## 6. Decisões Técnicas da Etapa Básica

- **Compatibilidade com o ambiente institucional:** Uso do cliente `openai.OpenAI` apontando para o endpoint interno (`https://llm-internal.softex:9001/v1`) com `verify=False` no cliente HTTP devido ao certificado SSL autogerado do servidor da capacitação.
- **Interface de acesso no container:** Adoção do `Gradio` escutando em `0.0.0.0:8080` para permitir acesso via porta publicada no Devel LLM Portal.
- **Controle de artefatos no Git:** Exclusão de arquivos `.tar` via `.gitignore` para manter o repositório leve e dentro dos limites do GitHub.

---

## 7. Checklist do Nível Básico (`p0-basico`)

- [x] Aplicação Python funcional integrada a um LLM via interface programática
- [x] Dependências declaradas (`requirements.txt` / `Dockerfile`)
- [x] Repositório versionado no GitHub
- [ ] Evidência de execução com entrada válida e resposta útil registrada
- [ ] Tag `p0-basico` criada no repositório

---

## 8. Próximos Passos (Evolução Incremental)

- **Nível Intermediário (`p0-intermediario`):** Separar responsabilidades do código, externalizar configurações com `.env.example`, implementar tratamento de erros (entrada vazia, falha de comunicação, timeout, resposta inesperada) e documentar casos de sucesso e falha via Pull Request.
- **Nível Avançado (`p0-avancado`):** Permitir parametrização externa do modelo/geração, registrar logs sem expor dados sensíveis, adicionar testes automatizados sem chamada real à LLM e validar a reprodutibilidade em ambiente limpo.

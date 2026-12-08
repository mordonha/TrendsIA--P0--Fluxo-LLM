# Assistente de Roteiros Audiovisuais com LLM — P0 (Nível Básico)

Aplicação em Python que integra um Modelo de Linguagem (LLM) por meio de interface programática para transformar temas, textos e diretrizes enviados pelo usuário em roteiros estruturados para gravação de conteúdo audiovisual.

> **Branch:** `p0_intermediario` | **Tag da etapa:** `p0-intermediario`

---

## 1. Problema e Objetivo

- **Pergunta motriz:** _Como fazer um modelo de linguagem resolver um problema real, do zero, sem depender de um tutorial passo a passo?_
- **Problema:** Creators e produtores de conteúdo precisam transformar temas de interesse ou textos base em roteiros organizados para gravação, adequando a linguagem ao público-alvo e ao tempo estimado de vídeo.
- **Solução (Nível Básico):** Primeiro fluxo funcional da aplicação em Python conectada ao servidor LLM institucional (`qwen3.5:9b-q4_K_M`) via API compatível com OpenAI (`openai` SDK). Ao abrir a interface (`Gradio`), o assistente já apresenta uma mensagem inicial orientando quais informações enviar (tema, público-alvo e tempo de vídeo) e encapsula a entrada do usuário em um prompt especializado de roteirização.

![p0_basico_screenshoot](resources/p0_basico_screenshoot.png)

- **Solução (Nível Intermediário):**

---

## 2. Estrutura Atual do Repositório

```text
TrendsAI--Fluxo-LLM/
├── meu-chat/
│   ├── amostras/
│   │   └── exemplo_tema.md   # Texto temático de exemplo para teste
│   ├── app.py                # Interface Gradio (upload .md / texto + instruções)
│   ├── cli.py                # Interface via terminal (linha de comando)
│   ├── config.py             # Carregamento e validação de variáveis de ambiente
│   ├── md_loader.py          # Leitura e validação de arquivos .md e texto
│   ├── prompt_builder.py     # Construção do prompt de roteiro audiovisual
│   ├── llm_client.py         # Cliente OpenAI-compatible + tratamento de erros
│   ├── .env.example          # Modelo de variáveis de ambiente
│   ├── Dockerfile            # Empacotamento Docker atualizado
│   └── requirements.txt      # Dependências declaradas
├── .gitignore                # Ignora .env, .venv, *.tar e __pycache__
├──  resources/
│   ├── p0_basico*.png        # Captura de tela de resposta útil do modelo
├── LICENSE
└── README.md
```

_(Nota: Na evolução para o Nível Intermediário, o código será modularizado em arquivos separados por responsabilidade — configuração, leitura de arquivos `.md`, construção de prompt, cliente LLM e interface — além de tratamento explícito de erros.)_

_(Nota: Na evolução para o Nível Avançado, ....)_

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

1. Abra a interface da aplicação no navegador (`Assistente de Roteiros Audiovisuais — P0 Básico`).
2. Leia a mensagem inicial de orientação do assistente e envie uma solicitação informando **tema**, **público-alvo** e **tempo estimado de vídeo** (opcionalmente acompanhada de um texto base), por exemplo:
   > _"Tema: Introdução à qualidade de dados em pipelines analíticos. Público-alvo: iniciantes em engenharia de dados. Tempo de vídeo: 2 minutos."_
3. A função `montar_prompt_roteiro` prepara a instrução de roteirização e `answer` envia a solicitação ao modelo `qwen3.5:9b-q4_K_M`, retornando um roteiro estruturado com:
   - **Abertura / Gancho**
   - **Desenvolvimento em tópicos**
   - **Encerramento**

---

## 6. Decisões Técnicas da Etapa Básica

- **Fluxo orientado sem árvore de decisão:** Uso do parâmetro `value` no `gr.Chatbot` para exibir uma saudação orientadora (`MENSAGEM_INICIAL`) logo na abertura da tela, garantindo que a primeira mensagem com `role: "user"` ocorra apenas após a entrada do usuário.
- **Especialização da entrada via função dedicada (`montar_prompt_roteiro`):** Encapsula a solicitação do usuário com instruções claras de papel e estrutura de roteiro audiovisual, mantendo o `app.py` enxuto e legível em arquivo único nesta etapa.
- **Compatibilidade com o ambiente institucional:** Uso do cliente `openai.OpenAI` apontando para o endpoint interno (`https://llm-internal.softex:9001/v1`) com `verify=False` (certificado SSL autogerado) e `timeout=300` segundos.
- **Interface de acesso no container:** Adoção do `Gradio` escutando em `0.0.0.0:8080` para compatibilidade com o mapeamento de porta do Devel LLM Portal.
- **Controle de artefatos no Git:** Exclusão de arquivos `.tar` e `.venv` via `.gitignore` para manter o repositório limpo e dentro dos limites do GitHub.

---

## 7. Checklist do Nível Básico (`p0-basico`)

- [x] Aplicação Python funcional integrada a um LLM via interface programática
- [x] Prompt especializado e orientação inicial ao usuário implementados no `app.py`
- [x] Dependências declaradas (`requirements.txt` / `Dockerfile`)
- [x] Repositório versionado no GitHub (`p0_basico`)
- [ ] Evidência de execução com entrada válida e resposta útil registrada
- [ ] Tag `p0-basico` criada no repositório

---

## 8. Próximos Passos (Evolução Incremental)

- **Nível Intermediário (`p0-intermediario`):** Modularizar o código por responsabilidades (entrada, leitura de `.md`, configuração, preparação de prompt, cliente LLM e tratamento de resposta), adicionar suporte a entrada de arquivos `.md` e modo CLI, externalizar variáveis com `.env.example`, implementar tratamento de erros e integrar via Pull Request.
- **Nível Avançado (`p0-avancado`):** Permitir parametrização externa do modelo/geração, registrar logs sem expor dados sensíveis, adicionar testes automatizados sem chamada real à LLM e validar a reprodutibilidade em ambiente limpo.

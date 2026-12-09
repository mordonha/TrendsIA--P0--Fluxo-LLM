# Assistente de Roteiros Audiovisuais com LLM — P0 (Nível Avançado)

Aplicação em Python que integra um Modelo de Linguagem (LLM) por meio de interface programática para transformar notas temáticas em Markdown (`.md`) ou texto direto, combinadas a diretrizes do criador, em roteiros estruturados para gravação de conteúdo audiovisual.

> **Branch:** `p0_avancado` | **Tag da etapa:** `p0-avancado`
> **Vídeo de demonstração:** _[Inserir link para o vídeo de demonstração antes da publicação final]_

---

## 1. Problema e Objetivo

- **Pergunta motriz:** _Como fazer um modelo de linguagem resolver um problema real, do zero, sem depender de um tutorial passo a passo?_
- **Problema:** Creators e produtores de conteúdo precisam converter anotações de estudo e textos temáticos (`.md`) em roteiros organizados para gravação, adequando linguagem, estrutura narrativa e duração ao público-alvo.
- **Por que utilizar um LLM:** A extração dos pontos centrais, reorganização didática e adaptação de tom e duração exigem síntese semântica e reescrita contextual — tarefas que não podem ser resolvidas apenas com regras fixas ou expressões regulares.
- **Evolução da Solução:**
  - **Nível Básico (`p0-basico`):** Primeiro fluxo funcional em `app.py` conectado ao servidor LLM institucional (`qwen3.5:9b-q4_K_M`) via API compatível com OpenAI (`openai` SDK) e interface `Gradio`.
  - **Nível Intermediário (`p0-intermediario`):** Modularização completa por responsabilidades (`config.py`, `md_loader.py`, `prompt_builder.py`, `llm_client.py`, `cli.py` e `app.py`), suporte nativo a leitura/validação de arquivos `.md`, dualidade de interfaces (**Web via Gradio** e **Terminal via CLI**), externalização de configurações (`.env.example`) e tratamento controlado de erros.
  - **Nível Avançado (`p0-avancado`):** Parametrização externa de geração (`LLM_MAX_TOKENS`, `LLM_TEMPERATURE`, `LLM_TOP_P`) e comportamento (`LOG_LEVEL`) sem alterar o núcleo da aplicação, registro centralizado de logs seguros com mascaramento automático de segredos (`logging_setup.py`), suíte de testes automatizados sem chamadas reais ao LLM (`pytest`), validação em ambiente limpo e documentação de entrega consolidada (`RELATORIO_EXECUCAO.md`).

---

## 2. Estrutura do Repositório

```text
TrendsAI--Fluxo-LLM/
├── meu-chat/
│   ├── amostras/
│   │   └── exemplo_tema.md          # Nota temática em Markdown de exemplo para testes
│   ├── tests/
│   │   ├── test_cli_and_logging.py  # Testes de fluxo CLI e mascaramento de segredos em logs
│   │   ├── test_config.py           # Testes de validação de variáveis e parâmetros externos
│   │   ├── test_llm_client.py       # Testes do cliente LLM com respostas/erros simulados
│   │   ├── test_md_loader.py        # Testes de leitura e validação de arquivos .md
│   │   └── test_prompt_builder.py   # Testes de montagem estruturada das mensagens
│   ├── app.py                       # Interface web Gradio (upload .md / texto + diretrizes)
│   ├── cli.py                       # Interface via terminal (linha de comando com argparse)
│   ├── config.py                    # Carregamento e validação de variáveis de ambiente (.env)
│   ├── logging_setup.py             # Configuração centralizada de logs e filtro de segredos
│   ├── md_loader.py                 # Leitura e validação de arquivos .md e texto direto
│   ├── prompt_builder.py            # Construção das mensagens estruturadas (system + user)
│   ├── llm_client.py                # Cliente OpenAI-compatible e tratamento controlado de falhas
│   ├── .env.example                 # Modelo de configuração de ambiente e geração
│   ├── Dockerfile                   # Definição da imagem Docker (linux/amd64) para o portal Devel
│   └── requirements.txt             # Fonte da verdade das dependências Python (app + testes)
├── resources/
│   ├── p0_basico*.png               # Capturas de evidência do Nível Básico
│   ├── p0_intermediario*.png        # Capturas de evidência do Nível Intermediário
│   └── p0_avancado*.png             # Capturas de evidência do Nível Avançado (parâmetros e logs)
├── .gitignore                       # Ignora .env, .venv, *.tar, .pytest_cache e __pycache__
├── LICENSE                          # Licença do projeto
├── README.md                        # Documentação principal
└── RELATORIO_EXECUCAO.md            # Relatório técnico de evolução, decisões, testes e reflexão
```

---

## 3. Arquitetura e Fluxo de Execução entre os Módulos

A solução foi dividida em componentes desacoplados para que tanto a interface web (`app.py`) quanto a interface de linha de comando (`cli.py`) compartilhem exatamente a mesma regra de negócio, parametrização, logging e tratamento de erros:

```text
                    ┌──────────────────┐      ┌──────────────────┐
                    │   Interface Web  │      │  Interface CLI   │
                    │     (app.py)     │      │     (cli.py)     │
                    └────────┬─────────┘      └────────┬─────────┘
                             │                         │
                             └────────────┬────────────┘
                                          ▼
                             ┌─────────────────────────┐
                             │  config.py + logging    │
                             │ Valida .env, parâmetros │
                             │ e mascara segredos      │
                             └────────────┬────────────┘
                                          ▼
                             ┌─────────────────────────┐
                             │      md_loader.py       │
                             │ Valida extensão (.md) e │
                             │ extrai conteúdo textual │
                             └────────────┬────────────┘
                                          ▼
                             ┌─────────────────────────┐
                             │    prompt_builder.py    │
                             │ Monta mensagens system  │
                             │ e user com diretrizes   │
                             └────────────┬────────────┘
                                          ▼
                             ┌─────────────────────────┐
                             │      llm_client.py      │
                             │ Envia payload opcional, │
                             │ trata erros e respostas │
                             └────────────┬────────────┘
                                          ▼
                             ┌─────────────────────────┐
                             │       Modelo LLM        │
                             │  (Institucional / API)  │
                             └────────────┬────────────┘
                                          ▼
                             Roteiro Audiovisual Estruturado
```

### Papel de cada módulo `.py`

| Módulo              | Responsabilidade na Solução                                                                                                                                                                                                                                                                                                |
| :------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `config.py`         | Carrega variáveis de ambiente (via `os.getenv` e `python-dotenv`), valida obrigatoriedade (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`), tipos e faixas dos parâmetros opcionais (`LLM_TIMEOUT`, `LLM_MAX_TOKENS`, `LLM_TEMPERATURE`, `LLM_TOP_P`, `LOG_LEVEL`, `GRADIO_SERVER_PORT`), lançando `ConfigError` se inválidos. |
| `logging_setup.py`  | Configura o logger central (`trendsai_fluxo_llm`) direcionado a `stderr` e aplica `_SensitiveDataFilter` para substituir padrões como `api_key=...`, `token=...` ou `authorization=...` por `[REDACTED]`.                                                                                                                  |
| `md_loader.py`      | Recebe o caminho de um arquivo `.md` (ou texto direto de fallback), verifica existência, extensão `.md` e conteúdo não vazio, lançando `InputValidationError` quando inválido.                                                                                                                                             |
| `prompt_builder.py` | Combina o `SYSTEM_PROMPT` (papel de roteirista audiovisual) com o conteúdo Markdown extraído e as diretrizes opcionais do usuário (público-alvo, duração, tom), estruturando a lista de mensagens `[{"role": "system", ...}, {"role": "user", ...}]`.                                                                      |
| `llm_client.py`     | Instancia o cliente HTTP (`httpx`) e `openai.OpenAI`, repassa parâmetros opcionais de geração apenas quando configurados, registra métricas seguras de execução (modelo, caracteres e latência) e converte falhas de autenticação, timeout, conexão, status HTTP ou respostas vazias em `LLMServiceError`.                 |
| `cli.py`            | Ponto de entrada via terminal (`argparse`). Orquestra o fluxo completo (`config` → `md_loader` → `prompt_builder` → `llm_client`), permite salvar a saída em arquivo `.md` (`-o`) e encerra com códigos de saída padronizados (`0` sucesso, `1` erro controlado).                                                          |
| `app.py`            | Ponto de entrada da interface web (`Gradio`). Permite upload de arquivo `.md` ou colagem de texto, exibe o roteiro formatado em Markdown e apresenta avisos amigáveis quando ocorrem exceções controladas.                                                                                                                 |

---

## 4. Pré-requisitos e Dependências

- **Python 3.12+** (para execução local em ambiente virtual) ou **Docker** (para empacotamento e execução no Devel LLM Portal).
- **Acesso a um endpoint compatível com OpenAI:**
  - _Ambiente institucional (container no Devel LLM Portal):_ `https://llm-internal.softex:9001/v1` com o modelo `qwen3.5:9b-q4_K_M`.
  - _Ambiente local externo (opcional para testes via CLI):_ qualquer endpoint compatível com o padrão OpenAI (como a API do Gemini via Google AI Studio), bastando ajustar as variáveis no `.env` local.
- **Dependências declaradas em `meu-chat/requirements.txt`:**
  - `gradio==6.32.0`
  - `openai==3.50.0`
  - `httpx`
  - `python-dotenv`
  - `pytest`

---

## 5. Instalação e Configuração

### 5.1. Preparação do ambiente virtual (`venv`)

```bash
# 1. Acesse a pasta da aplicação
cd meu-chat

# 2. Crie o ambiente virtual
python -m venv .venv

# 3. Ative o ambiente virtual
source .venv/bin/activate        # Linux / macOS / WSL
# source .venv/Scripts/activate  # Git Bash (Windows)

# 4. Instale as dependências
pip install -r requirements.txt

# (Para sair do ambiente virtual ao finalizar, execute: deactivate)
```

### 5.2. Configuração das variáveis de ambiente (`.env`)

Copie o arquivo modelo `.env.example` para `.env` dentro de `meu-chat/` (o arquivo `.env` está listado no `.gitignore` e **nunca** deve ser versionado):

```bash
cp .env.example .env
```

Conteúdo padrão do `.env.example`:

```env
LLM_BASE_URL=[https://llm-internal.softex:9001/v1](https://llm-internal.softex:9001/v1)
LLM_API_KEY=anything
LLM_MODEL=qwen3.5:9b-q4_K_M
LLM_TIMEOUT=300
LLM_VERIFY_SSL=false

# Parâmetros opcionais de geração e comportamento (Nível Avançado)
# Deixe em branco para usar o padrão do modelo/servidor
LLM_MAX_TOKENS=
LLM_TEMPERATURE=
LLM_TOP_P=
LOG_LEVEL=INFO

GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=8080
```

> **Nota para testes locais fora da rede institucional:** O host `llm-internal.softex` é acessível apenas de dentro do container no Devel LLM Portal. Para testar o `cli.py` localmente na sua máquina, altere `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` e `LLM_VERIFY_SSL=true` no seu `.env` local apontando para um endpoint compatível com OpenAI (ex.: Google AI Studio / Gemini).

---

## 6. Execução da Aplicação e dos Testes

### Opção A — Testes Automatizados (Sem Chamada Real ao LLM)

Com o ambiente virtual `.venv` ativado dentro de `meu-chat/`:

```bash
python -m pytest -v
```

A suíte executa **27 testes unitários e de integração local** (`tests/`) validando configuração, limites de parâmetros, leitura de `.md`, montagem de prompts, simulações de resposta/erro do cliente LLM e mascaramento de segredos nos logs — sem realizar nenhuma requisição de rede.

### Opção B — Execução via Terminal (`cli.py`)

```bash
# Gerar roteiro a partir de um arquivo .md e exibir no terminal
python cli.py -a amostras/exemplo_tema.md -i "Público iniciante, vídeo de 2 minutos"

# Ajustar parâmetros externos de geração e nível de log sem alterar o código
LLM_TEMPERATURE="0.4" LLM_MAX_TOKENS="1200" LOG_LEVEL="DEBUG" \
  python cli.py -a amostras/exemplo_tema.md -i "Tom direto, 1 minuto"

# Gerar roteiro e salvar a saída em um novo arquivo .md
python cli.py -a amostras/exemplo_tema.md -i "Tom didático, 90 segundos" -o saida_roteiro.md

# Gerar roteiro passando texto direto (sem arquivo)
python cli.py -t "# Qualidade de Dados\n- Completude\n- Consistência" -i "Vídeo curto de 1 minuto"
```

### Opção C — Execução via Interface Web (`app.py`)

```bash
python app.py
```

Acesse no navegador: `http://localhost:8080`.

### Opção D — Empacotamento e Execução via Docker (Devel LLM Portal)

```bash
# 1. Na pasta meu-chat, gere a imagem para linux/amd64
cd meu-chat
docker build --platform linux/amd64 -t seuidentificador:latest .

# 2. Exporte a imagem para arquivo .tar (ignorado pelo Git via .gitignore)
docker save --platform linux/amd64 -o seuidentificador.tar seuidentificador:latest
```

No **Devel LLM Portal**:

1. Envie o arquivo `.tar` gerado.
2. Informe a **Porta do container:** `8080`.
3. Preencha o campo **Variáveis de ambiente** com as chaves desejadas do `.env.example`.

---

## 7. Exemplos de Entrada, Saída e Tratamento de Erros

### Exemplo de Entrada (`amostras/exemplo_tema.md`)

```markdown
# Comandos Básicos de Navegação no Terminal Bash

- `pwd`: mostra o diretório atual em que o usuário está.
- `whoami`: exibe o nome do usuário logado na sessão.
- `ls` e `ls -a`: listam arquivos visíveis e ocultos do diretório.
- `cd`: permite navegar entre pastas (`/`, `~`, `..`, `../..`).
```

**Comando executado com parametrização externa:**

```bash
LLM_TEMPERATURE="0.4" LLM_MAX_TOKENS="1200" python cli.py -a amostras/exemplo_tema.md -i "Tom direto, 1 minuto"
```

### Exemplo de Saída Gerada (Trecho)

```markdown
# Roteiro de Vídeo: Navegação e Exploração no Bash

**Duração estimada:** ~1 minuto
**Tom:** Direto, técnico e dinâmico

---

### 1. Abertura / Gancho (00:00 - 00:10)

- **Apoio Visual:** Creator em tela ou gravação de tela cheia abrindo um terminal limpo (Bash/WSL/Git Bash). Surge na tela o título: **"Cheatsheet: Navegação no Bash"**.
- **Sugestão de Fala:**
  _"Quer dominar o fluxo de navegação no Bash sem enrolação? Veja os comandos essenciais para se localizar e mover diretórios no Unix, Linux, WSL ou Git Bash."_
```

### Cenários de Falha Controlada e Segurança Validados

| Cenário Testado                  | Comando / Ação                                                                       | Comportamento Obtido                                                                                      |
| :------------------------------- | :----------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------- |
| **Entrada vazia**                | `python cli.py`                                                                      | Encerra com código `1`: `Erro: Entrada vazia: informe um arquivo .md ou escreva um texto temático.`       |
| **Arquivo `.md` inexistente**    | `python cli.py -a amostras/nao_existe.md`                                            | Encerra com código `1`: `Erro: Arquivo não encontrado: 'amostras/nao_existe.md'.`                         |
| **Extensão inválida**            | `python cli.py -a requirements.txt`                                                  | Encerra com código `1`: `Erro: Extensão inválida ('.txt'). Envie um arquivo .md.`                         |
| **Credencial ausente**           | `LLM_API_KEY="" python cli.py -a amostras/exemplo_tema.md`                           | Encerra com código `1`: `Erro: Credencial ausente: defina LLM_API_KEY no ambiente ou arquivo .env.`       |
| **Parâmetro fora da faixa**      | `LLM_TEMPERATURE="3.5" python cli.py -a amostras/exemplo_tema.md`                    | Encerra com código `1`: `Erro: LLM_TEMPERATURE fora do intervalo permitido (0.0 a 2.0): recebido '3.5'.`  |
| **Falha de comunicação / host**  | `LLM_BASE_URL="https://127.0.0.1:9999/v1" python cli.py -a amostras/exemplo_tema.md` | Encerra com código `1`: `Erro: Falha de comunicação com o servidor LLM. Verifique a rede e LLM_BASE_URL.` |
| **Proteção de segredos em logs** | Emissão de log contendo `api_key=...` / `token=...`                                  | Filtro mascara automaticamente os valores para `[REDACTED]` antes da escrita em `stderr`.                 |
| **Resposta vazia do modelo**     | Envio de arquivo `.md` muito extenso ao modelo institucional                         | Interceptado por `llm_client.py`: `Erro: O modelo retornou uma resposta vazia.`                           |

---

## 8. Limitações Conhecidas

- **Sensibilidade ao tamanho de arquivos `.md` muito grandes no modelo institucional:** Ao submeter notas Markdown muito extensas ao modelo `qwen3.5:9b-q4_K_M` no ambiente institucional, o servidor pode retornar conteúdo vazio (`message.content` vazio), o que é capturado de forma controlada pelo `llm_client.py` (`O modelo retornou uma resposta vazia.`). A aplicação apresenta excelente desempenho e aderência estrutural quando alimentada com **notas `.md` enxutas e objetivas** (resumos de tópicos, fichas de estudo ou seções delimitadas).
- **Acesso ao servidor LLM institucional:** O endpoint `https://llm-internal.softex:9001/v1` é restrito à rede interna dos containers hospedados no Devel LLM Portal; execuções locais via CLI fora do portal exigem apontar `LLM_BASE_URL` para uma API compatível acessível externamente.
- **Ausência de histórico conversacional persistente:** Cada geração de roteiro é tratada como uma requisição independente (`system` + `user`), sem memória entre execuções sucessivas.

---

## 9. Evidências de Execução

- **Nível Básico (`p0-basico`):**
  ![Evidência Nível Básico](resources/p0_basico_screenshoot.png)
- **Nível Intermediário (`p0-intermediario`) — Interface Web e CLI:**
  ![Evidência Nível Intermediário Web](resources/p0_intermediario_screenshoot.png)
  ![Evidência Nível Intermediário CLI](resources/p0_intermediraio_cli.png)
  ![Evidência Falhas Controladas CLI](resources/p0_intermediario_cli_falhas_controladas.png)
- **Nível Avançado (`p0-avancado`) — Parametrização Externa e Logging Seguro:**
  ![Evidência Nível Avançado Parametrização](resources/p0_avancado_cli.png)
  ![Evidência Nível Avançado Logging](resources/p0_avancado_cli_logging.png)

---

## 10. Checklist de Evolução

### Nível Básico (`p0-basico`) — Concluído

- [x] Aplicação Python funcional integrada a um LLM via interface programática
- [x] Dependências declaradas (`requirements.txt` e `Dockerfile`)
- [x] Evidência de execução registrada e tag `p0-basico` publicada

### Nível Intermediário (`p0-intermediario`) — Concluído

- [x] Separação de responsabilidades (`config.py`, `md_loader.py`, `prompt_builder.py`, `llm_client.py`, `cli.py`, `app.py`)
- [x] Suporte a entrada via arquivo `.md` (Web e CLI)
- [x] Externalização de configurações via `.env.example` e proteção de segredos no `.gitignore`
- [x] Tratamento controlado de erros (entrada, configuração, credencial, rede, timeout e resposta vazia)
- [x] Pull Request de `p0_intermediario` integrado à `main` e tag `p0-intermediario` publicada

### Nível Avançado (`p0-avancado`) — Em conclusão

- [x] Parametrização externa de geração (`LLM_MAX_TOKENS`, `LLM_TEMPERATURE`, `LLM_TOP_P`) e comportamento (`LOG_LEVEL`) sem alterar o núcleo
- [x] Registro de logs estruturados sem expor chaves, tokens ou dados sensíveis (`logging_setup.py`)
- [x] Suíte de 27 testes automatizados executáveis sem chamada real ao LLM (`python -m pytest -v`)
- [x] Validação completa em ambiente limpo seguindo apenas este `README.md`, entrega do `RELATORIO_EXECUCAO.md` e publicação da tag `p0-avancado`

# Gerador de Roteiros Audiovisuais a partir de Textos Temáticos

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Projeto PBL P0 — Primeiro Ciclo de Desenvolvimento com IA (LLM)**

Aplicação em Python que utiliza a interface programática de um Modelo de Linguagem Grande (LLM) para extrair os pontos-chave de textos temáticos em Markdown (`.md`) e transformá-los em um roteiro estruturado pronto para gravação de conteúdo audiovisual.

---

## 1. Problema e Solução

- **Problema:** Anotações de estudo, artigos e textos temáticos costumam ser densos e lineares, exigindo esforço manual de síntese e adaptação de linguagem antes de serem gravados em vídeo ou áudio.
- **Pergunta motriz:** _Como fazer um modelo de linguagem resolver um problema real, do zero, sem depender de um tutorial passo a passo?_
- **Solução proposta:** Uma aplicação Python reprodutível que lê arquivos de texto temático (`.md`), envia o conteúdo via requisição programática (HTTP/JSON) para o serviço de LLM configurado no ambiente, processa a resposta e entrega um roteiro organizado com gancho de abertura, blocos de desenvolvimento e encerramento.

---

## 2. Arquitetura e Fluxo da Solução

```text
[Arquivo .md (ex: amostras/notas.md)]
        │
        ▼
[Leitura e Validação em Python]  ──► Verifica existência, extensão .md e conteúdo não vazio
        │
        ▼
[Interface Programática LLM]     ──► Requisição POST (/api/generate) via variáveis de ambiente
        │
        ▼
[Processamento e Saída]          ──► Extração do texto gerado e exibição/salvamento do roteiro
```

### Destaques Técnicos

- **Comunicação programática desacoplada:** Uso da biblioteca `requests` para envio de _payload_ JSON ao servidor LLM (`OLLAMA_HOST`), sem dependência de interfaces manuais de chat.
- **Configuração segura via variáveis de ambiente:** Endpoints, modelo utilizado e verificação SSL são controlados por variáveis de ambiente (`.env` ou configuração do container), evitando dados sensíveis ou URLs rígidas no código.
- **Preparação para empacotamento (Docker):** Estrutura pensada para execução local e posterior empacotamento em container no ambiente institucional (`Devel LLM Portal`), respeitando comunicação HTTPS interna e armazenamento persistente em `/persistent` quando aplicável.

---

## 3. Estrutura Esperada do Repositório

```text
.
├── amostras/
│   └── notas.md              # Texto temático de exemplo para entrada
├── src/
│   ├── __init__.py
│   ├── loader.py             # Leitura e validação dos arquivos .md
│   ├── llm_client.py         # Comunicação programática com o servidor LLM
│   └── main.py               # Ponto de entrada e orquestração da aplicação
├── tests/
│   └── test_fluxo.py         # Testes de cenários de sucesso e falha
├── .env.example              # Modelo de variáveis de ambiente necessárias
├── .gitignore                # Exclusão de .env, __pycache__, .tar, etc.
├── Dockerfile                # Empacotamento da aplicação para o portal LLM
├── requirements.txt          # Dependências do projeto (ex: requests)
└── README.md                 # Documentação do projeto
```

_(Nota: Na fase inicial/núcleo básico, a lógica pode estar concentrada em um único script `main.py` antes da modularização em `src/`.)_

---

## 4. Como Configurar e Executar

### Pré-requisitos

- Python 3.10 ou superior
- Acesso ao endpoint do servidor LLM (local ou ambiente institucional)
- Docker (opcional, necessário apenas para empacotamento e envio ao Devel LLM Portal)

### Instalação Local

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd <nome-do-repositorio>

# 2. Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/macOS/WSL
# .venv\Scripts\activate   # Windows

# 3. Instale as dependências
pip install -r requirements.txt
```

### Configuração de Ambiente

Crie um arquivo `.env` na raiz do projeto (ou exporte as variáveis diretamente no terminal) tomando como base o `.env.example`:

```env
OLLAMA_HOST=https://llm-internal.softex:9001
LLM_MODEL=qwen3.5
LLM_VERIFY_SSL=false
PASTA_TEXTOS_MD=./amostras
ARQUIVO_AMOSTRA_MD=notas.md
```

### Execução

```bash
python src/main.py
```

---

## 5. Exemplo de Entrada e Roteiro Esperado

### Entrada (`amostras/notas.md`)

> Notas resumidas sobre o impacto da qualidade de dados em pipelines analíticos, destacando validação na ingestão, contratos de dados e monitoramento de falhas silenciosas.

### Saída Esperada (Roteiro Gerado)

```markdown
# Roteiro de Gravação — Por que Dados Silenciosamente Errados Custam Caro?

## 1. Abertura / Gancho (0:00 - 0:20)

- **Fala:** "O maior problema de um pipeline de dados não é quando ele quebra — é quando ele continua rodando e entregando números errados sem ninguém perceber."
- **Apoio visual:** Corte direto para câmera + texto na tela: _"Falha silenciosa ≠ Pipeline saudável"_.

## 2. Desenvolvimento (0:20 - 1:30)

- **Tópico 1 — Validação na entrada:** Explicar como checagens de esquema e tipos evitam que dados corrompidos avancem nas camadas analíticas.
- **Tópico 2 — Contratos de dados:** Mostrar o papel do alinhamento entre quem produz e quem consome o dado.
- **Tópico 3 — Monitoramento contínuo:** Destacar alertas de volume, nulos e anomalias antes do consumo em dashboards executivos.

## 3. Fechamento / Chamada para Ação (1:30 - 1:50)

- **Fala:** "Antes de criar novas métricas, garanta que a base seja confiável. Qual validação você considera indispensável nos seus pipelines?"
```

---

## 6. Roadmap de Evolução (Etapas do PBL)

- [x] **Definição do problema:** Transformar informações extraídas de textos temáticos em roteiro audiovisual.
- [ ] **Nível Básico (Núcleo funcional):** Script Python lendo `amostras/notas.md`, enviando prompt à LLM via API e exibindo o roteiro no terminal.
- [ ] **Nível Intermediário (Organização e resiliência):** Modularização (`loader`, `llm_client`, `main`), tratamento robusto de exceções (arquivo ausente/vazio, timeout, erro HTTP) e parametrização via CLI/variáveis.
- [ ] **Nível Avançado (Reprodutibilidade e entrega):** Documentação completa, evidências de testes (sucesso e falha), empacotamento Docker e declaração de uso de ferramentas de IA.

---

## 7. Testes e Evidências

Tabela de acompanhamento para validação dos cenários de sucesso e de falha exigidos no projeto:

| Cenário                              | Entrada / Condição                         | Comportamento Esperado                                  | Status   |
| :----------------------------------- | :----------------------------------------- | :------------------------------------------------------ | :------- |
| **Sucesso — Fluxo padrão**           | `amostras/notas.md` válido e LLM acessível | Retorna roteiro estruturado em Markdown                 | Pendente |
| **Falha — Arquivo inexistente**      | `ARQUIVO_AMOSTRA_MD=inexistente.md`        | Exibe mensagem clara de `FileNotFoundError` sem quebrar | Pendente |
| **Falha — Extensão inválida**        | Arquivo `.txt` ou `.pdf` informado         | Rejeita entrada com `ValueError` explicativo            | Pendente |
| **Falha — Arquivo vazio**            | `notas.md` sem conteúdo                    | Interrompe antes da chamada à API e informa o usuário   | Pendente |
| **Falha — Indisponibilidade da LLM** | `OLLAMA_HOST` inacessível ou timeout       | Captura erro de conexão/HTTP e orienta verificação      | Pendente |

---

## 8. Decisões Técnicas e Uso de IA

### Principais Decisões

- **Padronização de entrada em `.md`:** Facilita a organização hierárquica de anotações e garante leitura limpa em UTF-8.
- **Comunicação síncrona inicial (`stream: false`):** Simplifica o tratamento determinístico da resposta JSON no núcleo funcional da aplicação.
- **Controle de SSL via ambiente (`LLM_VERIFY_SSL=false`):** Permite compatibilidade com o certificado autogerado do servidor interno da capacitação sem alterar o código-fonte.

### Declaração de Uso de Ferramentas de IA

- **Ferramentas utilizadas:** Modelo de linguagem assistente para apoio na estruturação inicial do código Python, revisão do tratamento de exceções e organização da documentação base.
- **Autoria e validação:** A definição do problema-solução, a arquitetura do fluxo, a execução dos testes de sucesso/falha e a validação final dos roteiros gerados foram conduzidas pelo autor do projeto.

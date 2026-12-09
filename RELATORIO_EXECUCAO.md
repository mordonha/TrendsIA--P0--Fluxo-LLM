# Relatório de Execução — P0 (Assistente de Roteiros Audiovisuais com LLM)

**Repositório:** `TrendsAI--Fluxo-LLM`  
**Tags de Entrega:** `p0-basico`, `p0-intermediario`, `p0-avancado`

---

## 1. Evolução por Nível

- **Nível Básico (`p0-basico`):** Construção do primeiro fluxo funcional em `app.py` integrado ao modelo institucional (`qwen3.5:9b-q4_K_M`) via API compatível com OpenAI (`openai` SDK) e interface web em `Gradio`, com dependências declaradas em `requirements.txt` e empacotamento Docker (`linux/amd64`) para execução no portal Devel.
- **Nível Intermediário (`p0-intermediario`):** Refatoração e separação de responsabilidades em módulos independentes (`config.py`, `md_loader.py`, `prompt_builder.py`, `llm_client.py`, `cli.py` e `app.py`), adição de leitura e validação de arquivos `.md`, criação de interface via linha de comando (`cli.py`), externalização de credenciais e parâmetros de conexão (`.env.example` e `.gitignore`) e tratamento controlado de erros de entrada, configuração, credenciais, rede, timeout e resposta vazia.
- **Nível Avançado (`p0-avancado`):** Inclusão de parametrização externa opcional de geração (`LLM_MAX_TOKENS`, `LLM_TEMPERATURE`, `LLM_TOP_P`) e comportamento (`LOG_LEVEL`) sem alterar o núcleo da aplicação, implementação de logging centralizado com filtro de mascaramento de segredos (`logging_setup.py`), criação de suíte com 27 testes automatizados sem chamadas reais ao LLM (`pytest`) e consolidação da documentação técnica para reprodução em ambiente limpo.

---

## 2. Decisões Principais

1. **Separação de núcleo de negócio entre duas interfaces (`cli.py` e `app.py`)**
   - **Decisão tomada:** Desacoplar validação de configuração (`config.py`), leitura de Markdown (`md_loader.py`), montagem de mensagens (`prompt_builder.py`) e comunicação com o modelo (`llm_client.py`), reutilizando-os tanto na interface web (`app.py`) quanto no terminal (`cli.py`).
   - **Alternativa considerada:** Manter toda a lógica concentrada dentro do `app.py` (Gradio) ou duplicar o fluxo de chamada ao LLM em scripts separados.
   - **Justificativa:** Evitou duplicação de regras de validação e tratamento de erros, facilitou a escrita de testes unitários isolados e permitiu validar falhas controladas via códigos de saída no terminal (`0` e `1`) sem depender da subida do servidor web.

2. **Repasse condicional de parâmetros opcionais de geração em `llm_client.py`**
   - **Decisão tomada:** Validar `LLM_MAX_TOKENS`, `LLM_TEMPERATURE` e `LLM_TOP_P` como opcionais em `config.py` (`None` quando vazios) e incluí-los no dicionário enviado a `client.chat.completions.create(**payload)` apenas quando definidos pelo usuário.
   - **Alternativa considerada:** Definir valores numéricos fixos padrão na aplicação e enviá-los em todas as requisições.
   - **Justificativa:** Diferentes endpoints OpenAI-compatible (servidor institucional e APIs externas como Gemini) possuem padrões próprios; enviar apenas parâmetros explicitamente configurados preserva o comportamento nativo do servidor quando omitidos e garante controle externo sem alterar o código-fonte.

3. **Direcionamento de logs para `stderr` com filtro de redação de segredos (`logging_setup.py`)**
   - **Decisão tomada:** Centralizar os logs no logger `trendsai_fluxo_llm` apontando para `sys.stderr`, registrando apenas metadados seguros (origem, contagem de caracteres, modelo e latência) e aplicando uma expressão regular (`_SensitiveDataFilter`) para substituir padrões de `api_key`, `token` e `authorization` por `[REDACTED]`.
   - **Alternativa considerada:** Utilizar `print()` direto no console ou registrar o payload completo das requisições para depuração.
   - **Justificativa:** Enviar logs para `stderr` evita contaminar o roteiro gerado em `stdout` (ou via redirecionamento no CLI), enquanto a redação automática impede vazamento acidental de credenciais ou conteúdo integral do usuário nos registros de execução.

4. **Ajuste na estratégia de execução e captura de logs na suíte `pytest`**
   - **Decisão tomada:** Executar os testes via `python -m pytest -v` dentro do `.venv` e validar o mascaramento de segredos redirecionando o `StreamHandler` do logger da aplicação para um buffer `io.StringIO` em memória no teste.
   - **Alternativa considerada:** Invocar `pytest` globalmente pelo PATH do sistema e capturar saída com `capsys`/`caplog` alterando o stream global para `sys.stderr`.
   - **Justificativa:** Na primeira execução, `pytest` global utilizou o Python do sistema fora do `.venv` sem `meu-chat/` no `sys.path` (`ModuleNotFoundError`), e a alteração direta de `handler.stream = sys.stderr` conflitou com o `LogCaptureHandler` interno do `caplog` (`AttributeError: 'EncodedFile' object has no attribute 'getvalue'`). O uso de `python -m pytest` e `io.StringIO` eliminou ambos os problemas e garantiu isolamento determinístico.

---

## 3. Testes e Resultados

| Teste                                              | Entrada ou situação                                                                                               | Resultado esperado                                                                                 | Resultado obtido                                                                                        |
| :------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------ |
| **Geração via CLI (sucesso)**                      | `python cli.py -a amostras/exemplo_tema.md -i "Público iniciante, vídeo de 2 minutos"`                            | Retorna roteiro estruturado em Markdown (blocos de fala e apoio visual) e encerra com código `0`.  | Roteiro completo gerado com divisões de tempo, fala e apoio visual; saída com código `0`.               |
| **Parametrização externa válida**                  | `LLM_TEMPERATURE="0.4" LLM_MAX_TOKENS="1200" python cli.py -a amostras/exemplo_tema.md -i "Tom direto, 1 minuto"` | Aplica `temperature=0.4` e `max_tokens=1200` no payload e gera roteiro objetivo de ~1 minuto.      | Parâmetros aplicados conforme configurado e roteiro de 1 minuto gerado com sucesso.                     |
| **Logging seguro em `DEBUG`/`INFO`**               | `LOG_LEVEL="DEBUG" python cli.py -a amostras/exemplo_tema.md -i "Público iniciante, 1 minuto"`                    | Registra origem (`arquivo_md`), contagem de caracteres, modelo e duração sem exibir `LLM_API_KEY`. | Logs emitidos em `stderr` (`chars=784`, `chars=2633`, `duracao_ms=56894`) sem exposição de credenciais. |
| **Parâmetro fora da faixa**                        | `LLM_TEMPERATURE="3.5" python cli.py -a amostras/exemplo_tema.md`                                                 | Interrompe antes da chamada ao modelo com `ConfigError` e código de saída `1`.                     | Exibiu `Erro: LLM_TEMPERATURE fora do intervalo permitido (0.0 a 2.0): recebido '3.5'.` e saiu com `1`. |
| **Entrada vazia**                                  | `LOG_LEVEL="INFO" python cli.py` (sem `-a` nem `-t`)                                                              | Bloqueia execução com `InputValidationError`, registra aviso controlado e encerra com código `1`.  | Exibiu `Erro: Entrada vazia: informe um arquivo .md ou escreva um texto temático.` e saiu com `1`.      |
| **Arquivo `.md` inexistente ou extensão inválida** | `python cli.py -a amostras/nao_existe.md` e `python cli.py -a requirements.txt`                                   | Rejeita o arquivo com mensagem clara informando ausência ou extensão inválida (`.txt`).            | Ambas as execuções falharam de forma controlada com orientação explícita e código `1`.                  |
| **Credencial ausente ou falha de rede**            | `LLM_API_KEY=""` ou `LLM_BASE_URL` inacessível (`127.0.0.1:9999`)                                                 | Encerra com `ConfigError` ou `LLMServiceError` amigável sem expor segredos ou stack trace bruto.   | Mensagens controladas exibidas ao usuário e encerramento com código `1`.                                |
| **Suíte automatizada sem LLM real**                | `python -m pytest -v` (27 testes em `tests/`)                                                                     | Executa todos os testes unitários e simulados localmente sem chamadas de rede.                     | `27 passed in 1.82s` cobrindo `config`, `md_loader`, `prompt_builder`, `llm_client`, `cli` e `logging`. |

---

## 4. Falhas e Limitações

1. **Resposta vazia do modelo institucional com arquivos `.md` muito extensos**
   - **O que aconteceu:** Ao submeter arquivos Markdown muito longos ao modelo `qwen3.5:9b-q4_K_M` no servidor institucional, a requisição concluía sem erro HTTP, mas retornava `choices[0].message.content` vazio.
   - **Como foi identificado:** Durante testes práticos de geração com notas extensas no ambiente do portal Devel.
   - **Como foi tratado:** No `llm_client.py`, foi adicionada validação explícita sobre o conteúdo retornado (`if not content or not str(content).strip(): raise LLMServiceError("O modelo retornou uma resposta vazia.")`), evitando que o usuário recebesse uma tela em branco silenciosa, além de orientar no `README.md` o uso de notas `.md` objetivas ou fatiadas por seção.
   - **Por que permanece:** Trata-se de uma restrição de janela/processamento do modelo quantizado hospedado no servidor institucional sobre a qual a aplicação cliente não tem controle direto; a aplicação apenas garante detecção segura e feedback claro.

2. **Restrição de rede do endpoint institucional fora do container Devel**
   - **O que aconteceu:** O host `https://llm-internal.softex:9001/v1` não resolve fora da rede interna do portal Devel.
   - **Como foi identificado:** Ao tentar executar `cli.py` localmente na máquina de desenvolvimento utilizando o `.env` padrão institucional.
   - **Como foi tratado:** A configuração foi externalizada via variáveis de ambiente (`.env`), permitindo apontar `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` e `LLM_VERIFY_SSL=true` para outro endpoint compatível com OpenAI (como a API do Gemini) nos testes locais via CLI.
   - **Por que permanece:** É uma política de isolamento de rede da infraestrutura institucional, contornada adequadamente pela arquitetura agnóstica ao provedor OpenAI-compatible.

---

## 5. Uso de IA no Desenvolvimento

- **Ferramenta utilizada:** Gemini (assistente de IA generativa).
- **Tarefa delegada:** Apoio na estruturação modular do projeto (`config.py`, `md_loader.py`, `prompt_builder.py`, `llm_client.py`, `cli.py`, `logging_setup.py`), criação inicial da suíte de testes automatizados com `pytest` (`monkeypatch` e buffers em memória) e revisão da documentação (`README.md` e `RELATORIO_EXECUCAO.md`).
- **Resultado aproveitado:** Estrutura dos módulos desacoplados, validação tipada de variáveis de ambiente, filtro regex para redação de segredos nos logs e casos de teste parametrizados para validação de configuração e simulação de erros da API OpenAI.
- **Correções e adaptações realizadas:**
  - Ajuste da invocação de testes para `python -m pytest -v` após identificar `ModuleNotFoundError` ao rodar `pytest` global fora do `.venv`.
  - Refatoração do teste `test_logging_redacts_secret_patterns` (substituindo o redirecionamento direto para `sys.stderr` por `io.StringIO`) após identificar conflito com o `caplog` do `pytest` (`AttributeError: 'EncodedFile' object has no attribute 'getvalue'`).
  - Inclusão de tratamento específico para resposta vazia (`message.content` vazio) após observar esse comportamento real no modelo `qwen3.5:9b-q4_K_M` com arquivos `.md` extensos.
- **Forma de verificação:** Execução local da suíte automatizada (`python -m pytest -v`), testes manuais no terminal (`cli.py`) com variáveis válidas e inválidas, inspeção visual dos logs em `stderr` e validação da aplicação empacotada via Docker no Devel LLM Portal.

---

## 6. Reflexão Final

- **Principal aprendizado:** Construir uma aplicação confiável com LLMs depende menos da complexidade do prompt e muito mais da engenharia ao redor da chamada — validação rigorosa de entradas e configurações, tratamento explícito de falhas externas, observabilidade segura sem vazamento de credenciais e testes automatizados determinísticos.
- **Competência mais desenvolvida:** Arquitetura modular e reprodutibilidade de software em Python, conectando variáveis de ambiente, controle de fluxo entre CLI e interface web, logging sanitizado e testes unitários desacoplados da rede.
- **Aspecto que ainda precisa ser aprimorado:** Implementar fragmentação automática (_chunking_) ou sumarização em etapas para arquivos Markdown muito extensos, permitindo processar documentos longos sem esbarrar em respostas vazias ou limites de contexto dos modelos menores.

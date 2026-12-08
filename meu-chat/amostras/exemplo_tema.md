# Bash Cheatsheet — Referência Rápida

> Cheatsheet enxuto de **Bash** (Unix/Linux, WSL e Git Bash) baseado nas notas de estudo, com foco em fluxo de trabalho no terminal e eliminação de redundâncias.

---

## 1. Navegação e exploração

- `pwd` — exibe o caminho absoluto do diretório atual.
- `whoami` — exibe o usuário autenticado na sessão atual
- `cd <dir>` — entra no diretório (caminho relativo ou absoluto a partir de `/`)
- `cd /` — vai para a raiz do sistema de arquivos
- `cd ~` — vai para o diretório _home_ do usuário atual
- `cd ..` / `cd ../..` — sobe um ou múltiplos níveis na hierarquia de diretórios
- `ls` — lista os itens visíveis do diretório atual
- `<comando> -a` (ex.: `ls -a`) — inclui arquivos e diretórios ocultos (prefixo `.`, além de `.` e `..` no `ls -a`)

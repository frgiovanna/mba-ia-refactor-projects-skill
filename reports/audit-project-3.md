# Architecture Audit Report — Projeto 3

- Projeto: `task-manager-api`
- Stack: Python 3 / Flask (requirements declara Flask 3.0.0), Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.x.
- Domínio: API de tarefas, usuários, categorias e relatórios.
- Arquivos-fonte inspecionados: 15 módulos Python originais (inclui os `__init__.py` de models/routes/services/utils); README e requirements como contexto.
- Arquitetura atual: separa models/routes/services/utils, mas routes fazem queries, regras e serialização; services incompletos.
- Persistência: SQLite via Flask-SQLAlchemy.

## Resumo
| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| 3 | 3 | 3 | 2 | 11 |

## Findings

### [CRITICAL] Senha serializada na API e hash MD5
- **Local:** `models/user.py:16-29`
- **Evidência:** `to_dict` inclui coluna `password` (linha 21); `set_password` usa MD5 puro (linha 29).
- **Problema e impacto:** qualquer endpoint que serialize usuário pode vazar hash; MD5 é inadequado para senha.
- **Recomendação:** excluir sempre o hash de DTOs e usar scrypt/Argon2id/bcrypt via biblioteca mantida; atualizar hashes no login.

### [CRITICAL] Credencial hardcoded e token falso previsível
- **Local:** `app.py:11-13`; `routes/user_routes.py:205-209`
- **Evidência:** SECRET_KEY literal e login responde `fake-jwt-token-<id>` sem assinatura/expiração.
- **Problema e impacto:** segredos previsíveis e clientes podem tratar token forjável como autenticação.
- **Recomendação:** segredo por ambiente, token assinado real com expiração ou não emitir token até implementar auth.

### [CRITICAL] Validação de role permite elevação de privilégio
- **Local:** `routes/user_routes.py:48-77`
- **Evidência:** criação aceita `role` diretamente do body incluindo `admin` e `manager`.
- **Problema e impacto:** usuário público pode criar conta privilegiada.
- **Recomendação:** role de usuário definida no servidor; fluxo administrativo protegido para promoção.

### [HIGH] Lógica e acesso a dados vivem nas rotas
- **Local:** `routes/task_routes.py:11-293`; `routes/user_routes.py:10-212`; `routes/report_routes.py:12-225`
- **Evidência:** handlers HTTP fazem queries, loops, regras de status/atraso e cálculos.
- **Problema e impacto:** controllers/use cases não estão separados apesar dos diretórios existentes.
- **Recomendação:** manter routes como adaptadores e delegar casos de uso a controllers/services com repositories.

### [HIGH] N+1 e carregamento integral em endpoints
- **Local:** `routes/task_routes.py:11-62`; `routes/report_routes.py:53-65`, `:158-165`
- **Evidência:** busca User/Category por task e tarefas por usuário em loops; `Task.query.all()` para overdue.
- **Problema e impacto:** consultas e memória crescem com volume; risco de latência/DoS.
- **Recomendação:** eager loading/joins, agregações no DB e paginação.

### [HIGH] Exceções amplas escondem falhas e inconsistências
- **Local:** `routes/task_routes.py:62-64`, `:137-138`, `:236-238`; `routes/user_routes.py:130-132`
- **Evidência:** `except:` genérico retorna respostas sem diagnóstico; prints espalhados.
- **Problema e impacto:** bugs tratados como sucesso genérico e transações difíceis de auditar.
- **Recomendação:** erros tipados, rollback e handler central sem detalhes internos.

### [MEDIUM] API deprecated SQLAlchemy `Query.get`
- **Local:** `routes/task_routes.py:42`, `routes/user_routes.py:29`, `routes/report_routes.py:105`
- **Evidência:** chamadas `Model.query.get(id)`.
- **Problema e impacto:** interface legada descontinuada em SQLAlchemy 2.x e removível em evolução futura.
- **Recomendação:** `db.session.get(Model, id)`.

### [MEDIUM] Busca usa `LIKE` com wildcard e sem paginação/escape
- **Local:** `routes/task_routes.py:247-255`
- **Evidência:** entrada é interpolada como padrão `%q%`, retorna todos os resultados.
- **Problema e impacto:** busca ampla pode degradar performance e `%/_` alteram semântica da consulta.
- **Recomendação:** limite/paginação, escape de wildcard e estratégia de busca apropriada.

### [MEDIUM] Validação e tamanho mínimo de senha fracos
- **Local:** `routes/user_routes.py:58-65`, `:115-117`
- **Evidência:** senha mínima de quatro caracteres; validação duplicada em handlers.
- **Problema e impacto:** credenciais fracas e regras inconsistentes.
- **Recomendação:** política de senha apropriada, schema centralizado e limites de request.

### [LOW] Imports mortos e utilitário sem coesão
- **Local:** `utils/helpers.py:1-8`
- **Evidência:** imports de `os`, `json`, `sys`, `math`, `hashlib` sem uso naquele módulo.
- **Problema e impacto:** aumenta ruído e confunde dependências.
- **Recomendação:** remover imports mortos e separar helpers por função.

### [LOW] Magic numbers e duplicação de regras
- **Local:** `routes/report_routes.py:24-28`; `routes/user_routes.py:63`, `:115`; `routes/task_routes.py:284-289`
- **Evidência:** prioridades 1–5, mínimo 4, limite 200 e status repetidos como literais.
- **Problema e impacto:** manutenção inconsistente ao alterar política.
- **Recomendação:** enums/constantes centrais e funções comuns de domínio.

## APIs deprecated
- `Query.get()` do SQLAlchemy: substituir por `db.session.get(Model, id)` (SQLAlchemy 2.x, versão declarada do Flask-SQLAlchemy 3.1.1).

## Limitações e confirmação
- Inspeção estática e versões declaradas em requirements; SQLite é inicializado pelo projeto.
- Fase 3 autorizada pelo pedido do usuário; código ainda não alterado durante a auditoria.

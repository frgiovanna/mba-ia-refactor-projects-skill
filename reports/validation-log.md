# Registro de validação

Execução das fases do `refactor-arch` no Codex e smoke checks com estado temporário. As dependências foram instaladas em ambientes temporários fora dos projetos; nenhum banco de teste foi mantido no repositório.

## Fase 1 — detecção registrada

| Projeto | Linguagem/framework | Domínio e persistência | Arquivos originais inspecionados |
|---|---|---|---:|
| 1 | Python 3.9 / Flask 3.1.1 | E-commerce; SQLite | 4 módulos Python + requirements/README |
| 2 | Node.js 26.4 / Express 4.18.2 | LMS/checkout; SQLite | 3 arquivos JS + package.json |
| 3 | Python 3.9 / Flask 3.0.0, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.58 | Task Manager; SQLite | 15 módulos Python originais incluindo `__init__.py` |

## Fase 2 — auditoria

- Relatórios: `audit-project-1.md`, `audit-project-2.md`, `audit-project-3.md`.
- Contagens: projeto 1 = 4 CRITICAL, 3 HIGH, 2 MEDIUM, 2 LOW; projeto 2 = 4/4/2/2; projeto 3 = 3/3/3/2.
- Cada achado aponta para arquivo e linha(s) da versão original. No Task Manager, SQLAlchemy `Query.get()` foi identificado e substituído por `db.session.get()`.
- A etapa de auditoria foi concluída antes da refatoração; a confirmação explícita do usuário para prosseguir foi recebida na conversa.

## Fase 3 — validação

### Projeto 1 — Flask e-commerce

```text
python app.py (DATABASE_PATH=/tmp/refactor-shop-boot.sqlite)
Flask iniciou em http://127.0.0.1:5000; debug desligado.
GET /health -> 200
GET /produtos -> 200
19 smoke checks passaram: endpoints públicos, CRUD, login, pedido, status, relatório e rotas administrativas bloqueadas com 403.
```

### Projeto 2 — Express LMS

```text
PORT=3128 ADMIN_API_TOKEN=<valor-configurado> npm start
LMS API ouvindo na porta 3128
GET /api/admin/financial-report -> 200
POST /api/checkout (pagamento aprovado) -> 200
7 smoke checks passaram: autorização do relatório, checkout novo e existente, hash de senha, recusa de pagamento e exclusão transacional.
node --check em 9 módulos JavaScript -> sucesso
```

### Projeto 3 — Flask Task Manager

```text
PORT=5021 DATABASE_URL=sqlite:////tmp/refactor-task-boot.sqlite python app.py
Flask iniciou em http://127.0.0.1:5021; debug desligado.
GET /, /health, /tasks, /tasks/search, /tasks/stats, /users, /categories e /reports/summary -> 200
27 smoke checks passaram: CRUD, busca inválida, categorias, relatórios, login assinado e bloqueio de atribuição pública de role privilegiada.
```

Os casos com entidade inexistente esperam `404`; os endpoints continuam registrados. Os checks usam SQLite temporário e não deixam dados de teste no repositório.

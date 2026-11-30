# Guidelines MVC para APIs

- **Models / repositories:** entidades, regras de persistência e consultas parametrizadas. Não dependem de Flask/Express nem montam respostas HTTP.
- **Views / routes:** definem método/path, extraem e validam formato HTTP, chamam controllers, convertem resultado em JSON/status. Não implementam regras de domínio nem queries.
- **Controllers / use cases:** coordenam operações, validações de domínio, transações e serviços. Não acessam request/response diretamente; recebem dados explícitos.
- **Config:** ambiente, URI e flags carregados no composition root; sem segredo default conhecido. Falhar cedo para configuração crítica ausente.
- **Composition root:** cria dependências, registra rotas e handlers uma vez; importável sem iniciar servidor.
- **Erros:** classes/códigos de domínio mapeados centralmente a status HTTP. Cliente não recebe stack trace/segredo; transações fazem rollback.
- **Adaptação:** MVC é separação de responsabilidades, não migração mecânica. Preservar rotas e esquema/dados, introduzindo mudanças compatíveis e pequenos passos.
- **Qualidade:** injeção explícita; senha com KDF apropriado; consultas parametrizadas; autorização explícita; logs sem PII/segredo; paginação e consultas eficientes.

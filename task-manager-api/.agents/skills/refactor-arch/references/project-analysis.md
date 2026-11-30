# Análise de projeto

## Evidências de stack
- Leia `pyproject.toml`, `requirements*.txt`, `Pipfile`, `package.json`, lockfiles, imports e entry points. Manifesto e código devem concordar; lockfile indica versão instalada/resolvida.
- Python: `flask`/`django`/`fastapi` em dependências/imports e criação do app/routers. JavaScript/TypeScript: `express`, `fastify`, Nest etc. em deps e `app.use`, routers ou decorators.
- Banco: driver/ORM (`sqlite3`, SQLAlchemy, `pg`, Prisma, Sequelize), URLs de conexão e migrações. Não exiba valor de segredo; reporte apenas tipo/variável.
- Domínio: nomes de rotas, entidades, tabelas, mensagens e README; descreva como inferência se incompleto.

## Inventário e arquitetura
- Conte arquivos-fonte relevantes, excluindo lockfiles, `.git`, ambientes virtuais, node_modules, build, coverage, uploads e caches; informe inclusões/exclusões.
- Monte mapa `entry point -> routes/views -> controllers/use cases -> models/repositories -> database/external services` com caminhos concretos.
- Considere controller a coordenação do caso de uso; route/view adapta protocolo HTTP e serializa saída. Em frameworks convention-over-configuration, anote a equivalência.
- Diferencie ausência de camada de arquivo com camada vazia. Procure dependências circulares, estado global, SQL/ORM nas rotas, fluxo HTTP nos modelos e responsabilidades misturadas.
- Registre endpoints (método + padrão de rota), comandos disponíveis e como rodar com dependências/dados temporários.

## Relato da Fase 1
Stack e evidência; domínio e evidência; persistência; arquitetura atual; número de arquivos inspecionados e regra de contagem; inventário de endpoints.

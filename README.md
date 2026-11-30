# Refactor Arch — auditoria e refatoração MVC

Projeto do desafio de Desenvolvimento de Software e Aplicações com IA. A skill analisa projetos Flask/Python e Express/Node, registra achados com severidade e localização, aguarda confirmação antes de editar e orienta uma refatoração adaptada à arquitetura existente.

## Análise Manual

As análises foram feitas sobre o código original, antes da refatoração. Os relatórios em [reports/](reports/) contêm evidências, linhas 1-based, impactos, recomendações e contagens.

### Projeto 1 — `code-smells-project` (Python/Flask; e-commerce)

- **CRITICAL — SQL arbitrário em `/admin/query`:** a rota executava o SQL enviado pelo cliente, permitindo leitura e alteração destrutiva do banco.
- **CRITICAL — SQL injection:** consultas construídas por concatenação de IDs, credenciais e filtros de busca permitiam modificar o comando.
- **CRITICAL — credencial e senha expostas:** resposta de health incluía a chave secreta; objetos de usuário serializavam o campo de senha.
- **CRITICAL — segredo e debug hardcoded:** chave fixa e servidor em modo debug em host público aumentavam o risco de comprometimento.
- **HIGH — conexão SQLite global:** concorrência compartilhava conexão e transações entre requisições.
- **HIGH — `models.py` concentrava quatro domínios:** regras de estoque, pedidos, usuários, relatórios e SQL estavam acoplados.
- **HIGH — checkout sem atomicidade/rollback:** pedido, itens e estoque podiam divergir após falha.
- **MEDIUM — N+1 em pedidos:** cada pedido/linha disparava consultas extras para itens e produtos.
- **MEDIUM — validação e erros inconsistentes:** exceções eram devolvidas ao cliente e validações variavam por rota.
- **LOW — logs por `print`:** misturavam eventos e erros sem níveis, contexto ou redaction.
- **LOW — nomes genéricos/constantes embutidas:** `id` e configuração misturavam domínio e detalhes de ambiente.

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express; LMS e checkout)

- **CRITICAL — segredos de produção no código:** chaves e credenciais de pagamento, SMTP e banco estavam versionadas.
- **CRITICAL — cartão e chave do gateway em log:** o fluxo imprimia dados sensíveis durante o checkout.
- **CRITICAL — senha com transformação fraca e fallback previsível:** hash base64 truncado e senha default permitiam credenciais frágeis.
- **CRITICAL — gravações do checkout sem transação:** matrícula, pagamento e log podiam persistir parcialmente.
- **HIGH — God class:** `AppManager` misturava schema, rotas, consultas, checkout e relatório.
- **HIGH — estado global mutável:** cache e receita globais produziam dependências implícitas e valores inconsistentes.
- **HIGH — exclusão deixava dados financeiros órfãos:** usuário era apagado sem política para matrícula/pagamento.
- **HIGH — endpoints administrativos sem autorização:** relatório financeiro e remoção de usuário eram públicos.
- **MEDIUM — N+1 no relatório:** callbacks consultavam relacionamentos em loops e nem todos verificavam erro.
- **MEDIUM — validação incompleta:** campos/tipos de checkout e ID de exclusão não tinham validação consistente.
- **LOW — nomes abreviados e helper com efeitos misturados:** leitura e teste do fluxo ficavam mais difíceis.

### Projeto 3 — `task-manager-api` (Python/Flask; Task Manager)

- **CRITICAL — senha serializada e MD5:** `to_dict` expunha o hash e a senha era protegida com algoritmo inadequado.
- **CRITICAL — segredo fixo e token falso:** chave de sessão estava no código e login emitia token previsível sem assinatura.
- **CRITICAL — elevação de privilégio:** cadastro público aceitava `role=admin` fornecido pelo cliente.
- **HIGH — rotas concentravam regras e SQL:** havia pastas separadas, mas handlers faziam queries, validação e cálculos.
- **HIGH — consultas N+1 e sem limites:** relações e relatórios consultavam dentro de loops ou carregavam todas as tarefas.
- **HIGH — exceções amplas:** falhas eram escondidas em handlers diferentes e logs com `print`.
- **MEDIUM — `Query.get()` deprecated no SQLAlchemy 2.x:** substituir por `db.session.get`.
- **MEDIUM — busca sem limite/paginação:** padrão `LIKE` devolvia quantidade ilimitada.
- **MEDIUM — política de senha fraca e duplicada:** mínimo baixo e regras repetidas nas rotas.
- **LOW — imports mortos:** dependências não usadas confundiam a leitura dos módulos.
- **LOW — magic numbers e regras repetidas:** prioridades e limites duplicados tornavam mudanças inconsistentes.

## Construção da Skill

- Nome obrigatório: `refactor-arch`; `SKILL.md` contém as três fases, limites de segurança e condição de parada entre auditoria e alterações.
- Como o desafio permite Codex, a pasta **canônica** está em `.agents/skills/refactor-arch/`, caminho de skills de projeto do Codex. Também há cópias idênticas em `.claude/skills/refactor-arch/` para manter compatibilidade com a estrutura de referência do curso.
- Cada cópia contém cinco referências Markdown: análise de projeto, catálogo de anti-patterns, template de relatório, guidelines MVC e playbook com dez transformações antes/depois.
- O catálogo cobre 15 padrões distribuídos entre CRITICAL/HIGH/MEDIUM/LOW, incluindo APIs deprecated. O playbook inclui exemplos para segredos, SQL, camadas, God object, senha, N+1, exceções, transações, APIs deprecated e constantes.
- A neutralidade de stack vem de heurísticas baseadas em manifestos/imports, sinais por responsabilidade (não nomes de frameworks), exemplos equivalentes e instrução explícita para checar a versão antes de recomendar uma API substituta.
- O projeto 3 já tinha diretórios de camada, mas suas rotas ainda mantinham consultas e regras; a refatoração adicionou controllers de caso de uso e carregamento em lote sem reescrever todos os endpoints.

## Resultados

Os relatórios são a auditoria da Fase 2 sobre o código original e foram preservados mesmo após a correção para manter a evidência do estado inicial.

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Fase 1 |
|---|---:|---:|---:|---:|---:|---|
| code-smells-project | 4 | 3 | 2 | 2 | 11 | Python/Flask, e-commerce, SQLite |
| ecommerce-api-legacy | 4 | 4 | 2 | 2 | 12 | Node/Express, LMS, SQLite |
| task-manager-api | 3 | 3 | 3 | 2 | 11 | Python/Flask, tarefas, SQLite/SQLAlchemy |

### Estrutura antes/depois

- **Projeto 1:** antes: quatro módulos Python sem pastas de camada, com banco global e lógica SQL mista. Depois: `config/`, `models/`, `views.py`, `controllers.py`, `middlewares/` e entry point `app.py` com factory.
- **Projeto 2:** antes: `AppManager` fazia schema, endpoints, checkout e relatórios. Depois: `config/`, `models/`, `services/`, `controllers/`, `routes/` e `middlewares/`; bootstrap assíncrono no `app.js`, com token administrativo exigido para relatório e exclusão.
- **Projeto 3:** antes: `models/`, `routes/`, `services/` e `utils/`, mas lógica/query concentrada nas rotas. Depois: `config/`, `controllers/` e `middlewares/` explícitos; CRUD/busca/estatísticas de tarefas movidos para o controller, relações carregadas em lote e queries limitadas.

### Checklist de validação

| Item | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Fase 1: linguagem, framework e domínio corretos | ✅ | ✅ | ✅ |
| Fase 1: arquivos-fonte contados com critério registrado | ✅ (4 Python + manifesto) | ✅ (3 JS + manifesto) | ✅ (15 módulos Python originais, incluindo `__init__`) |
| Fase 2: template, linhas 1-based e ordem de severidade | ✅ | ✅ | ✅ |
| Fase 2: mínimo 5 achados e pelo menos CRITICAL/HIGH | ✅ 11 | ✅ 11 | ✅ 11 |
| Fase 2: APIs deprecated verificadas | ✅ (nenhuma confirmada) | ✅ (nenhuma confirmada) | ✅ `Query.get()` |
| Fase 2: confirmação antes da Fase 3 | ✅ autorização explícita do usuário nesta conversa | ✅ autorização explícita do usuário nesta conversa | ✅ autorização explícita do usuário nesta conversa |
| MVC: config, models, views/routes, controllers, erros e entry point | ✅ | ✅ | ✅ |
| Fase 3: boot e endpoints originais | ✅ smoke checks HTTP: 19 casos | ✅ smoke checks HTTP: 7 casos | ✅ smoke checks HTTP: 27 casos |

Os logs reproduzíveis estão em [reports/validation-log.md](reports/validation-log.md). Os checks usaram bancos descartáveis e chamadas HTTP reais/test client. Não há screenshot porque os serviços são APIs headless; os logs HTTP são a evidência adequada.

## Como Executar

### Pré-requisitos

- Codex instalado e configurado; Python 3.9+ nos projetos Flask; Node.js compatível e npm no Express.
- Para usar as skills no Codex, abra uma sessão nova no diretório do projeto (o runtime detecta `.agents/skills/`). A documentação oficial descreve o diretório de projeto e invocação via prefixo `$` ou `/skills`: [Skills do Codex](https://developers.openai.com/api/reference/cli), [conceito de Skills](https://developers.openai.com/plugins/concepts/skills).
- O diretório `.claude/skills/` é uma cópia de compatibilidade; o comando `claude "/refactor-arch"` pertence ao Claude Code e não foi usado neste projeto.

### Invocar a skill

Em cada pasta de projeto, inicie uma nova conversa Codex e solicite explicitamente:

```text
Use a skill $refactor-arch neste projeto.
```

Ou localize-a pela interface `/skills` e selecione `refactor-arch`. A skill deve terminar a Fase 2, mostrar o relatório e aguardar confirmação antes de escrever mudanças.

### Inicialização e validação manual

```bash
# Projeto 1
cd code-smells-project
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python app.py

# Projeto 2
cd ../ecommerce-api-legacy
npm ci
npm start

# Projeto 3
cd ../task-manager-api
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python seed.py  # gera passwords aleatórias; definir SEED_*_PASSWORD para credenciais de teste conhecidas
python app.py
```

Valide `/health`, liste os endpoints no arquivo `api.http` ou nas rotas e confirme os status HTTP esperados. Para um audit report, salve a saída da Fase 2 nos arquivos de `reports/` correspondentes. Os relatórios entregues aqui representam a auditoria manual/estática dos três estados originais.

## Observações de validação e limites

- Os endpoints administrativos de SQL/reset do projeto 1 continuam registrados, mas respondem `403` porque executavam operações destrutivas sem autenticação.
- O pagamento do projeto 2 ainda é uma simulação local baseada no prefixo do cartão; nenhuma integração real ou processamento PCI foi introduzido. Dados de cartão não são armazenados nem logados.
- `npm audit` reportou 13 avisos na árvore original de dependências do Express (2 críticos, 8 altos, 1 moderado, 2 baixos); parte exige atualização major do `sqlite3`, então não foi aplicada automaticamente neste escopo.
- O token do projeto 3 é assinado com `itsdangerous`; o segredo padrão em desenvolvimento é aleatório por processo. Configure `SECRET_KEY` persistente para estabilidade entre reinícios.
- Encontrar uma camada MVC não substitui autorização completa de cada endpoint. Consulte os relatórios e limitações antes de produção.

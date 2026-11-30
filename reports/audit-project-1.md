# Architecture Audit Report — Projeto 1

- Projeto: `code-smells-project`
- Stack: Python 3 / Flask (manifesto declara Flask 3.1.1, requirements.txt não fixa Flask; a configuração por código evidencia Flask)
- Domínio: API de e-commerce (produtos, usuários, pedidos e vendas)
- Arquivos-fonte inspecionados: 4 módulos Python originais (`app.py`, `controllers.py`, `models.py`, `database.py`); `requirements.txt` e README como contexto.
- Arquitetura atual: monólito em quatro módulos Python; controllers implementam HTTP, models misturam regras e SQL; DB global.
- Persistência: SQLite; tabelas produtos, usuarios, pedidos, itens_pedido.

## Resumo
| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| 4 | 3 | 2 | 2 | 11 |

## Findings

### [CRITICAL] Endpoint expõe execução de SQL arbitrário
- **Local:** `app.py:59-77`
- **Evidência:** `/admin/query` passa `dados["sql"]` diretamente a `cursor.execute` (linha 69), sem autenticação ou allowlist.
- **Problema e impacto:** usuário remoto pode ler, alterar ou destruir dados; a rota permite múltiplas classes de operação.
- **Recomendação:** remover interface genérica de SQL e expor somente casos de uso autenticados, com queries parametrizadas.

### [CRITICAL] SQL injection por concatenação
- **Local:** `models.py:28`, `models.py:47-51`, `models.py:109-111`, `models.py:289-299`
- **Evidência:** parâmetros e texto de busca são interpolados/concatenados na query.
- **Problema e impacto:** entrada maliciosa altera a query em leitura/autenticação/escrita.
- **Recomendação:** placeholders do SQLite e valores separados; validar campos e transações.

### [CRITICAL] Senha e segredo vazados em resposta
- **Local:** `controllers.py:264-291`, especialmente `:278-285`; `models.py:75-101`
- **Evidência:** health inclui segredo literal, caminho do DB e `debug`; serialização do usuário inclui senha.
- **Problema e impacto:** revela credencial/configuração e dados de autenticação a qualquer cliente.
- **Recomendação:** resposta de health mínima; nunca serializar senha; remover/rotacionar segredo.

### [CRITICAL] Credencial e debug hardcoded
- **Local:** `app.py:7-8`, `app.py:88`
- **Evidência:** SECRET_KEY está fixa e Flask inicia com debug habilitado em `0.0.0.0`.
- **Problema e impacto:** chave reutilizável e debugger exposto podem comprometer a aplicação.
- **Recomendação:** carregar segredo obrigatório por ambiente/secret store; debug apenas local.

### [HIGH] Banco global compartilhado entre requisições
- **Local:** `database.py:4-12`
- **Evidência:** singleton `db_connection` com `check_same_thread=False`.
- **Problema e impacto:** conexões/cursors compartilhados permitem concorrência e transações interferirem.
- **Recomendação:** conexão por contexto de requisição, fechamento no teardown e transações explícitas.

### [HIGH] Model mistura quatro domínios, regra e acesso a dados
- **Local:** `models.py:4-299`
- **Evidência:** CRUD de produto/usuário/pedido, checkout/estoque, SQL e cálculo de relatório no mesmo módulo.
- **Problema e impacto:** alto acoplamento e mudanças em uma área podem quebrar as demais.
- **Recomendação:** dividir repositories/models por domínio e casos de uso/controllers.

### [HIGH] Checkout sem atomicidade garantida
- **Local:** `models.py:133-169`
- **Evidência:** valida estoque, cria pedido/itens e decrementa estoque, com commit só no fim e sem rollback em falha.
- **Problema e impacto:** falha intermediária deixa estado parcialmente alterado ou estoque inconsistente.
- **Recomendação:** transação com rollback em erro e validação concorrente de estoque.

### [MEDIUM] Consultas N+1 para pedidos e itens
- **Local:** `models.py:174-231`
- **Evidência:** dentro de loops de pedidos/itens executa queries separadas para itens e nomes de produtos.
- **Problema e impacto:** latência cresce com o número de pedidos e itens.
- **Recomendação:** joins/agregação ou carregamento em lote.

### [MEDIUM] Validação e tratamento de erro inconsistentes
- **Local:** `controllers.py:24-62`, `:111-128`, `:237-257`
- **Evidência:** validação varia por rota; exceções retornam `str(e)` ao cliente.
- **Problema e impacto:** respostas podem expor detalhes internos e invalid inputs falham como 500.
- **Recomendação:** schemas/validação comum e handler central com erros genéricos para o cliente.

### [LOW] Saídas de depuração com `print`
- **Local:** `controllers.py:8`, `:57`, `:161`, `:208-210`
- **Evidência:** eventos e erros são escritos no stdout sem níveis ou redaction.
- **Problema e impacto:** ruído operacional e risco de registrar dados pessoais.
- **Recomendação:** logger estruturado com níveis e campos redigidos.

### [LOW] Nomes genéricos e constantes embutidas
- **Local:** `models.py:24`, `controllers.py:14`, `app.py:7-8`
- **Evidência:** identificador `id` é sombreado por nomes locais e URLs/segredo/flags ficam em módulos de aplicação.
- **Problema e impacto:** reduz legibilidade e dificulta configuração/teste.
- **Recomendação:** nomes específicos e configuração centralizada.

## APIs deprecated
- Nenhuma API deprecated confirmada no código Python original; a verificação precisa do runtime instalado não foi possível durante a análise manual.

## Limitações e confirmação
- Análise estática do código fornecido; dependências ainda não instaladas nesta fase.
- Fase 3 autorizada pelo pedido do usuário; nenhum código-fonte do projeto foi alterado para a auditoria.

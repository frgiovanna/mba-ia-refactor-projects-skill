# Architecture Audit Report — Projeto 2

- Projeto: `ecommerce-api-legacy`
- Stack: JavaScript / Node.js (v26.4.0 no ambiente), Express 4.18.2, sqlite3 5.1.6
- Domínio: LMS de cursos com checkout, matrícula, pagamentos e relatório financeiro.
- Arquivos-fonte inspecionados: 3 (`src/app.js`, `src/AppManager.js`, `src/utils.js`); `package.json` como manifesto.
- Arquitetura atual: entry point, classe monolítica com schema/dados/rotas/casos de uso e utilitário com configuração/estado global.
- Persistência: SQLite em memória.

## Resumo
| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| 4 | 4 | 2 | 2 | 12 |

## Findings

### [CRITICAL] Segredos de produção versionados
- **Local:** `src/utils.js:2-6`
- **Evidência:** credenciais DB, chave de gateway e SMTP estão em literais (valores omitidos aqui).
- **Problema e impacto:** credenciais podem ser reutilizadas por terceiros; chave de pagamento marcada como live.
- **Recomendação:** revogar/rotacionar e carregar configuração validada do ambiente/secret manager.

### [CRITICAL] Dados do cartão e chave de pagamento enviados ao log
- **Local:** `src/AppManager.js:45`
- **Evidência:** log interpola `cc` e `config.paymentGatewayKey`.
- **Problema e impacto:** expõe dado de cartão e segredo em logs, violando confidencialidade.
- **Recomendação:** nunca registrar PAN/segredo; usar tokenização do gateway e IDs de correlação.

### [CRITICAL] Hash de senha inseguro e senha padrão silenciosa
- **Local:** `src/AppManager.js:68`; `src/utils.js:17-23`
- **Evidência:** senha ausente substituída por `123456`, e `badCrypto` repete base64 truncado.
- **Problema e impacto:** credenciais previsíveis e senha sem KDF resistente.
- **Recomendação:** rejeitar senha ausente e usar argon2id/bcrypt/scrypt com salt e parâmetros atuais.

### [CRITICAL] Checkout com operações persistentes sem transação
- **Local:** `src/AppManager.js:51-64`
- **Evidência:** matrícula, pagamento e audit log são gravados por callbacks independentes, sem rollback coordenado.
- **Problema e impacto:** falhas parciais podem deixar pagamento sem matrícula ou vice-versa.
- **Recomendação:** transação atômica no banco, tratamento de rollback e integração de pagamento idempotente.

### [HIGH] God class acopla HTTP, DB e regras de checkout/relatório
- **Local:** `src/AppManager.js:1-139`
- **Evidência:** classe cria DB/schema, inicializa dados, registra todas as rotas, calcula finanças e processa checkout.
- **Problema e impacto:** impossível testar casos de uso isoladamente e difícil garantir consistência.
- **Recomendação:** separar models/repository, controllers, routes e serviços de pagamento/relatório.

### [HIGH] Estado mutável global sem uso previsível
- **Local:** `src/utils.js:9-10`, `:12-15`; `src/AppManager.js:3`
- **Evidência:** cache e faturamento globais; `totalRevenue` importado por valor e não reflete atualizações.
- **Problema e impacto:** estado inconsistente entre requisições e dependência escondida.
- **Recomendação:** injetar dependência/cache e persistir métricas derivadas.

### [HIGH] Exclusão de usuário deixa referências órfãs
- **Local:** `src/AppManager.js:131-137`
- **Evidência:** delete apaga apenas `users`, ignora erro e declara que matrículas/pagamentos ficam “sujos”.
- **Problema e impacto:** integridade financeira e referencial comprometida.
- **Recomendação:** política explícita (soft delete/cascade) e transação com FKs.

### [HIGH] Relatório financeiro e exclusão não exigem autorização
- **Local:** `src/AppManager.js:80-81`, `src/AppManager.js:131-137`
- **Evidência:** rotas `/api/admin/financial-report` e `DELETE /api/users/:id` são registradas sem middleware de autenticação/autorização.
- **Problema e impacto:** qualquer cliente que alcance a API pode ler dados financeiros e excluir usuários.
- **Recomendação:** exigir credencial administrativa configurada por ambiente e comparar token em tempo constante.

### [MEDIUM] Relatório financeiro sofre N+1 e callbacks sem checagem de erro
- **Local:** `src/AppManager.js:80-128`
- **Evidência:** consultas para matrícula e para usuário/pagamento dentro de loops; alguns callbacks não verificam `err`.
- **Problema e impacto:** carga excessiva e falhas podem resultar em resposta incompleta ou crash.
- **Recomendação:** agregação SQL/joins e camada de repositório com erros propagados.

### [MEDIUM] Validação de entrada incompleta
- **Local:** `src/AppManager.js:28-35`, `:131-137`
- **Evidência:** checkout não exige senha e não valida tipos/formatos; rota de delete não trata ID inválido nem erro.
- **Problema e impacto:** comportamento incorreto e superfície para abuso.
- **Recomendação:** schema por endpoint, validação de domínio e respostas de erro consistentes.

### [LOW] Nomes abreviados dificultam manutenção
- **Local:** `src/AppManager.js:29-33`, `:68`
- **Evidência:** variáveis `u`, `e`, `p`, `cid`, `cc`, `enrId`.
- **Problema e impacto:** fluxo de checkout fica mais difícil de revisar.
- **Recomendação:** nomes completos e tipos/DTOs explícitos.

### [LOW] Logger mistura cache e efeitos colaterais
- **Local:** `src/utils.js:12-15`
- **Evidência:** `logAndCache` registra mensagem e altera cache global no mesmo helper.
- **Problema e impacto:** nome não descreve ambos efeitos e dificulta teste.
- **Recomendação:** separar logger e cache com contratos explícitos.

## APIs deprecated
- Nenhuma API Node deprecated identificada nas chamadas examinadas. Versão do runtime do ambiente é v26.4.0; a base não declara engines e não foi executado detector específico.

## Limitações e confirmação
- A auditoria é estática; fluxo de gateway é simulado pelo prefixo do cartão.
- Fase 3 autorizada pelo pedido do usuário; código ainda não alterado durante a auditoria.

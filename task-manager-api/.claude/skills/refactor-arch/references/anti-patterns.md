# Catálogo de anti-patterns

Classifique pelo impacto comprovável. Um achado deve citar evidência e localização; severity não é contagem de ocorrências.

| Padrão / severidade típica | Sinais verificáveis | Recomendação |
|---|---|---|
| Segredo exposto — CRITICAL | senha/token/chave literal em código, resposta HTTP, log ou repositório | remover/rotacionar, ambiente/secret store, redigir logs |
| Injeção SQL/command — CRITICAL | concatenação/interpolação de dado não confiável em query/comando | parâmetros/bind e validação |
| God object/método — CRITICAL ou HIGH | um módulo concentra HTTP, persistência, regra de negócio e integrações | separar responsabilidades preservando contratos |
| Autenticação/cripto insegura — CRITICAL | MD5/SHA puro, senha em claro, token previsível/falso, comparação vulnerável | hash adaptativo e autenticação real adequada ao sistema |
| Falta de transação/integridade — HIGH | operação multi-tabela pode deixar gravações parciais/estoque inconsistente | transação com rollback e restrições |
| Regra de negócio no controller/route — HIGH | regras, cálculos, loops ou acesso direto à DB na rota | mover para controller/use case/service e repository |
| Acoplamento/estado global mutável — HIGH | singletons globais, dependências implícitas, efeitos compartilhados | injeção explícita e ciclo de vida definido |
| Autorização/validação ausente — HIGH/MEDIUM | endpoint administrativo sem guarda; coerção/input não validado | política de acesso e schema/validação |
| N+1 / consulta em loop — MEDIUM | uma query por linha/entidade, inclusive serialização de relações | eager loading/join/agregação e paginação |
| Tratamento de erro amplo — MEDIUM | `except:`/catch genérico que oculta causa ou retorna detalhes internos | erros tipados, rollback, log seguro e handler central |
| Duplicação/contrato inconsistente — MEDIUM | validação/serialização duplicada ou respostas incompatíveis | funções/schema compartilhados e contrato explícito |
| API deprecated — MEDIUM | API marcada deprecated/obsoleta pela documentação da versão: ex. SQLAlchemy `Query.get()` em versões atuais, Node APIs obsoletas | localizar versão, migrar ao equivalente documentado, citar evidência e versão; se não houver, declarar não detectada |
| Magic numbers/strings — LOW | limiares/statuses repetidos sem nome ou contexto | constantes/enums/configuração |
| Nomes e legibilidade — LOW | nomes opacos, imports mortos, código inalcançável | nomes claros e remoção segura |
| Logging inadequado — LOW/MEDIUM | `print`/console para eventos ou PII/segredos em logs | logger estruturado e redaction |

## Linha e severidade
Use linhas 1-based da versão auditada. Para padrões espalhados, liste linhas representativas mais locais adicionais, sem intervalos imprecisos. Marque severidade inferior quando o contexto reduzir impacto. Não promova estilo a risco crítico.

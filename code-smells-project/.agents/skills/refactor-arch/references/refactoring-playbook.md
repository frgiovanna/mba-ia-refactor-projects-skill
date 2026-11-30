# Playbook de refatoração

Exemplos ilustrativos; ajuste sintaxe e APIs conforme versão.

1. **Segredo literal → ambiente**
   - Antes: `SECRET = "abc123"`
   - Depois: `secret = os.environ["APP_SECRET"]` (validação no startup; rotação do segredo vazado).
2. **SQL concatenado → bind**
   - Antes: `db.execute("... WHERE id=" + str(id))`
   - Depois: `db.execute("... WHERE id = ?", (id,))` (marcador varia pelo driver).
3. **Rota com regra/DB → controller + model**
   - Antes: `@route ...; row = db.query(...); if ...; return jsonify(...)`
   - Depois: `route -> controller.execute(input) -> repository.find(id)`; route traduz resultado HTTP.
4. **Módulo Deus → módulos por domínio**
   - Antes: `app.js` registra rotas, calcula preço, acessa banco, envia e-mail.
   - Depois: `routes/`, `controllers/`, `models/`, `services/`; injetar repository/gateway no caso de uso.
5. **Senhas frágeis → KDF**
   - Antes: `hashlib.md5(password).hexdigest()`
   - Depois: `werkzeug.security.generate_password_hash(..., method="scrypt")` / `check_password_hash` ou Argon2id/bcrypt conforme stack.
6. **N+1 → carregar relações em lote**
   - Antes: `for x in rows: query_related(x.id)`
   - Depois: uma consulta `WHERE foreign_key IN (...)` ou join/eager loading; manter mesma forma JSON.
7. **Erros amplos → erro tipado + handler**
   - Antes: `except: return {"error": str(e)}, 500`
   - Depois: `except NotFound: ...`; propagar erro inesperado ao handler central que registra stack trace apenas no servidor e retorna mensagem genérica.
8. **Transação implícita → atomicidade**
   - Antes: gravar pedido, item e estoque em commits separados.
   - Depois: `BEGIN; ...; COMMIT`, em qualquer falha `ROLLBACK`.
9. **API deprecated → equivalente atual**
   - Antes: `Model.query.get(id)` (SQLAlchemy legado)
   - Depois: `db.session.get(Model, id)`; confirme compatibilidade pela versão instalada.
10. **Constante mágica → nome/domínio**
   - Antes: `if password.length < 4`
   - Depois: `MIN_PASSWORD_LENGTH = ...`; centralizar regra configurável e validar no caso de uso.

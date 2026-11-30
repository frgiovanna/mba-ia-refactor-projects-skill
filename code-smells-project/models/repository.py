"""Data access functions for the e-commerce domain (SQLite)."""
from database import get_db
from werkzeug.security import check_password_hash, generate_password_hash


def _product(row):
    return dict(row) if row else None


def _user(row):
    if not row:
        return None
    return {key: row[key] for key in ("id", "nome", "email", "tipo", "criado_em")}


def get_todos_produtos():
    return [_product(row) for row in get_db().execute("SELECT * FROM produtos ORDER BY id").fetchall()]


def get_produto_por_id(product_id):
    return _product(get_db().execute("SELECT * FROM produtos WHERE id = ?", (product_id,)).fetchone())


def criar_produto(nome, descricao, preco, estoque, categoria):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    db.commit()
    return cursor.lastrowid


def atualizar_produto(product_id, nome, descricao, preco, estoque, categoria):
    db = get_db()
    db.execute("UPDATE produtos SET nome=?, descricao=?, preco=?, estoque=?, categoria=? WHERE id=?",
               (nome, descricao, preco, estoque, categoria, product_id))
    db.commit()
    return True


def deletar_produto(product_id):
    db = get_db()
    db.execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    db.commit()
    return True


def get_todos_usuarios():
    return [_user(row) for row in get_db().execute("SELECT * FROM usuarios ORDER BY id").fetchall()]


def get_usuario_por_id(user_id):
    return _user(get_db().execute("SELECT * FROM usuarios WHERE id = ?", (user_id,)).fetchone())


def login_usuario(email, senha):
    db = get_db()
    row = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if not row:
        return None
    stored = row["senha"] or ""
    valid = check_password_hash(stored, senha) if stored.startswith("pbkdf2:sha256:") else stored == senha
    if not valid:
        return None
    if not stored.startswith("pbkdf2:sha256:"):
        upgraded_hash = generate_password_hash(senha, method="pbkdf2:sha256:600000")
        db.execute("UPDATE usuarios SET senha=? WHERE id=?", (upgraded_hash, row["id"]))
        db.commit()
    return _user(row)


def criar_usuario(nome, email, senha, tipo="cliente"):
    db = get_db()
    cursor = db.execute("INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                        (nome, email, generate_password_hash(senha, method="pbkdf2:sha256:600000"), tipo))
    db.commit()
    return cursor.lastrowid


def criar_pedido(usuario_id, itens):
    db = get_db()
    try:
        db.execute("BEGIN")
        total = 0
        products = []
        for item in itens:
            product = db.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],)).fetchone()
            quantity = int(item["quantidade"])
            if not product:
                raise ValueError(f"Produto {item['produto_id']} não encontrado")
            if quantity <= 0 or product["estoque"] < quantity:
                raise ValueError(f"Estoque insuficiente para {product['nome']}")
            products.append((product, quantity))
            total += product["preco"] * quantity
        cursor = db.execute("INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
                            (usuario_id, total))
        order_id = cursor.lastrowid
        for product, quantity in products:
            db.execute("INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                       (order_id, product["id"], quantity, product["preco"]))
            db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                       (quantity, product["id"], quantity))
            if db.execute("SELECT changes()").fetchone()[0] != 1:
                raise ValueError(f"Estoque insuficiente para {product['nome']}")
        db.commit()
        return {"pedido_id": order_id, "total": total}
    except (ValueError, KeyError, TypeError) as exc:
        db.rollback()
        return {"erro": str(exc)}
    except Exception:
        db.rollback()
        raise


def _orders(where="", params=()):
    rows = get_db().execute(
        "SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em, "
        "i.produto_id, pr.nome AS produto_nome, i.quantidade, i.preco_unitario "
        "FROM pedidos p LEFT JOIN itens_pedido i ON i.pedido_id=p.id "
        "LEFT JOIN produtos pr ON pr.id=i.produto_id " + where + " ORDER BY p.id, i.id", params
    ).fetchall()
    orders = {}
    for row in rows:
        order = orders.setdefault(row["id"], {"id": row["id"], "usuario_id": row["usuario_id"],
            "status": row["status"], "total": row["total"], "criado_em": row["criado_em"], "itens": []})
        if row["produto_id"] is not None:
            order["itens"].append({"produto_id": row["produto_id"], "produto_nome": row["produto_nome"] or "Desconhecido",
                "quantidade": row["quantidade"], "preco_unitario": row["preco_unitario"]})
    return list(orders.values())


def get_pedidos_usuario(usuario_id):
    return _orders("WHERE p.usuario_id = ?", (usuario_id,))


def get_todos_pedidos():
    return _orders()


def relatorio_vendas():
    db = get_db()
    row = db.execute("SELECT COUNT(*) AS count, COALESCE(SUM(total), 0) AS revenue FROM pedidos").fetchone()
    revenue = row["revenue"]
    discount = revenue * (0.1 if revenue > 10000 else 0.05 if revenue > 5000 else 0.02 if revenue > 1000 else 0)
    counts = {status: db.execute("SELECT COUNT(*) FROM pedidos WHERE status=?", (status,)).fetchone()[0]
              for status in ("pendente", "aprovado", "cancelado")}
    return {"total_pedidos": row["count"], "faturamento_bruto": round(revenue, 2),
            "desconto_aplicavel": round(discount, 2), "faturamento_liquido": round(revenue-discount, 2),
            "pedidos_pendentes": counts["pendente"], "pedidos_aprovados": counts["aprovado"],
            "pedidos_cancelados": counts["cancelado"],
            "ticket_medio": round(revenue / row["count"], 2) if row["count"] else 0}


def atualizar_status_pedido(pedido_id, novo_status):
    db = get_db()
    cursor = db.execute("UPDATE pedidos SET status=? WHERE id=?", (novo_status, pedido_id))
    db.commit()
    return cursor.rowcount > 0


def buscar_produtos(termo, categoria=None, preco_min=None, preco_max=None):
    clauses, params = [], []
    if termo:
        clauses.append("(nome LIKE ? OR descricao LIKE ?)")
        params.extend((f"%{termo}%", f"%{termo}%"))
    if categoria:
        clauses.append("categoria = ?")
        params.append(categoria)
    if preco_min is not None:
        clauses.append("preco >= ?")
        params.append(preco_min)
    if preco_max is not None:
        clauses.append("preco <= ?")
        params.append(preco_max)
    sql = "SELECT * FROM produtos" + (" WHERE " + " AND ".join(clauses) if clauses else "")
    return [_product(row) for row in get_db().execute(sql, params).fetchall()]

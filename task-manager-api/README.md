# Task Manager API — Flask

## Camadas

- `app.py`: factory e composição da aplicação.
- `config/settings.py`: URI do banco e configuração de ambiente.
- `routes/`: views/adaptadores HTTP.
- `controllers/`: CRUD, busca e estatísticas do domínio de tarefas.
- `models/`: entidades SQLAlchemy e serialização sem credenciais.
- `services/`: notificações externas (SMTP somente por ambiente).
- `middlewares/error_handler.py`: erro HTTP central.

## Executar

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py
```

Configure `DATABASE_URL`, `SECRET_KEY` e, quando necessário, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` e `SMTP_PASSWORD`. O seed gera senhas aleatórias por padrão; passe `SEED_ADMIN_PASSWORD`, `SEED_USER_PASSWORD` e/ou `SEED_MANAGER_PASSWORD` para credenciais temporárias conhecidas em ambiente de teste. A API não devolve hash de senha e o cadastro público sempre cria role `user`.

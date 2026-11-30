# E-commerce API — Flask

## Camadas

- `app.py`: composition root/factory e entry point WSGI.
- `config/settings.py`: caminhos e flags por ambiente.
- `views.py`: rotas e adaptação HTTP.
- `controllers.py`: fluxos da API e validações de entrada.
- `models/repository.py`: persistência SQLite com parâmetros e transações.
- `middlewares/error_handler.py`: resposta central para erros inesperados.

## Executar

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python app.py
```

O banco SQLite é criado com dados locais quando necessário. As contas de exemplo recebem senha aleatória e hash; use a rota de cadastro para criar um usuário com credenciais conhecidas. Configure `DATABASE_PATH` para selecionar o arquivo e `FLASK_DEBUG=true` somente em desenvolvimento local.

As rotas administrativas de SQL arbitrário e reset continuam registradas, mas respondem `403` por segurança.

# LMS API — Express

## Camadas

- `src/app.js`: inicializa banco e dependências e expõe factory/entry point.
- `src/config/settings.js`: configuração por ambiente.
- `src/routes/api.js`: endpoints HTTP.
- `src/controllers/CheckoutController.js`: valida entrada e converte resultado para HTTP.
- `src/services/CheckoutService.js`: fluxo do caso de uso, hash e transação do checkout.
- `src/models/`: schema SQLite e repositório.
- `src/middlewares/errorHandler.js`: tradução central de erros.

## Executar

```bash
npm ci
npm start
```

Defina `PORT` para alterar a porta (padrão 3000). O projeto usa SQLite em memória e dados descartáveis a cada boot. A aprovação/recusa pelo prefixo do cartão é uma simulação didática; não existe gateway de pagamento real. O cartão não é armazenado nem registrado em log.

Defina `ADMIN_API_TOKEN` para habilitar o relatório financeiro e a exclusão de usuário. Envie o valor no header `x-admin-token`; sem configuração as rotas administrativas falham de forma fechada.

Endpoints preservados: `POST /api/checkout`, `GET /api/admin/financial-report` e `DELETE /api/users/:id`.

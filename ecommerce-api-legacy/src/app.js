const express = require('express');
const settings = require('./config/settings');
const { openDatabase, initializeDatabase } = require('./models/database');
const LmsRepository = require('./models/LmsRepository');
const CheckoutService = require('./services/CheckoutService');
const CheckoutController = require('./controllers/CheckoutController');
const createApiRouter = require('./routes/api');
const errorHandler = require('./middlewares/errorHandler');

async function createApp({ databaseFile = ':memory:', adminToken = settings.adminToken } = {}) {
  const db = openDatabase(databaseFile);
  await initializeDatabase(db);
  const repository = new LmsRepository(db);
  const service = new CheckoutService(repository);
  const controller = new CheckoutController(service);
  const app = express();
  app.locals.adminToken = adminToken;
  app.use(express.json({ limit: '32kb' }));
  app.use('/api', createApiRouter(controller));
  app.use(errorHandler);
  app.locals.database = db;
  return app;
}

async function start() {
  const app = await createApp();
  return app.listen(settings.port, () => console.log(`LMS API ouvindo na porta ${settings.port}`));
}

if (require.main === module) {
  start().catch((error) => {
    console.error('Falha ao iniciar LMS API', { message: error.message });
    process.exitCode = 1;
  });
}

module.exports = { createApp, start };

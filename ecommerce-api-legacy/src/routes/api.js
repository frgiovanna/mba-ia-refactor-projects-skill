const express = require('express');
const requireAdmin = require('../middlewares/requireAdmin');

function createApiRouter(controller) {
  const router = express.Router();
  router.post('/checkout', controller.checkout.bind(controller));
  router.get('/admin/financial-report', requireAdmin, controller.financialReport.bind(controller));
  router.delete('/users/:id', requireAdmin, controller.deleteUser.bind(controller));
  return router;
}

module.exports = createApiRouter;

const crypto = require('node:crypto');

function requireAdmin(req, res, next) {
  const expected = req.app.locals.adminToken;
  if (!expected) return res.status(503).json({ error: 'Acesso administrativo não configurado' });
  const provided = req.get('x-admin-token') || '';
  const expectedBuffer = Buffer.from(expected);
  const providedBuffer = Buffer.from(provided);
  if (expectedBuffer.length !== providedBuffer.length || !crypto.timingSafeEqual(expectedBuffer, providedBuffer)) {
    return res.status(401).json({ error: 'Não autorizado' });
  }
  return next();
}

module.exports = requireAdmin;

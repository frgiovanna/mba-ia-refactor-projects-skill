function errorHandler(error, _req, res, _next) {
  console.error('Request failed', { name: error.name, message: error.message });
  return res.status(500).json({ error: 'Erro interno do servidor' });
}

module.exports = errorHandler;

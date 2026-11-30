class CheckoutController {
  constructor(service) { this.service = service; }

  async checkout(req, res, next) {
    const { usr: name, eml: email, pwd: password, c_id: courseId, card } = req.body || {};
    if (![name, email, password, courseId, card].every(Boolean) || typeof card !== 'string') {
      return res.status(400).json({ error: 'Dados de checkout inválidos' });
    }
    try {
      const result = await this.service.execute({ name, email, password, courseId, card });
      return res.status(result.status).json(result.body);
    } catch (error) { return next(error); }
  }

  async financialReport(_req, res, next) {
    try { return res.json(await this.service.repository.financialReport()); }
    catch (error) { return next(error); }
  }

  async deleteUser(req, res, next) {
    try {
      const id = Number(req.params.id);
      if (!Number.isInteger(id) || id <= 0) return res.status(400).json({ error: 'ID inválido' });
      const deleted = await this.service.repository.deleteUser(id);
      if (!deleted) return res.status(404).json({ error: 'Usuário não encontrado' });
      return res.status(200).send('Usuário e registros associados deletados com sucesso.');
    } catch (error) { return next(error); }
  }
}

module.exports = CheckoutController;

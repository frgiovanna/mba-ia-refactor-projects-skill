const crypto = require('node:crypto');
const { promisify } = require('node:util');
const scrypt = promisify(crypto.scrypt);

async function hashPassword(password, salt = crypto.randomBytes(16)) {
  const derived = await scrypt(password, salt, 64);
  return `scrypt$${salt.toString('hex')}$${derived.toString('hex')}`;
}

async function verifyPassword(password, stored) {
  if (!stored || !stored.startsWith('scrypt$')) return stored === password;
  const [, saltHex, expectedHex] = stored.split('$');
  const actual = await scrypt(password, Buffer.from(saltHex, 'hex'), 64);
  const expected = Buffer.from(expectedHex, 'hex');
  return actual.length === expected.length && crypto.timingSafeEqual(actual, expected);
}

class CheckoutService {
  constructor(repository) { this.repository = repository; }

  async execute({ name, email, password, courseId, card }) {
    const course = await this.repository.findActiveCourse(courseId);
    if (!course) return { status: 404, body: { error: 'Curso não encontrado' } };
    // This fixture simulates a gateway response. Production payments require a tokenized gateway.
    if (!card.startsWith('4')) return { status: 400, body: { error: 'Pagamento recusado' } };

    await this.repository.begin();
    try {
      let user = await this.repository.findUserByEmail(email);
      if (user && !(await verifyPassword(password, user.pass))) {
        await this.repository.rollback();
        return { status: 401, body: { error: 'Credenciais inválidas' } };
      }
      if (!user) {
        const encoded = await hashPassword(password);
        const created = await this.repository.createUser(name, email, encoded);
        user = { id: created.lastID };
      } else if (!user.pass.startsWith('scrypt$')) {
        await this.repository.updatePassword(user.id, await hashPassword(password));
      }
      const enrollment = await this.repository.createEnrollment(user.id, courseId);
      await this.repository.createPayment(enrollment.lastID, course.price, 'PAID');
      await this.repository.audit(`Checkout curso ${courseId} por ${user.id}`);
      await this.repository.commit();
      return { status: 200, body: { msg: 'Sucesso', enrollment_id: enrollment.lastID } };
    } catch (error) {
      await this.repository.rollback();
      throw error;
    }
  }
}

module.exports = CheckoutService;

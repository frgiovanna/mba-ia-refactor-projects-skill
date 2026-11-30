const { run, get, all } = require('./database');

class LmsRepository {
  constructor(db) { this.db = db; }
  begin() { return run(this.db, 'BEGIN TRANSACTION'); }
  commit() { return run(this.db, 'COMMIT'); }
  rollback() { return run(this.db, 'ROLLBACK'); }
  findActiveCourse(id) { return get(this.db, 'SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]); }
  findUserByEmail(email) { return get(this.db, 'SELECT id, name, email, pass FROM users WHERE email = ?', [email]); }
  createUser(name, email, passwordHash) {
    return run(this.db, 'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
  }
  updatePassword(userId, passwordHash) {
    return run(this.db, 'UPDATE users SET pass = ? WHERE id = ?', [passwordHash, userId]);
  }
  createEnrollment(userId, courseId) {
    return run(this.db, 'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
  }
  createPayment(enrollmentId, amount, status) {
    return run(this.db, 'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]);
  }
  audit(action) { return run(this.db, 'INSERT INTO audit_logs (action, created_at) VALUES (?, datetime(\'now\'))', [action]); }
  async financialReport() {
    const rows = await all(this.db,
      `SELECT c.id, c.title, COALESCE(SUM(CASE WHEN p.status = 'PAID' THEN p.amount ELSE 0 END), 0) AS revenue,
              u.name AS student, COALESCE(p.amount, 0) AS paid
       FROM courses c LEFT JOIN enrollments e ON e.course_id = c.id
       LEFT JOIN users u ON u.id = e.user_id LEFT JOIN payments p ON p.enrollment_id = e.id
       GROUP BY c.id, e.id ORDER BY c.id`);
    const report = new Map();
    for (const row of rows) {
      const course = report.get(row.id) || { course: row.title, revenue: 0, students: [] };
      course.revenue += row.revenue;
      if (row.student) course.students.push({ student: row.student, paid: row.paid });
      report.set(row.id, course);
    }
    return [...report.values()];
  }
  async deleteUser(id) {
    await run(this.db, 'BEGIN TRANSACTION');
    try {
      await run(this.db, 'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [id]);
      await run(this.db, 'DELETE FROM enrollments WHERE user_id = ?', [id]);
      const result = await run(this.db, 'DELETE FROM users WHERE id = ?', [id]);
      await run(this.db, 'COMMIT');
      return result.changes;
    } catch (error) {
      await run(this.db, 'ROLLBACK');
      throw error;
    }
  }
}

module.exports = LmsRepository;

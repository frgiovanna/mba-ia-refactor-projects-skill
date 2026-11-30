const sqlite3 = require('sqlite3').verbose();
const crypto = require('node:crypto');

function openDatabase(filename = ':memory:') {
  return new sqlite3.Database(filename);
}

function run(db, sql, params = []) {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function onRun(error) {
      if (error) return reject(error);
      resolve({ lastID: this.lastID, changes: this.changes });
    });
  });
}

function get(db, sql, params = []) {
  return new Promise((resolve, reject) => db.get(sql, params, (error, row) => error ? reject(error) : resolve(row)));
}

function all(db, sql, params = []) {
  return new Promise((resolve, reject) => db.all(sql, params, (error, rows) => error ? reject(error) : resolve(rows)));
}

async function initializeDatabase(db) {
  await run(db, 'PRAGMA foreign_keys = ON');
  await run(db, 'CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, pass TEXT NOT NULL)');
  await run(db, 'CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL NOT NULL, active INTEGER NOT NULL)');
  await run(db, 'CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), course_id INTEGER NOT NULL REFERENCES courses(id))');
  await run(db, 'CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER NOT NULL REFERENCES enrollments(id), amount REAL NOT NULL, status TEXT NOT NULL)');
  await run(db, 'CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT NOT NULL, created_at DATETIME NOT NULL)');
  const seedSalt = crypto.randomBytes(16);
  const seedPasswordHash = `scrypt$${seedSalt.toString('hex')}$${crypto.scryptSync(crypto.randomBytes(32), seedSalt, 64).toString('hex')}`;
  await run(db, "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", ['Leonan', 'leonan@fullcycle.com.br', seedPasswordHash]);
  await run(db, "INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)", ['Clean Architecture', 997, 'Docker', 497]);
  await run(db, 'INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
  await run(db, 'INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997, ?)', ['PAID']);
}

module.exports = { openDatabase, run, get, all, initializeDatabase };

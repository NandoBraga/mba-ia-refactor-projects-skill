const sqlite3 = require('sqlite3').verbose();
const crypto = require('crypto');
const { promisify } = require('util');
const config = require('../config');
const scrypt = promisify(crypto.scrypt);

class Database {
    constructor() {
        this.db = new sqlite3.Database(config.dbPath);
        this.transactionQueue = Promise.resolve();
        this.activeTransaction = null;
    }

    run(sql, params = []) {
        if (this.activeTransaction) return this.activeTransaction.then(() => this.run(sql, params));
        return this._run(sql, params);
    }

    _run(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.db.run(sql, params, function onRun(error) {
                if (error) return reject(error);
                resolve({ id: this.lastID, changes: this.changes });
            });
        });
    }

    get(sql, params = []) {
        if (this.activeTransaction) return this.activeTransaction.then(() => this.get(sql, params));
        return this._get(sql, params);
    }

    _get(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.db.get(sql, params, (error, row) => error ? reject(error) : resolve(row));
        });
    }

    all(sql, params = []) {
        if (this.activeTransaction) return this.activeTransaction.then(() => this.all(sql, params));
        return this._all(sql, params);
    }

    _all(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.db.all(sql, params, (error, rows) => error ? reject(error) : resolve(rows));
        });
    }

    transaction(callback) {
        const operation = this.transactionQueue.then(async () => {
            let release;
            this.activeTransaction = new Promise((resolve) => { release = resolve; });
            const tx = {
                run: (sql, params = []) => this._run(sql, params),
                get: (sql, params = []) => this._get(sql, params),
                all: (sql, params = []) => this._all(sql, params)
            };
            try {
                await tx.run('BEGIN IMMEDIATE');
                const result = await callback(tx);
                await tx.run('COMMIT');
                return result;
            } catch (error) {
                try { await tx.run('ROLLBACK'); } catch (_) { /* preserve original error */ }
                throw error;
            } finally {
                this.activeTransaction = null;
                release();
            }
        });
        this.transactionQueue = operation.catch(() => {});
        return operation;
    }

    async init() {
        await this.run('PRAGMA foreign_keys = ON');
        await this.run('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT)');
        await this.run('CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
        await this.run('CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER, FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(course_id) REFERENCES courses(id))');
        await this.run('CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT, FOREIGN KEY(enrollment_id) REFERENCES enrollments(id))');
        await this.run('CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');

        const user = await this.get('SELECT id FROM users LIMIT 1');
        if (!user) {
            if (config.initialUserPassword.length < 12) throw new Error('INITIAL_USER_PASSWORD must contain at least 12 characters when initializing an empty database');
            await this.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', await hashPassword(config.initialUserPassword)]);
            await this.run('INSERT INTO courses (title, price, active) VALUES (?, ?, ?), (?, ?, ?)', ['Clean Architecture', 997, 1, 'Docker', 497, 1]);
            const enrollment = await this.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [1, 1]);
            await this.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollment.id, 997, 'PAID']);
        }
    }
}

function hashPassword(password) {
    const salt = crypto.randomBytes(16).toString('hex');
    return scrypt(password, salt, 64).then((hash) => `${salt}:${hash.toString('hex')}`);
}

function verifyPassword(password, stored) {
    const [salt, expected] = String(stored).split(':');
    if (!salt || !/^[a-f\d]{128}$/i.test(expected || '')) return Promise.resolve(false);
    return scrypt(password, salt, 64).then((actual) => crypto.timingSafeEqual(actual, Buffer.from(expected, 'hex')));
}

module.exports = { Database, hashPassword, verifyPassword };

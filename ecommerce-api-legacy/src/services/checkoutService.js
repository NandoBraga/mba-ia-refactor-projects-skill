const { hashPassword, verifyPassword } = require('../repositories/database');
const PAYMENT_STATUS = require('../config/paymentStatus');

function createCheckoutService(db) {
    return {
        async checkout({ name, email, password, courseId, card }) {
            if (typeof name !== 'string' || !name.trim() || typeof email !== 'string' || !email.trim() || typeof password !== 'string' || password.length < 12 || !Number.isInteger(Number(courseId)) || !card) {
                return { status: 400, body: 'Bad Request' };
            }

            const course = await db.get('SELECT * FROM courses WHERE id = ? AND active = 1', [courseId]);
            if (!course) return { status: 404, body: 'Curso não encontrado' };

            const user = await db.get('SELECT * FROM users WHERE email = ?', [email]);
            if (user && !(await verifyPassword(password, user.pass))) {
                return { status: 401, body: 'Credenciais inválidas' };
            }

            const status = String(card).startsWith('4') ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
            if (status === PAYMENT_STATUS.DENIED) return { status: 400, body: 'Pagamento recusado' };

            return db.transaction(async (tx) => {
                let checkoutUser = user;
                if (!checkoutUser) {
                    const result = await tx.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name.trim(), email.trim(), await hashPassword(password)]);
                    checkoutUser = { id: result.id };
                }
                const enrollment = await tx.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [checkoutUser.id, Number(courseId)]);
                await tx.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollment.id, course.price, status]);
                await tx.run('INSERT INTO audit_logs (action, created_at) VALUES (?, datetime(\'now\'))', [`Checkout curso ${courseId} por ${checkoutUser.id}`]);
                return { status: 200, body: { msg: 'Sucesso', enrollment_id: enrollment.id } };
            });
        }
    };
}

module.exports = createCheckoutService;

const PAYMENT_STATUS = require('../config/paymentStatus');

function createReportService(db) {
    return {
        async financialReport() {
            const rows = await db.all(
                'SELECT c.id AS course_id, c.title AS course, COALESCE(SUM(CASE WHEN p.status = ? THEN p.amount ELSE 0 END), 0) AS revenue, COUNT(DISTINCT e.user_id) AS students_count FROM courses c LEFT JOIN enrollments e ON e.course_id = c.id LEFT JOIN payments p ON p.enrollment_id = e.id GROUP BY c.id, c.title',
                [PAYMENT_STATUS.PAID]
            );
            const students = await db.all(
                'SELECT e.course_id, u.name AS student, COALESCE(p.amount, 0) AS paid FROM enrollments e JOIN users u ON u.id = e.user_id LEFT JOIN payments p ON p.enrollment_id = e.id'
            );
            const studentsByCourse = new Map();
            for (const student of students) {
                if (!studentsByCourse.has(student.course_id)) studentsByCourse.set(student.course_id, []);
                studentsByCourse.get(student.course_id).push({ student: student.student, paid: student.paid });
            }
            return rows.map((row) => ({
                course: row.course,
                revenue: row.revenue,
                students: studentsByCourse.get(row.course_id) || []
            }));
        }
    };
}

module.exports = createReportService;

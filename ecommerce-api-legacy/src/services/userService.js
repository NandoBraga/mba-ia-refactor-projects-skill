function createUserService(db) {
    return {
        async deleteUser(id) {
            await db.run('BEGIN');
            try {
                await db.run(
                    'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
                    [id]
                );
                await db.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
                const result = await db.run('DELETE FROM users WHERE id = ?', [id]);
                await db.run('COMMIT');
                return result;
            } catch (error) {
                await db.run('ROLLBACK');
                throw error;
            }
        }
    };
}

module.exports = createUserService;

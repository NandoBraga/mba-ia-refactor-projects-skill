function createUserService(db) {
    return {
        async deleteUser(id) {
            return db.transaction(async (tx) => {
                await tx.run(
                    'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
                    [id]
                );
                await tx.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
                const result = await tx.run('DELETE FROM users WHERE id = ?', [id]);
                return result;
            });
        }
    };
}

module.exports = createUserService;

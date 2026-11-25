function createUserService(db) {
    return {
        async deleteUser(id) {
            return db.run('DELETE FROM users WHERE id = ?', [id]);
        }
    };
}

module.exports = createUserService;

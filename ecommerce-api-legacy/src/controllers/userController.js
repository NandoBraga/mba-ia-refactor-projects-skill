function createUserController(userService) {
    return async (req, res, next) => {
        try {
            const result = await userService.deleteUser(req.params.id);
            if (result.changes === 0) return res.status(404).send('Usuário não encontrado');
            return res.send('Usuário deletado');
        } catch (error) {
            return next(error);
        }
    };
}

module.exports = createUserController;

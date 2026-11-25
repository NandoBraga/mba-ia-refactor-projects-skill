function createUserController(userService) {
    return async (req, res, next) => {
        try {
            await userService.deleteUser(req.params.id);
            return res.send('Usuário deletado');
        } catch (error) {
            return next(error);
        }
    };
}

module.exports = createUserController;

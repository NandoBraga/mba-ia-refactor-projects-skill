function createCheckoutController(checkoutService) {
    return async (req, res, next) => {
        try {
            const result = await checkoutService.checkout({
                name: req.body.usr,
                email: req.body.eml,
                password: req.body.pwd,
                courseId: req.body.c_id,
                card: req.body.card
            });
            return res.status(result.status).json(result.body);
        } catch (error) {
            return next(error);
        }
    };
}

module.exports = createCheckoutController;

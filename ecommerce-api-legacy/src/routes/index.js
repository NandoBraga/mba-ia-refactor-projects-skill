const express = require('express');
const crypto = require('crypto');
const config = require('../config');
const createCheckoutController = require('../controllers/checkoutController');
const createReportController = require('../controllers/reportController');
const createUserController = require('../controllers/userController');

function registerRoutes(app, services) {
    const router = express.Router();
    const reportController = createReportController(services.report);
    const userController = createUserController(services.user);
    const isAdmin = (req) => {
        const supplied = Buffer.from(req.get('x-admin-key') || '');
        const expected = Buffer.from(config.adminApiKey);
        return expected.length > 0 && supplied.length === expected.length && crypto.timingSafeEqual(supplied, expected);
    };
    router.post('/checkout', createCheckoutController(services.checkout));
    router.get('/admin/financial-report', (req, res, next) => {
        if (!isAdmin(req)) {
            return res.status(401).send('Não autorizado');
        }
        return reportController(req, res, next);
    });
    router.delete('/users/:id', async (req, res, next) => {
        if (!isAdmin(req)) {
            return res.status(401).send('Não autorizado');
        }
        return userController(req, res, next);
    });
    app.use('/api', router);
}

module.exports = registerRoutes;

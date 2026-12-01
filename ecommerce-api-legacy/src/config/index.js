const config = {
    port: Number(process.env.PORT || 3000),
    adminApiKey: process.env.ADMIN_API_KEY || '',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    initialUserPassword: process.env.INITIAL_USER_PASSWORD || '',
    dbPath: process.env.DB_PATH || ':memory:'
};

module.exports = config;

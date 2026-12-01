function errorHandler(error, req, res, next) {
    console.error('Request failed', { name: error.name, code: error.code });
    return res.status(500).send('Erro interno');
}

module.exports = errorHandler;

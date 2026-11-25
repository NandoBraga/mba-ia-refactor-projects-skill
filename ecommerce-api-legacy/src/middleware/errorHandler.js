function errorHandler(error, req, res, next) {
    req.log?.error({ err: error }, 'Request failed');
    return res.status(500).send('Erro interno');
}

module.exports = errorHandler;

function createReportController(reportService) {
    return async (req, res) => {
        try {
            return res.json(await reportService.financialReport());
        } catch (error) {
            return next(error);
        }
    };
}

module.exports = createReportController;

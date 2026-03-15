class ReportError(Exception):
    pass

class ValidationError(ReportError):
    pass

class QueryError(ReportError):
    pass

class DeliveryError(ReportError):
    pass

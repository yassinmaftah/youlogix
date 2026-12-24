class AppError(Exception):
    pass


class NotFoundError(AppError):
    pass


class ConflictError(AppError):
    pass


class BusinessRuleError(AppError):
    pass

class ExternalServiceError(AppError):
    pass


class ExternalServiceTimeoutError(AppError):
    pass

class UnauthorizedError(AppError):
    pass


class ForbiddenError(AppError):
    pass
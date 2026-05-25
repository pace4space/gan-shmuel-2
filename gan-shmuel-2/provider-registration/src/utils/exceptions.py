class RegistrationServiceException(Exception):
    pass


class DatabaseError(RegistrationServiceException):
    pass


class ValidationError(RegistrationServiceException):
    pass


class NotFoundError(RegistrationServiceException):
    pass


class DuplicateError(RegistrationServiceException):
    pass


class AlreadyApprovedError(RegistrationServiceException):
    pass


class BillingServiceError(RegistrationServiceException):
    pass

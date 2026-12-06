class AppBaseException(Exception):
    code: int
    message: str

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class UserAlreadyExistsError(AppBaseException):
    code = 400
    message = "User with this email already exists"


class UserNotFoundError(AppBaseException):
    code = 404
    message = "User not found"


class InvalidCredentialsError(AppBaseException):
    code = 401
    message = "Invalid credentials"

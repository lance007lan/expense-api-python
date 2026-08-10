class RepositoryError(Exception):
    pass


class AlreadyExists(RepositoryError):
    pass


class NotFound(RepositoryError):
    pass

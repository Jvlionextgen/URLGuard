class URLGuardError(Exception):
    pass


class InvalidURLError(URLGuardError):
    def __init__(self, message: str, raw_url: str = "") -> None:
        super().__init__(message)
        self.raw_url = raw_url


class AnalysisError(URLGuardError):
    pass

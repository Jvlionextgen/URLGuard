class URLGuardError(Exception):
    pass


class InvalidURLError(URLGuardError):
    def __init__(self, message: str, raw_url: str = "") -> None:
        super().__init__(message)
        self.raw_url = raw_url


class AnalysisError(URLGuardError):
    pass


class InvalidWeightError(URLGuardError):
    def __init__(self, weight: int) -> None:
        super().__init__(f"Weight must be 0-100, got {weight}")
        self.weight = weight


class InvalidScoreError(URLGuardError):
    def __init__(self, score: int) -> None:
        super().__init__(f"Score must be 0-100, got {score}")
        self.score = score

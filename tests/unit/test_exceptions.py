from urlguard.domain.exceptions import (
    AnalysisError,
    InvalidURLError,
    URLGuardError,
)


class TestURLGuardError:
    def test_is_base_exception(self) -> None:
        error = URLGuardError("something went wrong")
        assert isinstance(error, Exception)
        assert str(error) == "something went wrong"


class TestInvalidURLError:
    def test_inherits_from_base(self) -> None:
        error = InvalidURLError("not a url")
        assert isinstance(error, URLGuardError)

    def test_stores_raw_url(self) -> None:
        error = InvalidURLError("bad input", raw_url="not://valid")
        assert error.raw_url == "not://valid"

    def test_raw_url_defaults_to_empty(self) -> None:
        error = InvalidURLError("bad input")
        assert error.raw_url == ""


class TestAnalysisError:
    def test_inherits_from_base(self) -> None:
        error = AnalysisError("analysis failed")
        assert isinstance(error, URLGuardError)

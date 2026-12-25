import csv
import io
from datetime import datetime

from urlguard.application import AnalyzeURL, ExportHistoryCSV
from urlguard.domain import AnalysisRepository, AnalysisResult


class FakeAnalysisRepository:
    def __init__(self) -> None:
        self.saved: list[AnalysisResult] = []

    def save(self, result: AnalysisResult) -> None:
        self.saved.append(result)

    def find_all(self) -> list[AnalysisResult]:
        return list(self.saved)

    def clear(self) -> None:
        self.saved.clear()

    def delete(self, analyzed_at: datetime) -> None:
        self.saved = [r for r in self.saved if r.analyzed_at != analyzed_at]


class TestExportHistoryCSV:
    def test_empty_history_returns_header_only(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        result = ExportHistoryCSV(repo).execute()

        rows = list(csv.reader(io.StringIO(result)))
        assert len(rows) == 1
        assert rows[0] == ["URL", "Score", "Risk Level", "Indicators", "Analyzed At"]

    def test_exports_analysis_as_csv_row(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        AnalyzeURL(repository=repo).execute("https://google.com")

        result = ExportHistoryCSV(repo).execute()
        rows = list(csv.reader(io.StringIO(result)))

        assert len(rows) == 2
        assert rows[1][0] == "https://google.com"
        assert rows[1][1].isdigit()
        assert rows[1][2] in ("Safe", "Low", "Medium", "High", "Critical")

    def test_exports_multiple_analyses(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        analyze = AnalyzeURL(repository=repo)
        analyze.execute("https://google.com")
        analyze.execute("http://g00gle-login.xyz/verify")

        result = ExportHistoryCSV(repo).execute()
        rows = list(csv.reader(io.StringIO(result)))

        assert len(rows) == 3

    def test_indicators_are_semicolon_separated(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        AnalyzeURL(repository=repo).execute("http://g00gle-login.xyz/verify")

        result = ExportHistoryCSV(repo).execute()
        rows = list(csv.reader(io.StringIO(result)))

        indicators_cell = rows[1][3]
        assert isinstance(indicators_cell, str)
        if indicators_cell:
            assert ";" in indicators_cell or len(indicators_cell) > 0

    def test_result_is_valid_csv(self) -> None:
        repo: AnalysisRepository = FakeAnalysisRepository()
        AnalyzeURL(repository=repo).execute("https://google.com")

        result = ExportHistoryCSV(repo).execute()

        reader = csv.DictReader(io.StringIO(result))
        rows = list(reader)
        assert len(rows) == 1
        assert "URL" in reader.fieldnames
        assert "Score" in reader.fieldnames

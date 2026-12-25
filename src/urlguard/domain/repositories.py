from __future__ import annotations

from datetime import datetime
from typing import Protocol

from urlguard.domain.entities import AnalysisResult


class AnalysisRepository(Protocol):
    def save(self, result: AnalysisResult) -> None: ...

    def find_all(self) -> list[AnalysisResult]: ...

    def clear(self) -> None: ...

    def delete(self, analyzed_at: datetime) -> None: ...


class SettingsRepository(Protocol):
    def get(self, key: str) -> str | None: ...

    def set(self, key: str, value: str) -> None: ...

    def delete(self, key: str) -> None: ...

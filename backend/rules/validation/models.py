"""Tipos de dados do sistema de validação arquitetônica."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Severity = Literal["PASS", "WARN", "FAIL"]

EPS = 1e-3
AREA_TOLERANCE = 0.95   # 5 % de tolerância sobre mínimos


@dataclass
class ValidationResult:
    check_id: str
    category: str
    description: str
    severity: Severity
    detail: str | None = None


@dataclass
class ValidationReport:
    results: list[ValidationResult] = field(default_factory=list)

    @property
    def has_blockers(self) -> bool:
        return any(r.severity == "FAIL" for r in self.results)

    @property
    def warning_count(self) -> int:
        return sum(1 for r in self.results if r.severity == "WARN")

    @property
    def pass_count(self) -> int:
        return sum(1 for r in self.results if r.severity == "PASS")

    @property
    def fail_count(self) -> int:
        return sum(1 for r in self.results if r.severity == "FAIL")

    @property
    def warnings(self) -> list[str]:
        return [
            f"[{r.check_id}] {r.description}" + (f" — {r.detail}" if r.detail else "")
            for r in self.results
            if r.severity == "WARN"
        ]

    @property
    def failures(self) -> list[str]:
        return [
            f"[{r.check_id}] {r.description}" + (f" — {r.detail}" if r.detail else "")
            for r in self.results
            if r.severity == "FAIL"
        ]



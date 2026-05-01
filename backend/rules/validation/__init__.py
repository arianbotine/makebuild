"""
Validação arquitetônica — 38 verificações em 7 categorias (Seção 19).

Uso:
    from rules.validation import run_full_validation, ValidationReport
    report = run_full_validation(floor_plan_output, house_input, terrain, setbacks, orientation)
"""

from rules.validation.models import ValidationResult, ValidationReport
from rules.validation.runner import run_full_validation

__all__ = ["ValidationResult", "ValidationReport", "run_full_validation"]

import re
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from ..schema.schema import FieldDefinition, SchemaDefinition

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class ValidationError(Exception):
    pass


class ValidationResult:
    def __init__(self) -> None:
        self.errors: List[Dict[str, str]] = []

    def add(self, field_name: str, message: str) -> None:
        self.errors.append({"field": field_name, "message": message})

    def is_valid(self) -> bool:
        return len(self.errors) == 0


class Validator:
    def __init__(self, schema: SchemaDefinition) -> None:
        self.schema = schema

    def validate(self, record: Dict[str, Any]) -> ValidationResult:
        result = ValidationResult()

        for field in self.schema.fields:
            value = record.get(field.name)

            if field.required and self._is_missing(value):
                result.add(field.name, "required field is missing or empty")
                continue

            if value is None:
                continue

            if not self._type_matches(field, value):
                result.add(field.name, f"invalid type for {field.type}: {value!r}")
                continue

            if field.validator == "email" and not self._is_valid_email(value):
                result.add(field.name, f"invalid email format: {value!r}")

            if field.pattern and isinstance(value, str):
                if re.fullmatch(field.pattern, value) is None:
                    result.add(field.name, f"value does not match pattern {field.pattern}: {value!r}")

            if field.minimum is not None or field.maximum is not None:
                self._validate_range(field, value, result)

        return result

    def _is_missing(self, value: Any) -> bool:
        return value is None or (isinstance(value, str) and value.strip() == "")

    def _type_matches(self, field: FieldDefinition, value: Any) -> bool:
        if field.type == "str":
            return isinstance(value, str)
        if field.type == "int":
            return isinstance(value, int) and not isinstance(value, bool)
        if field.type == "decimal":
            return isinstance(value, Decimal)
        if field.type == "date":
            if isinstance(value, str):
                try:
                    datetime.fromisoformat(value)
                    return True
                except ValueError:
                    return False
            return False
        return True

    def _is_valid_email(self, value: Any) -> bool:
        return isinstance(value, str) and EMAIL_PATTERN.fullmatch(value) is not None

    def _validate_range(
        self, field: FieldDefinition, value: Any, result: ValidationResult
    ) -> None:
        if field.type in {"int", "decimal"} and value is not None:
            try:
                actual = Decimal(value) if field.type == "decimal" else Decimal(int(value))
            except (ValueError, TypeError, ArithmeticError):
                result.add(field.name, f"unable to evaluate range for value: {value!r}")
                return

            if field.minimum is not None and actual < Decimal(field.minimum):
                result.add(field.name, f"value {value!r} is less than minimum {field.minimum}")
            if field.maximum is not None and actual > Decimal(field.maximum):
                result.add(field.name, f"value {value!r} is greater than maximum {field.maximum}")

        if field.type == "str" and isinstance(value, str):
            length = len(value)
            if field.minimum is not None and length < int(field.minimum):
                result.add(field.name, f"value length {length} is less than minimum {field.minimum}")
            if field.maximum is not None and length > int(field.maximum):
                result.add(field.name, f"value length {length} is greater than maximum {field.maximum}")

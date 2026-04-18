from decimal import Decimal
from typing import Any, Dict, Iterable, Optional

from .schema import FieldDefinition, SchemaDefinition
from ..normalization.amount_utils import normalize_amount
from ..normalization.cleaner import normalize_text
from ..normalization.date_utils import normalize_date
from ..validation.validator import ValidationError

TYPE_NORMALIZERS = {
    "str": normalize_text,
    "int": lambda value: int(normalize_text(value)) if normalize_text(value) != "" else None,
    "decimal": normalize_amount,
    "date": normalize_date,
}


class SchemaMapper:
    """Map raw input records into a canonical schema with normalization.

    Supports wrapped records where the actual fields are provided under
    `extracted_fields`, with optional metadata such as `document_id`.
    """

    def __init__(self, schema: SchemaDefinition):
        self.schema = schema
        self.logger = None

    def map_record(self, raw_record: Dict[str, Any]) -> Dict[str, Any]:
        raw_record = self._unwrap_record(raw_record)
        mapped_record: Dict[str, Any] = {}
        unmatched_keys = set(raw_record.keys())

        for field in self.schema.fields:
            source_key = self._find_source_key(field, raw_record)
            value = raw_record.get(source_key, None) if source_key else None
            normalized = self._normalize_field(field, value)

            if normalized is None and field.default is not None:
                normalized = self._normalize_field(field, field.default)

            mapped_record[field.name] = normalized
            if source_key:
                unmatched_keys.discard(source_key)

        if unmatched_keys:
            raise ValidationError(
                f"Unmapped fields present in input: {sorted(unmatched_keys)}"
            )

        return mapped_record

    def _unwrap_record(self, raw_record: Dict[str, Any]) -> Dict[str, Any]:
        """Extract the nested input record from `extracted_fields` when present."""
        if not isinstance(raw_record, dict):
            return raw_record

        extracted_fields = raw_record.get("extracted_fields")
        if isinstance(extracted_fields, dict):
            return dict(extracted_fields)

        return raw_record

    def _find_source_key(self, field: FieldDefinition, raw_record: Dict[str, Any]) -> Optional[str]:
        for key in raw_record:
            if field.matches(key):
                return key
        return None

    def _normalize_field(self, field: FieldDefinition, value: Any) -> Any:
        if value is None or value == "":
            return None

        normalizer = TYPE_NORMALIZERS.get(field.type, normalize_text)
        try:
            normalized = normalizer(value)
        except (ValueError, TypeError) as exc:
            raise ValidationError(
                f"Failed to normalize field '{field.name}' from value={value!r}: {exc}"
            )

        if field.type == "decimal" and isinstance(normalized, Decimal):
            normalized = normalized.quantize(Decimal("0.01"))

        return normalized

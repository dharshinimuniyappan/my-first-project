from dataclasses import dataclass
from typing import Any, Iterable, List, Optional, Tuple


@dataclass(frozen=True)
class FieldDefinition:
    name: str
    aliases: Tuple[str, ...]
    required: bool = False
    type: str = "str"
    default: Any = None
    validator: Optional[str] = None
    pattern: Optional[str] = None
    minimum: Any = None
    maximum: Any = None

    def matches(self, key: str) -> bool:
        normalized_key = str(key).strip().lower()
        return normalized_key in {alias.strip().lower() for alias in self.aliases}


@dataclass
class SchemaDefinition:
    fields: List[FieldDefinition]

    @classmethod
    def from_definitions(cls, definitions: Iterable[dict]) -> "SchemaDefinition":
        fields: List[FieldDefinition] = []
        for raw in definitions:
            aliases = tuple(raw.get("aliases", [raw["name"]]))
            fields.append(
                FieldDefinition(
                    name=str(raw["name"]),
                    aliases=aliases,
                    required=bool(raw.get("required", False)),
                    type=str(raw.get("type", "str")),
                    default=raw.get("default"),
                    validator=raw.get("validator"),
                    pattern=raw.get("pattern"),
                    minimum=raw.get("minimum"),
                    maximum=raw.get("maximum"),
                )
            )
        return cls(fields)

    def get_field(self, name: str) -> Optional[FieldDefinition]:
        normalized = name.strip().lower()
        for field in self.fields:
            if field.name.strip().lower() == normalized:
                return field
        return None

    def find_field_for_key(self, key: str) -> Optional[FieldDefinition]:
        for field in self.fields:
            if field.matches(key):
                return field
        return None

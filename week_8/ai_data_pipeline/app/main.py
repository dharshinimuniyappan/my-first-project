"""Main app entrypoint for the data standardization and schema mapping agent.

This module loads raw records, maps wrapper-style records with nested
`extracted_fields`, validates the normalized output, and writes cleaned JSON.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import INPUT_PATH, OUTPUT_PATH, DEFAULT_SCHEMA
from .schema.mapper import SchemaMapper
from .schema.schema import SchemaDefinition
from .validation.validator import ValidationResult, Validator, ValidationError
from .utils.logger import get_logger

logger = get_logger("ai_data_pipeline.app.main")


def load_records(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as source:
        data = json.load(source)

    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return data

    raise ValueError("Input JSON must be either an object or a list of objects.")


def _json_default(value: Any) -> Any:
    from decimal import Decimal

    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Object of type {value.__class__.__name__} is not JSON serializable")


def save_records(path: Path, records: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as target:
        json.dump(records, target, indent=2, ensure_ascii=False, default=_json_default)


def build_schema() -> SchemaDefinition:
    return SchemaDefinition.from_definitions(DEFAULT_SCHEMA)


def process_records(
    raw_records: List[Dict[str, Any]], output_path: Path | None = None
) -> Dict[str, List[Dict[str, Any]]]:
    output_path = output_path or OUTPUT_PATH

    schema = build_schema()
    mapper = SchemaMapper(schema)
    validator = Validator(schema)

    results: List[Dict[str, Any]] = []
    failures: List[Dict[str, Any]] = []

    for index, record in enumerate(raw_records):
        try:
            mapped_record = mapper.map_record(record)
        except ValidationError as exc:
            failures.append({"index": index, "error": str(exc), "record": record})
            continue

        validation_result = validator.validate(mapped_record)
        if validation_result.is_valid():
            results.append(mapped_record)
            continue

        failures.append({"index": index, "errors": validation_result.errors, "record": record})

    save_records(output_path, results)
    logger.info("Saved %d valid records to %s", len(results), output_path)

    if failures:
        logger.warning("Encountered %d invalid records", len(failures))
        for failure in failures:
            logger.info("Record %s failed: %s", failure["index"], failure.get("error") or failure.get("errors"))

    return {"results": results, "failures": failures}


def run(
    input_path: Path | None = None,
    output_path: Path | None = None,
    records: List[Dict[str, Any]] | None = None,
) -> Dict[str, List[Dict[str, Any]]]:
    if records is not None:
        return process_records(records, output_path=output_path)

    input_path = input_path or INPUT_PATH
    output_path = output_path or OUTPUT_PATH

    logger.info("Loading input data from %s", input_path)
    raw_records = load_records(input_path)

    return process_records(raw_records, output_path=output_path)


if __name__ == "__main__":
    run()

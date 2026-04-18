from decimal import Decimal

from ai_data_pipeline.app.config import DEFAULT_SCHEMA
from ai_data_pipeline.app.schema.mapper import SchemaMapper
from ai_data_pipeline.app.schema.schema import SchemaDefinition


def test_mapper_handles_wrapper_input_with_extracted_fields():
    schema = SchemaDefinition.from_definitions(DEFAULT_SCHEMA)
    mapper = SchemaMapper(schema)

    raw_record = {
        "document_id": "DOC001",
        "extracted_fields": {
            "record_id": "1004",
            "name": "Dinesh Kumar",
            "email": "dinesh.kumar@example.com",
            "payment": "$2,500.00",
            "created_at": "2025-12-31",
        },
    }

    mapped = mapper.map_record(raw_record)

    assert mapped == {
        "id": 1004,
        "customer_name": "Dinesh Kumar",
        "email": "dinesh.kumar@example.com",
        "amount": Decimal("2500.00"),
        "currency": "USD",
        "balance": Decimal("0.00"),
        "date": "2025-12-31",
    }

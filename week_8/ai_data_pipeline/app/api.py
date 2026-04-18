from pathlib import Path
from typing import Any, List, Optional

from fastapi import Body, FastAPI, HTTPException
from pydantic import BaseModel, Field

from .main import process_records, run


from pydantic import ConfigDict, ValidationError as PydanticValidationError, field_validator


class InputRecord(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(..., alias="record_id", description="Unique record id")
    customer: str = Field(..., alias="name", description="Customer name")
    email: str = Field(..., alias="email_address", description="Email address")
    total: str = Field(..., alias="payment", description="Amount string, e.g. $1234.56")
    balance: Optional[str] = Field(
        default=None,
        alias="balance",
        description="Balance amount, e.g. 100.00",
    )
    transaction_date: str = Field(
        ..., alias="created_at", description="Transaction date, e.g. 2025-12-01"
    )
    currency_code: Optional[str] = Field(
        default=None,
        description="Optional currency code, e.g. USD",
    )

    @field_validator("id", mode="before")
    def coerce_id(cls, value):
        return str(value)

    @field_validator("total", mode="before")
    def coerce_total(cls, value):
        return str(value)

    @field_validator("balance", mode="before")
    def coerce_balance(cls, value):
        return str(value) if value is not None else None


class RunRequest(BaseModel):
    records: Optional[List[Any]] = Field(
        default=None,
        description="Optional list of raw input records. If omitted, the default input file is used.",
    )
    input_path: Optional[str] = Field(
        default=None,
        description="Optional path to the input JSON file. Used only when records are not provided.",
    )
    output_path: Optional[str] = Field(
        default=None,
        description="Optional path to the output JSON file.",
    )


def _unwrap_record(record: Any) -> Any:
    if isinstance(record, dict) and isinstance(record.get("extracted_fields"), dict):
        return dict(record["extracted_fields"])
    return record


app = FastAPI(
    title="Data Standardization + Schema Mapping Agent API",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.get("/")
def read_root() -> dict:
    return {"status": "ok", "message": "Data Standardization + Schema Mapping Agent is ready."}


@app.post("/run")
def run_pipeline(
    payload: Any = Body(
        ...,
        examples={
            "wrapper_record": {
                "summary": "Single wrapper-style extracted record",
                "description": "Send a single record wrapped with document_id and nested extracted_fields.",
                "value": {
                    "document_id": "DOC001",
                    "extracted_fields": {
                        "record_id": "1001",
                        "name": "Alice Smith",
                        "email": "alice@example.com",
                        "payment": "$1,234.56",
                        "created_at": "2025-12-01"
                    }
                },
            },
            "wrapper_records": {
                "summary": "Wrapper-style extracted records",
                "description": "Send records wrapped with document_id and nested extracted_fields.",
                "value": [
                    {
                        "document_id": "DOC001",
                        "extracted_fields": {
                            "record_id": "1001",
                            "name": "Alice Smith",
                            "email": "alice@example.com",
                            "payment": "$1,234.56",
                            "created_at": "2025-12-01"
                        }
                    }
                ],
            },
            "records_field": {
                "summary": "Records list payload",
                "description": "Send a payload with a records array of item objects.",
                "value": {
                    "records": [
                        {
                            "record_id": "1001",
                            "name": "Alice Smith",
                            "email_address": "alice@example.com",
                            "payment": "$1,234.56",
                            "created_at": "2025-12-01"
                        }
                    ]
                },
            },
        },
    )
) -> dict:
    try:
        if isinstance(payload, dict) and "extracted_fields" in payload:
            normalized_payload = [_unwrap_record(payload)]
            records = [InputRecord.model_validate(record).model_dump() for record in normalized_payload]
            result = process_records(records, output_path=None)
        elif isinstance(payload, list):
            normalized_payload = [_unwrap_record(record) for record in payload]
            records = [InputRecord.model_validate(record).model_dump() for record in normalized_payload]
            result = process_records(records, output_path=None)
        else:
            request = RunRequest.model_validate(payload)
            if request.records is not None:
                normalized_payload = [_unwrap_record(record) for record in request.records]
                records = [InputRecord.model_validate(record).model_dump() for record in normalized_payload]
                output_path = Path(request.output_path) if request.output_path else None
                result = process_records(records, output_path=output_path)
            else:
                input_path = Path(request.input_path) if request.input_path else None
                output_path = Path(request.output_path) if request.output_path else None
                result = run(input_path=input_path, output_path=output_path)

        return {"status": "success", "message": "Pipeline executed.", "data": result}
    except PydanticValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

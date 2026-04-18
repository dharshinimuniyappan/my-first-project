# Data Standardization + Schema Mapping Agent

A small, production-style data ingestion pipeline that:

- normalizes extracted data,
- validates against a canonical schema,
- supports wrapper records with nested `extracted_fields`, and
- writes cleaned output to `data/output.json`.

## Features

- Standardize extracted records into a canonical schema
- Normalize strings, decimals, and dates
- Validate required fields, email format, and numeric ranges
- Support wrapper input records with `document_id` plus nested `extracted_fields`
- Provide both CLI and FastAPI-compatible ingestion

## Example

The agent accepts wrapper-style input like:

```json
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
```

This is unwrapped and mapped into the canonical output schema:

```json
{
  "id": 1001,
  "customer_name": "Alice Smith",
  "email": "alice@example.com",
  "amount": "1234.56",
  "currency": "USD",
  "payment_method": "cash",
  "balance": "100.00",
  "date": "2025-12-01"
}
```

## Usage

From the repository root, run:

```bash
python -m ai_data_pipeline.main
```

The default input file is `ai_data_pipeline/data/input.json` and the cleaned output is written to `ai_data_pipeline/data/output.json`.

`input.json` may contain either:

- a single wrapper object like the example above, or
- an array of wrapper objects.

The pipeline always writes cleaned records as a JSON array, so even a single input object becomes a one-item standardized output list.

### Wrapper input sample

A ready-made wrapper input sample is available at:

- `ai_data_pipeline/data/wrapper_input.json`

### FastAPI Swagger UI

If you run the API from `ai_data_pipeline/app/api.py`, the Swagger UI exposes the `/run` endpoint with example payloads.

Start the API server:

```bash
uvicorn ai_data_pipeline.app.api:app --reload
```

Then open:

- `http://127.0.0.1:8000/docs`

Use the `POST /run` endpoint with either:

1. a list of wrapper records, or
2. a request body containing `records`.

## Quick Start Commands

### Install Dependencies
```bash
pip install -r ai_data_pipeline/requirements.txt
```

### Run Data Pipeline (CLI)
```bash
python -m ai_data_pipeline.main
```

### Run FastAPI Server
```bash
uvicorn ai_data_pipeline.app.api:app --reload
```

### Run Tests
```bash
python -m pytest tests/
```

### View API Documentation
After starting the server, visit:
- `http://127.0.0.1:8000/docs` (Swagger UI)
- `http://127.0.0.1:8000/redoc` (ReDoc)

## File structure

- `ai_data_pipeline/app/main.py` – pipeline entrypoint and record processing
- `ai_data_pipeline/app/schema/mapper.py` – schema mapping and normalization
- `ai_data_pipeline/app/validation/validator.py` – field validation logic
- `ai_data_pipeline/data/wrapper_input.json` – sample wrapper-style input
- `ai_data_pipeline/data/output.json` – generated normalized output

## Notes

- `document_id` is treated as metadata and is not part of the canonical output schema.
- The pipeline will normalize amounts, dates, and text to a consistent format.
- If a field is missing but has a default value, the default is applied automatically.

# Smart Document Reader FastAPI Application

## Setup Instructions

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
- Windows:
```bash
.\venv\Scripts\activate
```
- Unix/MacOS:
```bash
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
uvicorn app.main:app --reload
```
5. Set the `POPPLER_PATH` in the `.env` file to point to your local Poppler bin directory.

6. Ensure you have your Google API key set in the `.env` file.
    - I've used Google AI studio API key for LLM calls.
## API Documentation

Once the server is running, you can access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

### POST /api/verify
- Accepts PDF and JPG file uploads
- Extracts structured information using OCR and LLM
- Stores the extracted data in a database
- Returns extracted fields, confidence score, and processing status
- Validates file type before processing

#### Request Format
- Content-Type: multipart/form-data
- Body: `file` (PDF or JPG)

#### Response Format
```json
{
  "accountNumber": "string",
  "period": "string",
  "avgBalance": 0.0,
  "status": "string",
  "confidence": 0.0,
  "message": "string"
}
```
## Error Handling
- 400: Invalid file type, OCR failed to extract text
- 422: Response validation failed (Pydantic error)
- 500: Server processing error (OCR, LLM, or database failure)

### GET /api/documents
- Retrieves all stored document records from the database
- Returns a list of document records

#### Response Format
```json
[
  {
    "id": 0,
    "account_number": "string",
    "period": "string",
    "avg_balance": 0.0,
    "status": "string",
    "confidence": 0.0,
    "timestamp": "2023-10-26T10:00:00"
  }
]
```


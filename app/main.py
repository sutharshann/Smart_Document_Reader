import os
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from typing import List, Dict, Any

from app.schemas import VerificationResponse, ErrorResponse
from app.core.ocr_processor import extract_text_from_file
from app.core.llm_extractor import extract_document_info_llm
from app.core.db_manager import add_document_record, get_all_documents, init_db # init_db called on import

app = FastAPI(
    title="Smart Document Reader API",
    description="Reads, understands, and stores information from documents.",
    version="1.0.0",
)

# Define upload folder and ensure it exists
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Configure Tesseract and Poppler paths if necessary (from ocr_processor.py)
# These are usually set directly in ocr_processor.py based on your system setup.

@app.post("/api/verify", response_model=VerificationResponse, responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def verify_document(file: UploadFile = File(...)):
    """
    Endpoint to upload a document (PDF or JPG), extract information using OCR and LLM,
    and store the results.
    """
    # Initialize response fields with default values
    account_number = "unknown"
    period = "unknown"
    avg_balance = 0.0
    doc_status = "pending"  # Initialize status with default value
    confidence = 0.0
    
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=ErrorResponse(message="No filename provided").dict())

    allowed_extensions = {"pdf", "jpg", "jpeg"}
    if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(message=f"File type not allowed. Allowed extensions: {', '.join(allowed_extensions)}").dict()
        )

    try:
        # 1. OCR Processing (runs in a separate thread to not block event loop)
        print(f"Starting OCR for: {file.filename}")
        extracted_text = await extract_text_from_file(file)
        print(f"OCR completed for: {file.filename}. Text length: {len(extracted_text)}")

        if not extracted_text.strip():
            # If OCR yields empty text, it's likely a problem with the document or OCR setup
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorResponse(message="OCR failed to extract any text. Document might be blank or image-based.").dict()
            )

        # 2. LLM Extraction (runs in a separate thread to not block event loop)
        try:
            print(f"Starting LLM extraction for: {file.filename}")
            llm_extracted_data = await extract_document_info_llm(extracted_text, file.filename)
            print(f"LLM extraction completed for: {file.filename}. Data: {llm_extracted_data}")

            # Update values if LLM extraction was successful
            if llm_extracted_data and isinstance(llm_extracted_data, dict):
                account_number = llm_extracted_data.get("accountNumber", account_number)
                period = llm_extracted_data.get("period", period)
                avg_balance = llm_extracted_data.get("avgBalance", avg_balance)
                doc_status = llm_extracted_data.get("status", doc_status)
                confidence = llm_extracted_data.get("confidence", confidence)
        except Exception as e:
            print(f"LLM extraction failed: {e}")
            # Keep using default values set at the start

        # Ensure types are correct
        try:
            avg_balance = float(avg_balance) if avg_balance is not None else 0.0
            confidence = float(confidence) if confidence is not None else 0.0
        except (TypeError, ValueError) as e:
            print(f"Type conversion error: {e}")
            avg_balance = 0.0
            confidence = 0.0

        # Prepare for database insertion with guaranteed values
        db_record_data = {
            "account_number": str(account_number) if account_number is not None else "unknown",
            "period": str(period) if period is not None else "unknown",
            "avg_balance": avg_balance,
            "status": str(doc_status) if doc_status is not None else "pending",
            "confidence": confidence
        }

        # 3. Store Data in Database (runs in a separate thread)
        print(f"Storing record in DB for: {file.filename}")
        await add_document_record(**db_record_data)
        print(f"Record stored successfully for: {file.filename}")

        # 4. Prepare Success Response
        response_data = VerificationResponse(
            accountNumber=account_number,
            period=period,
            avgBalance=avg_balance,
            status=doc_status,
            confidence=confidence, # Including confidence score
            message=f"Document '{file.filename}' processed successfully."
        )

        return JSONResponse(content=response_data.dict(), status_code=status.HTTP_200_OK)

    except ValidationError as ve:
        print(f"Pydantic Validation Error: {ve}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=ErrorResponse(message=f"Response validation failed: {ve.errors()}").dict()
        )
    except RuntimeError as re: # Catches errors from OCR or LLM processing
        print(f"Runtime Error: {re}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(message=f"Document processing failed: {re}").dict()
        )
    except ValueError as ve: # Catches errors from type conversions or malformed LLM output
        print(f"Value Error: {ve}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(message=f"Data processing error: {ve}").dict()
        )
    except HTTPException as http_exc: # Re-raise specific HTTP exceptions
        raise http_exc
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(message=f"An unexpected internal server error occurred: {e}").dict()
        )

@app.get("/api/documents", response_model=List[Dict[str, Any]], responses={500: {"model": ErrorResponse}})
async def get_documents():
    """
    Endpoint to retrieve all stored document records.
    """
    try:
        documents = await get_all_documents()
        return JSONResponse(content=documents, status_code=status.HTTP_200_OK)
    except Exception as e:
        print(f"Error retrieving documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(message=f"Failed to retrieve documents: {e}").dict()
        )

print("FastAPI application loaded.")
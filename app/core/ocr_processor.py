import asyncio
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import io
import os
from fastapi import UploadFile
from dotenv import load_dotenv
import logging # Using logging for better error tracking

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Configuration ---
load_dotenv()
POPPLER_PATH_FROM_ENV = os.getenv("POPPLER_PATH")


pytesseract.pytesseract.tesseract_cmd = r"C:\Users\svenkatachalam1\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"


# --- Synchronous OCR Functions (to be run in threads) ---

def _ocr_image_sync(file_stream: io.BytesIO) -> str:
    """Synchronous OCR for JPG/JPEG images."""
    try:
        image = Image.open(file_stream)
        return pytesseract.image_to_string(image)
    except Exception as e:
        logger.error(f"Error during synchronous JPG OCR: {e}", exc_info=True)
        raise RuntimeError(f"Synchronous OCR failed for JPG: {e}") from e

def _ocr_pdf_sync(file_content: bytes, filename: str) -> str:
    """Synchronous OCR for PDF files."""
    temp_pdf_path = f"temp_upload_{os.urandom(8).hex()}.pdf" # Unique temp filename
    extracted_text_pages = []
    
    try:
        with open(temp_pdf_path, "wb") as f:
            f.write(file_content)
        
        # Prepare arguments for convert_from_path
        pdf2image_kwargs = {'thread_count': 2} # Use multiple threads for conversion
        
        poppler_path_to_use = None
        if POPPLER_PATH_FROM_ENV:
            poppler_path_to_use = POPPLER_PATH_FROM_ENV
            logger.info(f"Using POPPLER_PATH from .env: {poppler_path_to_use}")
        else:
            logger.info("POPPLER_PATH not set in .env. Relying on system PATH.")
            
        if poppler_path_to_use:
            pdf2image_kwargs['poppler_path'] = poppler_path_to_use

        # Convert PDF pages to images
        images = convert_from_path(temp_pdf_path, **pdf2image_kwargs)
        
        for i, img in enumerate(images):
            page_text = pytesseract.image_to_string(img)
            extracted_text_pages.append(page_text)
            logger.info(f"  Processed page {i+1}/{len(images)} of {filename}")
            
        return "\n".join(extracted_text_pages)
    except Exception as e:
        logger.error(f"Error during synchronous PDF OCR: {e}", exc_info=True)
        error_str = str(e)
        if "Poppler" in error_str or "pdftoppm" in error_str or "PATH" in error_str or "executable not found" in error_str:
            error_msg = (
                "Poppler not found or accessible. Please ensure Poppler's 'bin' directory is "
                "either in your system's PATH (user or system) or specified via POPPLER_PATH in your .env file. "
                "See README for installation details and common paths."
            )
            raise RuntimeError(error_msg) from e
        else:
            raise RuntimeError(f"Synchronous OCR failed for PDF: {e}") from e
    finally:
        # Clean up the temporary PDF file
        if os.path.exists(temp_pdf_path):
            try:
                os.remove(temp_pdf_path)
            except OSError as e:
                logger.warning(f"Could not remove temporary file {temp_pdf_path}: {e}")


# --- Asynchronous Wrapper Functions ---

async def extract_text_from_file(file_upload: UploadFile) -> str:
    """
    Extracts text from an uploaded PDF or JPG file using Tesseract OCR.
    Handles multi-page PDFs and attempts to locate Poppler for PDF conversion.
    """
    extracted_text = ""
    file_content = await file_upload.read()
    filename_lower = file_upload.filename.lower()

    # Use BytesIO for in-memory file operations
    file_stream = io.BytesIO(file_content)

    if filename_lower.endswith(".jpg") or filename_lower.endswith(".jpeg"):
        logger.info(f"Processing JPG: {file_upload.filename}")
        try:
            extracted_text = await asyncio.to_thread(_ocr_image_sync, file_stream)
            logger.info(f"OCR successful for JPG: {file_upload.filename}")
        except RuntimeError as e:
            logger.error(f"OCR Runtime Error for JPG: {e}", exc_info=True)
            raise e
        except Exception as e:
            logger.error(f"Unexpected error during JPG OCR: {e}", exc_info=True)
            raise RuntimeError(f"An unexpected error occurred during JPG OCR: {e}") from e

    elif filename_lower.endswith(".pdf"):
        logger.info(f"Processing PDF: {file_upload.filename}")
        try:
            extracted_text = await asyncio.to_thread(_ocr_pdf_sync, file_content, file_upload.filename)
            logger.info(f"OCR successful for PDF: {file_upload.filename}")
        except RuntimeError as e:
            logger.error(f"OCR Runtime Error for PDF: {e}", exc_info=True)
            raise e
        except Exception as e:
            logger.error(f"Unexpected error during PDF OCR: {e}", exc_info=True)
            raise RuntimeError(f"An unexpected error occurred during PDF OCR: {e}") from e
    else:
        # This case should ideally be caught by FastAPI's File type validation or earlier checks
        raise ValueError("Unsupported file format. Please upload a PDF or JPG.")

    return extracted_text
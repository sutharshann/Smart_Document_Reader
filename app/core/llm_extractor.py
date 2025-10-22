import asyncio
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from typing import Dict, Any, Optional

# Load environment variables from .env file
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise EnvironmentError("GOOGLE_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=GOOGLE_API_KEY)


MODEL_NAME = 'gemini-2.5-flash'

async def extract_document_info_llm(
    ocr_text: str,
    filename: str
) -> Dict[str, Any]:
    """
    Extracts structured document information using Google's Gemini API.
    Returns a dictionary containing extracted fields and a confidence score.
    """
    prompt = f"""
    You are an AI assistant specialized in extracting structured information from financial documents.
    Analyze the following OCR'd text from a document and extract the requested fields.
    Provide the output ONLY as a JSON object.

    Document Type: Account Statement (or Loan Agreement, if context implies)
    Filename: {filename}

    Fields to extract:
    1. accountNumber: The main account identifier (string). Can include hyphens or alphanumeric.
    2. period: The statement period (string, format like 'Jan-Dec 2024', 'Q1 2024', '2024').
    3. avgBalance: The average balance for the period (float). This might be explicitly labeled or derived.
    4. status: The status of the account or document (string, e.g., 'verified', 'pending', 'active', 'closed', 'approved').

    If a field is not found or cannot be confidently determined, use null for its value.
    Include a 'confidence' score (float between 0.0 and 1.0) representing your overall confidence in the extracted information.

    Text:
    ---
    {ocr_text}
    ---

    JSON Output:
    """

    try:
        # Call Gemini API directly
        model = genai.GenerativeModel(MODEL_NAME)
        response = await model.generate_content_async(prompt)
        llm_output_str = response.text

        # Attempt to parse the JSON output
        try:
            # Clean up potential markdown code blocks
            if llm_output_str.strip().startswith("```json"):
                llm_output_str = llm_output_str.strip()[7:-3].strip()
            elif llm_output_str.strip().startswith("```"):
                llm_output_str = llm_output_str.strip()[3:-3].strip()

            extracted_data = json.loads(llm_output_str)

            # Basic validation of extracted data structure and types
            # (LLM might not always return exactly what's asked for)
            result = {
                "accountNumber": str(extracted_data.get("accountNumber")) if extracted_data.get("accountNumber") is not None else None,
                "period": str(extracted_data.get("period")) if extracted_data.get("period") is not None else None,
                "avgBalance": float(extracted_data.get("avgBalance")) if extracted_data.get("avgBalance") is not None else None,
                "status": str(extracted_data.get("status")) if extracted_data.get("status") is not None else None,
                # Confidence should be provided by the LLM as requested in the prompt
                "confidence": float(extracted_data.get("confidence", 0.0)) if extracted_data.get("confidence") is not None else 0.0
            }

            # Ensure confidence is within bounds
            result["confidence"] = max(0.0, min(1.0, result["confidence"]))

            return result

        except json.JSONDecodeError as e:
            print(f"JSON Decode Error: {e}")
            print(f"LLM Raw Output: {llm_output_str}")
            # If JSON is malformed, we might still have partial data or can use default values
            # For this example, we'll raise an error, but in a real system, you might try to salvage
            raise ValueError(f"LLM returned invalid JSON: {e}") from e
        except (ValueError, TypeError) as e:
            print(f"Type Conversion Error: {e}")
            print(f"LLM Raw Output: {llm_output_str}")
            raise ValueError(f"LLM returned data with incorrect types: {e}") from e

    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        raise RuntimeError(f"LLM extraction failed: {e}") from e
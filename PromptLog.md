# AI Prompting and Development Log - Smart Document Reader

## Overview

This log documents the iterative process of developing the Smart Document Reader microservice, detailing the prompts used, AI responses, and the reasoning behind each step. The solution incorporates:

- **Framework**: FastAPI for performance and automatic documentation
- **Architecture**: Microservice-based design
- **Extraction Method**: LLM-based approach for flexibility and extensibility

## Phase 1: Framework Selection & Initial Microservice Setup

### Objective
Select a suitable framework and establish a basic FastAPI microservice with a file upload endpoint.

### Entry 1.1: Framework Comparison for Microservices

#### Prompt

I need to build a lightweight Python microservice to read and process documents.
What are the most suitable Python web frameworks for this task, considering requirements like "lightweight," ease of integration for OCR/LLM/DB, and performance?
List pros and cons for Flask, FastAPI, and Django.

#### AI Response (Summary/Key Snippets)

- **Flask**:
  - Recommended for lightweight nature
  - Offers flexibility and easy extension
  - Simple integration capabilities

- **FastAPI**:
  - Strong performance characteristics
  - Built-in OpenAPI documentation
  - Native Pydantic data validation
  - First-class async support

- **Django**:
  - Considered too comprehensive
  - Overkill for microservice architecture
  - More suited for full-stack applications

#### Reasoning & Context

**Goal**: To make an informed decision on the core framework for the microservice.

**AI's Contribution**: Provided a clear comparative analysis, helping to weigh the trade-offs.

**Decision Rationale**: 
- Choosing FastAPI for:
  - Built-in Pydantic data validation
  - Strong async foundation
  - Future scalability potential
  - Automatic API documentation
  - Modern development approach

### Entry 1.2: Basic FastAPI App Structure with File Upload

#### Prompt

Create a basic Python FastAPI application with a POST endpoint `/api/verify`.
This endpoint should:
- Accept file uploads (`.pdf` and `.jpg`)
- Use `Pydantic` for request validation
- Return JSON response for success/failure

#### AI Response (Summary/Key Snippets)

- **Core Implementation**:
  ```python
  # ... (AI-provided FastAPI code for file upload, response model, and initial saving) ...
  ```

- **Key Features**:
  - File upload handling with type validation
  - `Pydantic` models for request/response
  - Basic error handling structure

#### Reasoning & Context

**Goal**: To get a functional FastAPI skeleton with file upload handling and basic validation.

**AI's Contribution**: 
- Clean FastAPI structure implementation
- Demonstrated `Pydantic` for response modeling
- Efficient `UploadFile` handling with extension checking

**Implementation Plan**: 
- Adapt file handling for direct OCR processing
- Replace disk saving with memory-based approach
- Use `BytesIO` for temporary file handling
- Enhance error handling and response models

## Phase 2: Integrating OCR and Text Extraction

### Objective
Implement OCR to extract text from uploaded documents.

### Entry 2.1: Choosing an OCR Library and Basic Integration Strategy

#### Prompt
I have a FastAPI app with an async file upload endpoint. I need to integrate OCR to extract text from uploaded PDF and JPG files.
- Suggest a suitable Python OCR library that can handle both formats.
- Provide an example of how to integrate OCR (e.g., Tesseract via pytesseract, or EasyOCR) within the async FastAPI endpoint, considering that file processing might be I/O bound.

#### AI Response (Summary/Key Snippets)

**Recommendations**:
- pytesseract (with pdf2image for PDFs) or EasyOCR
- OCR operations are CPU-bound and might block the event loop
- Provided implementation examples for pytesseract and pdf2image

#### Reasoning & Context

**Goal**: To get text from uploaded files and ensure it doesn't block the FastAPI event loop.

**AI's Contribution**: Identified suitable OCR libraries and provided the pattern for handling blocking operations in an async framework.

#### Refinement/Decision

**Implementation Plan**:
- Use pytesseract for its maturity and widespread adoption
- Integrate pdf2image for PDF handling
- Add dependency on poppler-utils for pdf2image
- Utilize raw bytes from `UploadFile.read()` for processing

### Entry 2.2: Implementing Async OCR with PDF/JPG Handling


#### Prompt
Refactor the FastAPI `/api/verify` endpoint to:
- Receive the uploaded file (JPG or PDF).
- Process the file asynchronously using `asyncio.to_thread` (or equivalent if Python < 3.9) to run OCR.
- Use `pytesseract` and `pdf2image` for OCR.
- Handle both JPG (direct pytesseract) and PDF (convert pages first, then OCR each page).
- Concatenate text from all pages for PDFs.
- The OCR function should return the extracted text.
- Add basic error handling for OCR processes.

#### AI Response (Summary/Key Snippets)

**Core Implementation**:
- Provided a structure with an `async def process_file_ocr(file_content: bytes, filename: str)` function.
- Demonstrated saving `UploadFile` content to a temporary file-like object (e.g., `BytesIO`) or a temporary file on disk, which `pdf2image.convert_from_bytes` or `pytesseract` can then read.
- Used `asyncio.to_thread` to wrap the synchronous OCR calls.
- Included logic for differentiating JPG vs. PDF and concatenating text.

#### Reasoning & Context

**Goal**: To integrate OCR robustly into the FastAPI endpoint while respecting its async nature.

**AI's Contribution**: Provided the core logic for async OCR and handling different file types.

#### Refinement/Decision

**Implementation Plan**:
- Carefully manage temporary file handling or in-memory processing.
- Ensure `pytesseract` and `pdf2image` are correctly installed and configured on the server.
- Utilize raw bytes from `UploadFile.read()` for processing.
- Adapt the AI's code to read `file.file` (a `SpooledTemporaryFile`-like object) directly or to a `BytesIO` object for processing.
- Document the `poppler-utils` dependency.

## Phase 3: Field Extraction (LLM/Rules-based)

### Objective
Extract specific fields like account number, period, etc.

### Entry 3.1: Prompting for Field Extraction Strategy & Libraries

#### Prompt
I have the OCR'd text from an account statement. I need to extract structured data: "accountNumber", "period", "avgBalance", and "status".
- Suggest an approach using either LLMs or rules-based extraction (regex) suitable for FastAPI, providing Python code examples for each.

#### AI Response (Summary/Key Snippets)

**Rules-Based (Regex)**:
- Showed Python code with `re` module for common patterns, handling different data types.

**LLM-Based**:
- Demonstrated using Google's Gemini API for structured data extraction with JSON output format
- Discussed API key configuration and async integration with FastAPI

#### Reasoning & Context

**Goal**: To choose a method for extracting structured data from unstructured OCR text.

**AI's Contribution**: Laid out clear options with pros/cons and starter code.

#### Refinement/Decision

**Decision Rationale**: Although rules-based (regex) extraction is simpler for very predictable formats, I've decided to proceed with an LLM-based approach for field extraction.

#### Reasoning

- **Flexibility**: LLMs are inherently better at handling variations in document layout and phrasing, which is a common challenge with real-world documents.
- **Future Integration with Vector Search**: The "Creative Add-ons" mention vector search. LLMs are fundamental to generating embeddings for vector search. By using an LLM for extraction now, we are building a foundational piece that could more seamlessly integrate with a future vector search capability (e.g., for semantic similarity or content retrieval). This shows foresight and a connected system design.
- **Modern Approach**: Leveraging LLMs for information extraction is a powerful and increasingly standard technique.

#### Implementation Choice

I will proceed with integrating Google's Gemini API (LLM) to perform the field extraction, leveraging its strong structured data capabilities and cost-effective performance. The implementation will ensure asynchronous operation within the FastAPI endpoint using Google's generative AI Python client.

### Entry 3.2: Designing the LLM Prompt and Async Call Structure


#### Prompt
Given the OCR text, design a prompt for an LLM (like GPT-4) to extract specific fields: "accountNumber" (string), "period" (string, format like Jan-Dec 2024), "avgBalance" (float), and "status" (string, e.g., 'verified', 'pending').
- The LLM should return the output as a JSON object.
- Provide a Python async function that uses the OpenAI API to call the LLM with this prompt and returns the parsed JSON result.
- Include error handling for API calls and JSON parsing.

#### AI Response (Summary/Key Snippets)

**Core Implementation**:
- Provided a well-structured prompt: "Extract the following fields from the provided text and return them as a JSON object: accountNumber (string), period (string, format e.g., 'Jan-Dec 2024'), avgBalance (float), status (string, e.g., 'verified', 'pending'). Text:\n---\n{ocr_text}\n---".
- Included an async Python function using `google.generativeai` with the Gemini model and `json.loads` for parsing the response.
- Added comprehensive error handling for API calls, JSON parsing, and type validation.

#### Reasoning & Context

**Goal**: To implement the LLM-based extraction logic.

**AI's Contribution**: Provided a strong prompt and a robust async function structure for interacting with the OpenAI API.

#### Refinement/Decision

**Implementation Plan**:
- Configure Google API key securely through environment variables.
- Optimize prompt structure for Gemini model's JSON output format.
- Use Gemini's flash model for faster inference while maintaining accuracy.

## Phase 4: Data Storage

### Objective
Store the extracted information locally.

### Entry 4.1: SQLite Database Setup for FastAPI


#### Prompt
I need to store the extracted document data (accountNumber, period, avgBalance, status) locally using SQLite.
- Provide Python code for setting up a simple SQLite database and a table to store this data.
- Include functions to insert a new record and retrieve records.
- Show how to integrate these database operations into the async FastAPI `/api/verify` endpoint.

#### AI Response (Summary/Key Snippets)

**Core Implementation**:
- Provided SQL commands to create a `documents` table.
- Gave Python functions for `init_db()`, `add_document_record(...)`, and `get_all_documents()`.
- Showed how to integrate calls within the async endpoint, suggesting `asyncio.to_thread` for synchronous DB operations or using an async SQLite driver if available.

#### Reasoning & Context

**Goal**: To persist extracted data.

**AI's Contribution**: Generated the database schema and CRUD functions, along with guidance on integrating synchronous DB calls into an async framework.

#### Refinement/Decision

**Implementation Plan**:
- Use `sqlite3` and wrap its synchronous calls with `asyncio.to_thread` to keep the event loop responsive.
- Include logic to call `init_db` when the application starts.
- The database file (`.db`) will be included in the submission's sample data directory.

## Phase 5: Creative Add-ons & Refinements

### Objective
Implement synthetic PDF generation and explore other creative extensions.

### Entry 5.1: Generating Synthetic Account Statement PDFs with ReportLab


#### Prompt
Create a Python script using 'reportlab' to generate synthetic 12-month account statement PDFs.
- The PDFs should mimic a realistic layout and include fields like:
  - Account Holder Name, Account Number, Address
  - Statement Period (e.g., Jan-Dec 2024)
  - Opening Balance, Closing Balance, Average Balance
  - A simplified transaction list
  - A footer with company name.
- The script should allow for generating multiple PDFs with varied data.

#### AI Response (Summary/Key Snippets)

**Core Implementation**:
- Provided a Python script using `reportlab.platypus` (`SimpleDocTemplate`, `Paragraph`, `Spacer`, `Table`) to structure the PDF.
- Included example code for defining styles and adding text elements.
- Showed iteration to generate multiple PDFs with sample data.

#### Reasoning & Context

**Goal**: To fulfill the "Generate synthetic PDFs via prompts" creative add-on, crucial for testing OCR and extraction without real documents.

**AI's Contribution**: Gave a solid framework for PDF generation.

#### Refinement/Decision

**Implementation Plan**:
- Use this script as the source for our `sample_data` in the submission.
- Ensure the generated text has patterns that the LLM can attempt to parse, rather than relying solely on strict regex, given our decision in Phase 3.
- Make sure the generated PDFs are diverse enough in their content to test the LLM's extraction capabilities.

### Entry 5.2: Exploring Vector Search (Conceptual)


#### Prompt
How can I integrate vector search for document similarity into the Smart Document Reader?
- What are the typical steps involved in indexing documents and querying them using vector embeddings?
- Suggest Python libraries for embedding generation and vector storage.

#### AI Response (Summary/Key Snippets)

**Core Concepts**:
- Explained text embedding generation (e.g., `Sentence-Transformers`).
- Suggested vector databases (`Pinecone`, `ChromaDB`, `Weaviate`) or libraries (`FAISS`).
- Outlined a workflow: Extract text -> Generate Embeddings -> Index Embeddings -> Query with Embeddings.

#### Reasoning & Context

**Goal**: To conceptually explore the "add vector search" creative add-on.

**AI's Contribution**: Provided a clear overview of the technology and tools.

#### Refinement/Decision

**Decision Rationale**:
- Implementing full vector search is beyond the scope of this initial task, but understanding its principles is valuable for the prompt log.
- Given that I've chosen an LLM for extraction (Entry 3.1), the path to integrating vector search (which relies heavily on text embeddings generated by LLM-related models) is now clearer.
- I will document my understanding of how it would be done and mention it as a significant future enhancement.
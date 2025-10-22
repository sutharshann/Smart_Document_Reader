from pydantic import BaseModel, Field
from typing import Optional

class VerificationResponse(BaseModel):
    accountNumber: Optional[str] = None
    period: Optional[str] = None
    avgBalance: Optional[float] = None
    status: Optional[str] = None
    confidence: float = Field(..., ge=0, le=1)
    message: str

class ErrorResponse(BaseModel):
    status: str = "error"
    message: str
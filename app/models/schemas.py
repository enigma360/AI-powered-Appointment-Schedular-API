from pydantic import BaseModel, Field
from typing import Optional, Literal


class OCRResponse(BaseModel):
    """Step 1: OCR/Text Extraction Response"""
    raw_text: str = Field(..., description="Extracted or input text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="OCR confidence score")


class Entities(BaseModel):
    """Extracted entities from text"""
    date_phrase: Optional[str] = Field(None, description="Extracted date phrase")
    time_phrase: Optional[str] = Field(None, description="Extracted time phrase")
    department: Optional[str] = Field(None, description="Extracted department/service")


class EntityExtractionResponse(BaseModel):
    """Step 2: Entity Extraction Response"""
    entities: Entities
    entities_confidence: float = Field(..., ge=0.0, le=1.0, description="Entity extraction confidence")


class Normalized(BaseModel):
    """Normalized date and time"""
    date: str = Field(..., description="ISO formatted date (YYYY-MM-DD)")
    time: str = Field(..., description="24-hour time format (HH:MM)")
    tz: str = Field(default="Asia/Kolkata", description="Timezone")


class NormalizationResponse(BaseModel):
    """Step 3: Normalization Response"""
    normalized: Normalized
    normalization_confidence: float = Field(..., ge=0.0, le=1.0, description="Normalization confidence")


class Appointment(BaseModel):
    """Final appointment details"""
    department: str = Field(..., description="Department name")
    date: str = Field(..., description="ISO formatted date")
    time: str = Field(..., description="24-hour time format")
    tz: str = Field(default="Asia/Kolkata", description="Timezone")


class FinalAppointmentResponse(BaseModel):
    """Step 4: Final Appointment Response"""
    appointment: Appointment
    status: Literal["ok"] = "ok"


class ClarificationResponse(BaseModel):
    """Guardrail response when clarification is needed"""
    status: Literal["needs_clarification"] = "needs_clarification"
    message: str = Field(..., description="Clarification message")


class FullPipelineResponse(BaseModel):
    """Complete pipeline response with all steps"""
    step1_ocr: OCRResponse
    step2_entities: EntityExtractionResponse
    step3_normalization: NormalizationResponse
    step4_final: FinalAppointmentResponse | ClarificationResponse


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    details: Optional[str] = None

import logging
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import os
from dotenv import load_dotenv

from app.models.schemas import (
    OCRResponse,
    EntityExtractionResponse,
    NormalizationResponse,
    FinalAppointmentResponse,
    ClarificationResponse,
    FullPipelineResponse,
    ErrorResponse
)
from app.services.ocr_service import ocr_service
from app.services.entity_extraction_service import entity_extraction_service
from app.services.normalization_service import normalization_service
from app.utils.confidence import (
    normalize_department,
    calculate_overall_confidence,
    should_request_clarification
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Appointment Scheduler",
    description="Backend service for parsing appointment requests with OCR, entity extraction, and normalization",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "AI-Powered Appointment Scheduler API",
        "version": "1.0.0"
    }


@app.post("/api/step1/ocr", response_model=OCRResponse)
async def step1_ocr(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Step 1: OCR/Text Extraction
    Accepts either text input or image file
    """
    try:
        if text:
            # Process text input
            raw_text, confidence = ocr_service.extract_from_text(text)
        elif image:
            # Process image input
            image_bytes = await image.read()
            raw_text, confidence = ocr_service.extract_from_image(image_bytes)
        else:
            raise HTTPException(
                status_code=400,
                detail="Either 'text' or 'image' must be provided"
            )

        return OCRResponse(raw_text=raw_text, confidence=confidence)

    except Exception as e:
        logger.error(f"Step 1 OCR failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/step2/extract", response_model=EntityExtractionResponse)
async def step2_extract_entities(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Step 2: Entity Extraction
    First performs OCR (if image), then extracts entities
    """
    try:
        # Step 1: Get text
        if text:
            raw_text, _ = ocr_service.extract_from_text(text)
        elif image:
            image_bytes = await image.read()
            raw_text, _ = ocr_service.extract_from_image(image_bytes)
        else:
            raise HTTPException(
                status_code=400,
                detail="Either 'text' or 'image' must be provided"
            )

        # Step 2: Extract entities
        result = entity_extraction_service.extract_entities(raw_text)

        return EntityExtractionResponse(**result)

    except Exception as e:
        logger.error(f"Step 2 Entity Extraction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/step3/normalize", response_model=NormalizationResponse)
async def step3_normalize(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Step 3: Normalization
    Performs OCR, entity extraction, then normalizes date/time
    """
    try:
        # Step 1: Get text
        if text:
            raw_text, _ = ocr_service.extract_from_text(text)
        elif image:
            image_bytes = await image.read()
            raw_text, _ = ocr_service.extract_from_image(image_bytes)
        else:
            raise HTTPException(
                status_code=400,
                detail="Either 'text' or 'image' must be provided"
            )

        # Step 2: Extract entities
        entities_result = entity_extraction_service.extract_entities(raw_text)
        entities = entities_result["entities"]

        # Step 3: Normalize date/time
        result = normalization_service.normalize_datetime(
            entities.get("date_phrase"),
            entities.get("time_phrase")
        )

        return NormalizationResponse(**result)

    except Exception as e:
        logger.error(f"Step 3 Normalization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/api/step4/appointment",
    response_model=FinalAppointmentResponse | ClarificationResponse
)
async def step4_final_appointment(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Step 4: Final Appointment JSON
    Complete pipeline: OCR -> Entities -> Normalization -> Final output
    """
    try:
        # Step 1: Get text
        if text:
            raw_text, ocr_confidence = ocr_service.extract_from_text(text)
        elif image:
            image_bytes = await image.read()
            raw_text, ocr_confidence = ocr_service.extract_from_image(image_bytes)
        else:
            raise HTTPException(
                status_code=400,
                detail="Either 'text' or 'image' must be provided"
            )

        # Step 2: Extract entities
        entities_result = entity_extraction_service.extract_entities(raw_text)
        entities = entities_result["entities"]
        entities_confidence = entities_result["entities_confidence"]

        # Step 3: Normalize date/time
        norm_result = normalization_service.normalize_datetime(
            entities.get("date_phrase"),
            entities.get("time_phrase")
        )
        normalized = norm_result["normalized"]
        normalization_confidence = norm_result["normalization_confidence"]

        # Calculate overall confidence
        overall_confidence = calculate_overall_confidence(
            ocr_confidence,
            entities_confidence,
            normalization_confidence
        )

        # Check if clarification is needed (Guardrail)
        needs_clarification, message = should_request_clarification(
            entities,
            normalized,
            overall_confidence,
            threshold=0.5
        )

        if needs_clarification:
            return ClarificationResponse(
                status="needs_clarification",
                message=message
            )

        # Normalize department name
        department_normalized = normalize_department(entities.get("department"))

        # Build final appointment
        return FinalAppointmentResponse(
            appointment={
                "department": department_normalized,
                "date": normalized["date"],
                "time": normalized["time"],
                "tz": normalized["tz"]
            },
            status="ok"
        )

    except Exception as e:
        logger.error(f"Step 4 Final Appointment failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/full-pipeline", response_model=FullPipelineResponse)
async def full_pipeline(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Complete pipeline with all 4 steps visible
    Returns intermediate results from each step
    """
    try:
        # Step 1: OCR
        if text:
            raw_text, ocr_confidence = ocr_service.extract_from_text(text)
        elif image:
            image_bytes = await image.read()
            raw_text, ocr_confidence = ocr_service.extract_from_image(image_bytes)
        else:
            raise HTTPException(
                status_code=400,
                detail="Either 'text' or 'image' must be provided"
            )

        step1 = OCRResponse(raw_text=raw_text, confidence=ocr_confidence)

        # Step 2: Entity Extraction
        entities_result = entity_extraction_service.extract_entities(raw_text)
        step2 = EntityExtractionResponse(**entities_result)

        # Step 3: Normalization
        norm_result = normalization_service.normalize_datetime(
            step2.entities.date_phrase,
            step2.entities.time_phrase
        )
        step3 = NormalizationResponse(**norm_result)

        # Calculate overall confidence
        overall_confidence = calculate_overall_confidence(
            step1.confidence,
            step2.entities_confidence,
            step3.normalization_confidence
        )

        # Check for clarification
        needs_clarification, message = should_request_clarification(
            entities_result["entities"],
            norm_result["normalized"],
            overall_confidence,
            threshold=0.5
        )

        if needs_clarification:
            step4 = ClarificationResponse(
                status="needs_clarification",
                message=message
            )
        else:
            department_normalized = normalize_department(step2.entities.department)
            step4 = FinalAppointmentResponse(
                appointment={
                    "department": department_normalized,
                    "date": step3.normalized.date,
                    "time": step3.normalized.time,
                    "tz": step3.normalized.tz
                },
                status="ok"
            )

        return FullPipelineResponse(
            step1_ocr=step1,
            step2_entities=step2,
            step3_normalization=step3,
            step4_final=step4
        )

    except Exception as e:
        logger.error(f"Full pipeline failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)

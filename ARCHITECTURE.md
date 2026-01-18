# System Architecture

## Overview

The AI-Powered Appointment Scheduler is a multi-stage NLP pipeline that transforms unstructured text or images into structured appointment data.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                            │
│  (Browser, Postman, cURL, Mobile App, Web Frontend)            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP/HTTPS
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Server                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              API Endpoints Layer                          │  │
│  │  • /api/step1/ocr                                        │  │
│  │  • /api/step2/extract                                    │  │
│  │  • /api/step3/normalize                                  │  │
│  │  • /api/step4/appointment                                │  │
│  │  • /api/full-pipeline                                    │  │
│  └──────────────────────┬───────────────────────────────────┘  │
│                         │                                       │
│  ┌──────────────────────▼───────────────────────────────────┐  │
│  │              Services Layer                               │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐       │  │
│  │  │   OCR    │  │  Entity  │  │  Normalization   │       │  │
│  │  │ Service  │  │Extraction│  │     Service      │       │  │
│  │  │          │  │ Service  │  │                  │       │  │
│  │  │ EasyOCR  │  │  Groq AI │  │     Groq AI      │       │  │
│  │  └──────────┘  └──────────┘  └──────────────────┘       │  │
│  └──────────────────────┬───────────────────────────────────┘  │
│                         │                                       │
│  ┌──────────────────────▼───────────────────────────────────┐  │
│  │              Utilities Layer                              │  │
│  │  • Confidence calculation                                 │  │
│  │  • Department normalization                               │  │
│  │  • Guardrails & validation                                │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   External Services                             │
│  ┌──────────────┐                    ┌──────────────┐          │
│  │  Groq API    │                    │   EasyOCR    │          │
│  │  (LLM)       │                    │   Models     │          │
│  └──────────────┘                    └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Pipeline Flow

### Complete Request Flow

```
User Input (Text/Image)
    │
    ├─── If Text ──────────┐
    │                      │
    └─── If Image ─────────┤
                          │
                          ▼
                    ┌──────────┐
                    │  Step 1  │
                    │   OCR    │
                    └─────┬────┘
                          │
                    raw_text + confidence
                          │
                          ▼
                    ┌──────────┐
                    │  Step 2  │
                    │  Entity  │
                    │Extraction│
                    └─────┬────┘
                          │
            date_phrase, time_phrase, department
                          │
                          ▼
                    ┌──────────┐
                    │  Step 3  │
                    │   Norm.  │
                    └─────┬────┘
                          │
                ISO date + time + timezone
                          │
                          ▼
                    ┌──────────┐
                    │  Step 4  │
                    │Guardrails│
                    └─────┬────┘
                          │
            ┌─────────────┴─────────────┐
            │                           │
         ✅ OK                    ❌ Needs Clarification
            │                           │
            ▼                           ▼
    Final Appointment JSON      Clarification Message
```

---

## Component Details

### 1. API Endpoints Layer

**Technology**: FastAPI

**Responsibilities**:
- Request validation (Pydantic models)
- Routing to appropriate services
- Response formatting
- Error handling
- CORS management

**Key Files**:
- `app/main.py` - FastAPI application and routes

### 2. OCR Service

**Technology**: EasyOCR

**Responsibilities**:
- Extract text from images
- Handle various image formats
- Calculate OCR confidence
- Process noisy/scanned documents

**Flow**:
```
Image (bytes) → PIL Image → numpy array → EasyOCR → text + confidence
```

**Key Files**:
- `app/services/ocr_service.py`

**Why EasyOCR?**
- ✅ Free and open-source
- ✅ Works well with noisy images
- ✅ No API calls needed
- ✅ Supports multiple languages
- ✅ Good accuracy

### 3. Entity Extraction Service

**Technology**: Groq API (Llama 3.3 70B)

**Responsibilities**:
- Extract date phrases from natural language
- Extract time phrases
- Identify department/service
- Calculate extraction confidence

**Prompt Engineering**:
```
Input: "Book dentist next Friday at 3pm"

Prompt to LLM:
- Extract date_phrase: "next Friday"
- Extract time_phrase: "3pm"
- Extract department: "dentist"
- Return as JSON with confidence
```

**Key Files**:
- `app/services/entity_extraction_service.py`

**Why Groq?**
- ✅ Free tier available
- ✅ Fast inference (< 1 second)
- ✅ Good quality LLM (Llama 3.3)
- ✅ Simple API

### 4. Normalization Service

**Technology**: Groq API + python-dateutil + pytz

**Responsibilities**:
- Convert date phrases to ISO format
- Convert time phrases to 24-hour format
- Handle timezone (Asia/Kolkata)
- Validate date/time formats

**Examples**:
```
"next Friday" → "2025-09-26"
"3pm" → "15:00"
"tomorrow 10:30 AM" → "2025-09-20" + "10:30"
```

**Key Files**:
- `app/services/normalization_service.py`

### 5. Guardrails & Utilities

**Responsibilities**:
- Calculate overall confidence
- Department name normalization
- Ambiguity detection
- Clarification triggers

**Confidence Calculation**:
```python
overall_confidence = (
    ocr_confidence * 0.2 +
    entities_confidence * 0.3 +
    normalization_confidence * 0.5
)
```

**Guardrail Triggers**:
- Missing date: Clarification needed
- Missing time: Clarification needed
- Missing department: Clarification needed
- Overall confidence < 0.5: Clarification needed

**Key Files**:
- `app/utils/confidence.py`

---

## Data Models

### Pydantic Schemas

All API requests/responses use Pydantic for validation:

```python
# Step 1: OCR Response
{
    "raw_text": str,
    "confidence": float  # 0.0 to 1.0
}

# Step 2: Entity Extraction
{
    "entities": {
        "date_phrase": str | None,
        "time_phrase": str | None,
        "department": str | None
    },
    "entities_confidence": float
}

# Step 3: Normalization
{
    "normalized": {
        "date": str,  # YYYY-MM-DD
        "time": str,  # HH:MM
        "tz": str     # "Asia/Kolkata"
    },
    "normalization_confidence": float
}

# Step 4: Final Appointment (Success)
{
    "appointment": {
        "department": str,
        "date": str,
        "time": str,
        "tz": str
    },
    "status": "ok"
}

# Step 4: Clarification Needed
{
    "status": "needs_clarification",
    "message": str
}
```

---

## Technology Choices

### Backend: FastAPI

**Why FastAPI?**
- ✅ Modern, fast (built on Starlette)
- ✅ Automatic API documentation (Swagger)
- ✅ Native async support
- ✅ Pydantic integration for validation
- ✅ Type hints support
- ✅ Easy to learn and deploy

### OCR: EasyOCR

**Alternatives Considered**:
- Tesseract: Good but less accurate with noisy images
- Google Cloud Vision: Requires billing setup
- AWS Textract: Requires billing setup

**Why EasyOCR?**
- ✅ Completely free
- ✅ Works offline
- ✅ Better with noisy/handwritten text
- ✅ Easy to integrate

### AI/LLM: Groq (Llama 3.3)

**Alternatives Considered**:
- OpenAI GPT: Costs money (no free tier)
- Anthropic Claude: Costs money
- Local models (Ollama): Slower, requires GPU

**Why Groq?**
- ✅ Free tier (generous limits)
- ✅ Extremely fast inference
- ✅ Good quality (Llama 3.3 70B)
- ✅ Simple API
- ✅ No credit card required

### Date/Time Parsing: python-dateutil + pytz

**Why?**
- ✅ Standard Python libraries
- ✅ Reliable timezone handling
- ✅ Easy ISO format conversion
- ✅ Well-tested

---

## Scalability Considerations

### Current Architecture (MVP)

```
Single Server
    │
    ├─── FastAPI (async)
    ├─── EasyOCR (CPU)
    └─── Groq API (external)
```

**Limitations**:
- Single point of failure
- Limited by server CPU (for OCR)
- Limited by Groq API rate limits

### Scaling Strategy

**For Production**:

```
                    ┌─────────────┐
                    │Load Balancer│
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
    ┌─────▼─────┐    ┌─────▼─────┐    ┌─────▼─────┐
    │  Server 1 │    │  Server 2 │    │  Server 3 │
    │  FastAPI  │    │  FastAPI  │    │  FastAPI  │
    └─────┬─────┘    └─────┬─────┘    └─────┬─────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
                    ┌──────▼──────┐
                    │  OCR Queue  │
                    │   (Redis)   │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │OCR Workers  │
                    │  (Celery)   │
                    └─────────────┘
```

**Optimizations**:
1. **Horizontal Scaling**: Multiple FastAPI instances
2. **Task Queue**: Redis + Celery for OCR processing
3. **Caching**: Cache LLM responses for common queries
4. **CDN**: For serving static docs/images
5. **Database**: Store appointment history

---

## Security Considerations

### Current Implementation

1. **Environment Variables**: API keys in `.env` (not committed)
2. **CORS**: Enabled (restrict in production)
3. **Input Validation**: Pydantic models
4. **Error Handling**: No sensitive data in errors

### Production Hardening

1. **Authentication**: Add API key authentication
   ```python
   from fastapi.security import APIKeyHeader
   ```

2. **Rate Limiting**: Prevent abuse
   ```python
   from slowapi import Limiter
   ```

3. **HTTPS Only**: Force SSL/TLS

4. **Input Sanitization**: Validate image sizes/types

5. **Logging**: Audit logs for all requests

6. **Secrets Management**: Use HashiCorp Vault or AWS Secrets Manager

---

## Error Handling Strategy

### Error Types

1. **User Errors (4xx)**:
   - Missing input: 400
   - Invalid image: 400
   - Malformed request: 422

2. **Server Errors (5xx)**:
   - OCR failure: 500
   - LLM API failure: 500
   - Internal error: 500

### Error Response Format

```json
{
    "detail": "Human-readable error message",
    "error_type": "OCRError",
    "timestamp": "2025-01-17T10:30:00Z"
}
```

---

## Monitoring & Observability

### Recommended Additions

1. **Logging**:
   ```python
   import structlog
   logger = structlog.get_logger()
   logger.info("appointment_created", department="dentistry")
   ```

2. **Metrics**:
   - Request count by endpoint
   - Average confidence scores
   - OCR success rate
   - LLM API latency

3. **Tracing**:
   - OpenTelemetry for distributed tracing
   - Track request flow through pipeline

4. **Alerting**:
   - Low confidence rate > threshold
   - API error rate > threshold
   - Response time > SLA

---

## Testing Strategy

### Unit Tests

```python
# test_ocr_service.py
def test_text_extraction():
    text, conf = ocr_service.extract_from_text("Test")
    assert text == "Test"
    assert conf == 1.0

# test_entity_extraction.py
def test_extract_dentist_appointment():
    result = entity_extraction_service.extract_entities(
        "Book dentist next Friday at 3pm"
    )
    assert result["entities"]["department"] == "dentist"
```

### Integration Tests

```python
# test_api.py
def test_full_pipeline():
    response = client.post(
        "/api/full-pipeline",
        data={"text": "Book dentist next Friday at 3pm"}
    )
    assert response.status_code == 200
    assert response.json()["step4_final"]["status"] == "ok"
```

### End-to-End Tests

- Test with real images
- Test all departments
- Test edge cases (ambiguous dates, missing info)
- Test error scenarios

---

## Future Enhancements

### Short-term (1-2 weeks)

1. **Database Integration**: Store appointments
   ```python
   from sqlalchemy import create_engine
   # PostgreSQL for appointment history
   ```

2. **Webhook Support**: Notify external systems
   ```python
   @app.post("/api/appointments")
   async def create_appointment(appointment, webhook_url: str):
       # Create appointment
       # Call webhook with result
   ```

3. **Batch Processing**: Multiple appointments at once

### Medium-term (1-2 months)

1. **Multi-language Support**: Hindi, Spanish, etc.
2. **Voice Input**: Whisper API for voice → text
3. **Calendar Integration**: Google Calendar, Outlook
4. **SMS/Email Notifications**: Twilio, SendGrid

### Long-term (3-6 months)

1. **AI Suggestions**: Suggest optimal appointment times
2. **Conflict Detection**: Check against existing appointments
3. **Rescheduling**: Handle "reschedule my dentist appointment"
4. **Analytics Dashboard**: Appointment trends, busiest times

---

## Performance Benchmarks

### Expected Performance (MVP)

- **Text Input**: < 2 seconds
- **Image Input**: < 5 seconds
- **Throughput**: ~10 requests/second (single instance)

### Bottlenecks

1. **OCR Processing**: CPU-intensive (EasyOCR)
   - Solution: GPU support or cloud OCR
2. **LLM API**: Network latency
   - Solution: Caching common queries
3. **Cold Start**: First OCR takes time to load models
   - Solution: Keep-alive mechanism

---

## Deployment Architecture

### Development
```
Laptop → localhost:8000
```

### Staging
```
GitHub → Railway.app → https://staging.railway.app
```

### Production
```
GitHub → CI/CD (GitHub Actions)
    → Docker Build
    → Deploy to Cloud (AWS/Railway/Render)
    → Health Checks
    → Rollback if failed
```

---

## Conclusion

This architecture provides:
- ✅ Scalability through modular design
- ✅ Maintainability through clear separation of concerns
- ✅ Testability through service abstraction
- ✅ Extensibility for future features
- ✅ Cost-effectiveness using free-tier services

The system successfully transforms unstructured appointment requests into structured data while maintaining high accuracy through AI-powered guardrails.

---

## References

- FastAPI: https://fastapi.tiangolo.com/
- EasyOCR: https://github.com/JaidedAI/EasyOCR
- Groq: https://groq.com/
- Pydantic: https://docs.pydantic.dev/

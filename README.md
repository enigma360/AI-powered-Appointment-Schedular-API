# AI-Powered Appointment Scheduler Assistant

A lightweight backend service that parses natural language or document-based appointment requests and converts them into structured scheduling data. The system handles both typed text and noisy image inputs (scanned notes, emails) with OCR, entity extraction, normalization, and guardrails for ambiguity.

## Features

- **OCR Support**: Process both text and image inputs (scanned notes, emails)
- **Entity Extraction**: Extract date, time, and department using AI (Groq LLM)
- **Date/Time Normalization**: Convert natural language to ISO format in Asia/Kolkata timezone
- **Guardrails**: Automatic detection of ambiguous inputs with clarification requests
- **Multi-Step Pipeline**: Access individual steps or run complete pipeline
- **Free Resources**: Uses free-tier services (EasyOCR, Groq API)

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Input     │────▶│   Step 1    │────▶│   Step 2     │────▶│   Step 3     │
│ Text/Image  │     │  OCR/Text   │     │   Entity     │     │Normalization │
└─────────────┘     │ Extraction  │     │ Extraction   │     └──────────────┘
                    └─────────────┘     └──────────────┘            │
                           │                    │                    │
                           └────────────────────┴────────────────────┘
                                                │
                                                ▼
                                       ┌──────────────┐
                                       │   Step 4     │
                                       │ Guardrails & │
                                       │ Final JSON   │
                                       └──────────────┘
```

### Technology Stack

- **Backend Framework**: FastAPI
- **OCR Engine**: EasyOCR (free, supports noisy images)
- **AI/LLM**: Groq API with Llama 3.3 70B (free tier, fast inference)
- **Date/Time Parsing**: python-dateutil, pytz
- **Image Processing**: Pillow

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd app_schedular
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy example env file
   cp .env.example .env

   # Edit .env and add your Groq API key
   # Get free API key at: https://console.groq.com/
   ```

5. **Run the server**
   ```bash
   python -m app.main
   ```

   The API will be available at `http://localhost:8000`

6. **Access API documentation**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Health Check
```bash
GET /
```

### Step 1: OCR/Text Extraction
```bash
POST /api/step1/ocr
```
Extracts text from input (text or image).

**Request (Text)**:
```bash
curl -X POST "http://localhost:8000/api/step1/ocr" \
  -F "text=Book dentist next Friday at 3pm"
```

**Request (Image)**:
```bash
curl -X POST "http://localhost:8000/api/step1/ocr" \
  -F "image=@appointment_note.jpg"
```

**Response**:
```json
{
  "raw_text": "Book dentist next Friday at 3pm",
  "confidence": 0.90
}
```

### Step 2: Entity Extraction
```bash
POST /api/step2/extract
```
Extracts date, time, and department entities.

**Request**:
```bash
curl -X POST "http://localhost:8000/api/step2/extract" \
  -F "text=Book dentist next Friday at 3pm"
```

**Response**:
```json
{
  "entities": {
    "date_phrase": "next Friday",
    "time_phrase": "3pm",
    "department": "dentist"
  },
  "entities_confidence": 0.85
}
```

### Step 3: Normalization
```bash
POST /api/step3/normalize
```
Normalizes date/time to ISO format in Asia/Kolkata timezone.

**Request**:
```bash
curl -X POST "http://localhost:8000/api/step3/normalize" \
  -F "text=Book dentist next Friday at 3pm"
```

**Response**:
```json
{
  "normalized": {
    "date": "2025-09-26",
    "time": "15:00",
    "tz": "Asia/Kolkata"
  },
  "normalization_confidence": 0.90
}
```

### Step 4: Final Appointment
```bash
POST /api/step4/appointment
```
Complete pipeline with guardrails.

**Request**:
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=Book dentist next Friday at 3pm"
```

**Response (Success)**:
```json
{
  "appointment": {
    "department": "Dentistry",
    "date": "2025-09-26",
    "time": "15:00",
    "tz": "Asia/Kolkata"
  },
  "status": "ok"
}
```

**Response (Needs Clarification)**:
```json
{
  "status": "needs_clarification",
  "message": "Ambiguous: date is missing or ambiguous, time is missing or ambiguous. Please provide clearer date/time or department."
}
```

### Full Pipeline (All Steps)
```bash
POST /api/full-pipeline
```
Returns intermediate results from all 4 steps.

**Request**:
```bash
curl -X POST "http://localhost:8000/api/full-pipeline" \
  -F "text=Book dentist next Friday at 3pm"
```

**Response**:
```json
{
  "step1_ocr": {
    "raw_text": "Book dentist next Friday at 3pm",
    "confidence": 1.0
  },
  "step2_entities": {
    "entities": {
      "date_phrase": "next Friday",
      "time_phrase": "3pm",
      "department": "dentist"
    },
    "entities_confidence": 0.85
  },
  "step3_normalization": {
    "normalized": {
      "date": "2025-09-26",
      "time": "15:00",
      "tz": "Asia/Kolkata"
    },
    "normalization_confidence": 0.90
  },
  "step4_final": {
    "appointment": {
      "department": "Dentistry",
      "date": "2025-09-26",
      "time": "15:00",
      "tz": "Asia/Kolkata"
    },
    "status": "ok"
  }
}
```

## Sample Test Cases

### Test 1: Simple Text Input
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=Book dentist next Friday at 3pm"
```

### Test 2: Different Formats
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=Need cardiology appointment tomorrow 10:30 AM"
```

### Test 3: Ambiguous Input (Triggers Clarification)
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=book doctor sometime next week"
```

### Test 4: Image Input
```bash
# Create a test image with text
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "image=@test_appointment.jpg"
```

## Guardrails & Error Handling

The system implements multiple guardrails:

1. **Missing Information Detection**: Detects missing date, time, or department
2. **Confidence Thresholding**: Triggers clarification if overall confidence < 0.5
3. **Format Validation**: Validates date and time formats
4. **Ambiguity Detection**: Identifies ambiguous natural language inputs

When guardrails are triggered, the API returns:
```json
{
  "status": "needs_clarification",
  "message": "Ambiguous: date is missing or ambiguous. Please provide clearer date/time or department."
}
```

## Supported Departments

The system normalizes department names to standard formats:

- **Dentistry**: dentist, dental, teeth
- **General Medicine**: doctor, physician, gp
- **Cardiology**: cardio, cardiologist, heart
- **Orthopedics**: ortho, orthopedic, bone
- **Neurology**: neuro, neurologist, brain
- **Dermatology**: derma, dermatologist, skin
- **ENT**: ent, ear, nose, throat
- **Ophthalmology**: eye, ophthalmology, vision
- **Gynecology**: gynec, gynecologist, obgyn
- **Pediatrics**: pediatric, pediatrician, child, kids

## Date/Time Understanding

The system understands various date/time formats:

**Dates**:
- Relative: "tomorrow", "next Friday", "next week"
- Specific: "Jan 15", "15th January", "2025-01-15"

**Times**:
- 12-hour: "3pm", "3:30 PM", "3 o'clock"
- 24-hour: "15:00", "15:30"

All times are normalized to **Asia/Kolkata timezone**.

## Deployment

### Local with ngrok

1. **Install ngrok**: https://ngrok.com/download

2. **Run the FastAPI server**:
   ```bash
   python -m app.main
   ```

3. **In another terminal, start ngrok**:
   ```bash
   ngrok http 8000
   ```

4. **Use the ngrok URL** (e.g., `https://abc123.ngrok.io`) to access your API publicly

### Cloud Deployment (Free Options)

#### Railway.app
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

#### Render.com
1. Push code to GitHub
2. Connect Render to your repository
3. Select "Web Service"
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `python -m app.main`

## Project Structure

```
app_schedular/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ocr_service.py         # OCR processing
│   │   ├── entity_extraction_service.py  # AI entity extraction
│   │   └── normalization_service.py      # Date/time normalization
│   └── utils/
│       ├── __init__.py
│       └── confidence.py          # Confidence & guardrail utils
├── tests/                         # Test files
├── .env.example                   # Environment template
├── .gitignore
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API key for LLM (free at console.groq.com) | Yes |
| `PORT` | Server port (default: 8000) | No |
| `DEBUG` | Debug mode (default: True) | No |
| `TIMEZONE` | Timezone for normalization (default: Asia/Kolkata) | No |

## Getting Groq API Key (Free)

1. Visit https://console.groq.com/
2. Sign up for a free account
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key to your `.env` file

## Testing

Run the included test examples:

```bash
# Test text input
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=Book dentist next Friday at 3pm"

# Test full pipeline
curl -X POST "http://localhost:8000/api/full-pipeline" \
  -F "text=Need cardiology appointment tomorrow 10am"

# Test clarification trigger
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=book doctor"
```

## Troubleshooting

### EasyOCR Installation Issues
If you encounter issues with EasyOCR installation:
```bash
pip install easyocr --no-deps
pip install torch torchvision pillow numpy opencv-python-headless scikit-image
```

### Groq API Rate Limits
The free tier has rate limits. If you hit limits:
- Wait a few moments between requests
- Consider upgrading to paid tier
- Or use alternative LLM providers (OpenAI, Anthropic)

### Image Processing Errors
Ensure images are:
- Valid formats (JPEG, PNG)
- Not too large (< 5MB recommended)
- Readable text (not too blurry)

## Contributing

Contributions are welcome! Please follow these steps:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License

## Contact

For questions or support, please open an issue on GitHub.

---

Built with ❤️ using FastAPI, EasyOCR, and Groq AI

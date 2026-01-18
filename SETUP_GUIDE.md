# Quick Setup Guide

Follow these steps to get the AI-Powered Appointment Scheduler running in minutes!

## Prerequisites

- Python 3.8+ installed
- pip package manager
- Internet connection
- Text editor (VS Code, Notepad++, etc.)

## Step-by-Step Setup

### 1. Extract/Clone the Project

If you have a zip file:
```bash
# Extract the zip to a folder
cd app_schedular
```

If cloning from Git:
```bash
git clone <repository-url>
cd app_schedular
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` prefix in your terminal.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- FastAPI (web framework)
- EasyOCR (OCR engine)
- Groq (AI/LLM library)
- Other utilities

**Note:** First installation might take 5-10 minutes as it downloads OCR models.

### 4. Get Groq API Key (FREE)

1. Visit https://console.groq.com/
2. Click "Sign Up" (you can use Google/GitHub)
3. Once logged in, go to "API Keys"
4. Click "Create API Key"
5. Copy the key (starts with `gsk_...`)

### 5. Configure Environment

Create a `.env` file:

**Windows:**
```bash
copy .env.example .env
notepad .env
```

**Linux/Mac:**
```bash
cp .env.example .env
nano .env
```

Edit the file and add your key:
```
GROQ_API_KEY=gsk_your_actual_key_here
PORT=8000
DEBUG=True
TIMEZONE=Asia/Kolkata
```

Save and close the file.

### 6. Run the Server

**Option 1: Using the run script (Recommended)**
```bash
python run_server.py
```

**Option 2: Direct uvicorn**
```bash
python -m app.main
```

**Option 3: Using uvicorn command**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 7. Verify Installation

Open your browser and visit:
- http://localhost:8000 - Should show API info
- http://localhost:8000/docs - Interactive API documentation

You should see the Swagger UI with all endpoints!

### 8. Test the API

**Option 1: Using Swagger UI**
1. Go to http://localhost:8000/docs
2. Click on "POST /api/step4/appointment"
3. Click "Try it out"
4. Enter text: `Book dentist next Friday at 3pm`
5. Click "Execute"
6. See the JSON response!

**Option 2: Using cURL (Windows)**
```bash
curl_examples.bat
```

**Option 3: Using cURL (Linux/Mac)**
```bash
chmod +x curl_examples.sh
./curl_examples.sh
```

**Option 4: Using Postman**
1. Open Postman
2. Import `postman_collection.json`
3. Run any request!

## Common Issues & Solutions

### Issue 1: `GROQ_API_KEY not found`
**Solution:** Make sure you created `.env` file and added the API key correctly.

### Issue 2: Port 8000 already in use
**Solution:** Change PORT in `.env` to 8001 or any other free port.

### Issue 3: EasyOCR installation fails
**Solution:**
```bash
pip install easyocr --no-deps
pip install torch torchvision pillow numpy opencv-python-headless scikit-image
```

### Issue 4: Import errors
**Solution:** Make sure you're in the virtual environment (you should see `(venv)`) and all packages are installed.

### Issue 5: "Module not found"
**Solution:**
```bash
# Make sure you're in the project root directory
cd app_schedular
# Reinstall dependencies
pip install -r requirements.txt
```

## Quick Test Commands

Test each endpoint individually:

**1. Simple text appointment:**
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=Book dentist next Friday at 3pm"
```

**2. Different department:**
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=Need cardiology appointment tomorrow 10:30 AM"
```

**3. Test guardrails (ambiguous input):**
```bash
curl -X POST "http://localhost:8000/api/step4/appointment" \
  -F "text=book doctor"
```

This should return a clarification message!

## Next Steps

1. ✅ Test all endpoints using Swagger UI
2. ✅ Try the curl examples
3. ✅ Test with image inputs (if you have test images)
4. ✅ Read the main README.md for detailed API documentation
5. ✅ Deploy using ngrok or cloud platform (Railway, Render)

## Deployment with ngrok (Public Access)

1. **Install ngrok:** https://ngrok.com/download

2. **Run your server:**
   ```bash
   python run_server.py
   ```

3. **In a new terminal, start ngrok:**
   ```bash
   ngrok http 8000
   ```

4. **Copy the ngrok URL** (e.g., `https://abc123.ngrok.io`)

5. **Test publicly:**
   ```bash
   curl -X POST "https://abc123.ngrok.io/api/step4/appointment" \
     -F "text=Book dentist next Friday at 3pm"
   ```

Now anyone can access your API using the ngrok URL!

## Need Help?

- Check the main README.md for detailed documentation
- Visit http://localhost:8000/docs for interactive API docs
- Review curl_examples.sh for more test cases
- Open an issue on GitHub

---

Happy Scheduling! 🏥📅

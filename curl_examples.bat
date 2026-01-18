@echo off
REM AI-Powered Appointment Scheduler - cURL Examples for Windows
REM Make sure the server is running on http://localhost:8000

SET BASE_URL=http://localhost:8000

echo =========================================
echo AI Appointment Scheduler - API Tests
echo =========================================
echo.

REM Health Check
echo 1. Health Check
echo ---------------
curl -X GET "%BASE_URL%/"
echo.
echo.

REM Step 1 - OCR with Text
echo 2. Step 1 - OCR (Text Input)
echo ----------------------------
curl -X POST "%BASE_URL%/api/step1/ocr" -F "text=Book dentist next Friday at 3pm"
echo.
echo.

REM Step 2 - Entity Extraction
echo 3. Step 2 - Entity Extraction
echo ------------------------------
curl -X POST "%BASE_URL%/api/step2/extract" -F "text=Book dentist next Friday at 3pm"
echo.
echo.

REM Step 3 - Normalization
echo 4. Step 3 - Normalization
echo -------------------------
curl -X POST "%BASE_URL%/api/step3/normalize" -F "text=Book dentist next Friday at 3pm"
echo.
echo.

REM Step 4 - Final Appointment
echo 5. Step 4 - Final Appointment
echo ------------------------------
curl -X POST "%BASE_URL%/api/step4/appointment" -F "text=Book dentist next Friday at 3pm"
echo.
echo.

REM Full Pipeline
echo 6. Full Pipeline (All Steps)
echo -----------------------------
curl -X POST "%BASE_URL%/api/full-pipeline" -F "text=Book dentist next Friday at 3pm"
echo.
echo.

REM Test Case 1: Cardiology
echo 7. Test - Cardiology Appointment
echo ---------------------------------
curl -X POST "%BASE_URL%/api/step4/appointment" -F "text=Need cardiology appointment tomorrow 10:30 AM"
echo.
echo.

REM Test Case 2: Ambiguous Input
echo 8. Test - Ambiguous Input (Should trigger clarification)
echo ---------------------------------------------------------
curl -X POST "%BASE_URL%/api/step4/appointment" -F "text=book doctor"
echo.
echo.

REM Test Case 3: Different Format
echo 9. Test - Different Time Format
echo --------------------------------
curl -X POST "%BASE_URL%/api/step4/appointment" -F "text=orthopedic appointment next Monday at 14:00"
echo.
echo.

REM Test Case 4: Pediatrics
echo 10. Test - Pediatrics with Relative Date
echo -----------------------------------------
curl -X POST "%BASE_URL%/api/step4/appointment" -F "text=Book pediatrician next Monday 2pm for my child"
echo.
echo.

echo =========================================
echo All tests completed!
echo =========================================
pause

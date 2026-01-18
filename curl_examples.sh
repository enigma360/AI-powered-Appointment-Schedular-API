#!/bin/bash

# AI-Powered Appointment Scheduler - cURL Examples
# Make sure the server is running on http://localhost:8000

BASE_URL="http://localhost:8000"

echo "========================================="
echo "AI Appointment Scheduler - API Tests"
echo "========================================="
echo ""

# Health Check
echo "1. Health Check"
echo "---------------"
curl -X GET "$BASE_URL/" | jq .
echo -e "\n"

# Step 1 - OCR with Text
echo "2. Step 1 - OCR (Text Input)"
echo "----------------------------"
curl -X POST "$BASE_URL/api/step1/ocr" \
  -F "text=Book dentist next Friday at 3pm" | jq .
echo -e "\n"

# Step 2 - Entity Extraction
echo "3. Step 2 - Entity Extraction"
echo "------------------------------"
curl -X POST "$BASE_URL/api/step2/extract" \
  -F "text=Book dentist next Friday at 3pm" | jq .
echo -e "\n"

# Step 3 - Normalization
echo "4. Step 3 - Normalization"
echo "-------------------------"
curl -X POST "$BASE_URL/api/step3/normalize" \
  -F "text=Book dentist next Friday at 3pm" | jq .
echo -e "\n"

# Step 4 - Final Appointment
echo "5. Step 4 - Final Appointment"
echo "------------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=Book dentist next Friday at 3pm" | jq .
echo -e "\n"

# Full Pipeline
echo "6. Full Pipeline (All Steps)"
echo "-----------------------------"
curl -X POST "$BASE_URL/api/full-pipeline" \
  -F "text=Book dentist next Friday at 3pm" | jq .
echo -e "\n"

# Test Case 1: Cardiology
echo "7. Test - Cardiology Appointment"
echo "---------------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=Need cardiology appointment tomorrow 10:30 AM" | jq .
echo -e "\n"

# Test Case 2: Ambiguous Input
echo "8. Test - Ambiguous Input (Should trigger clarification)"
echo "---------------------------------------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=book doctor" | jq .
echo -e "\n"

# Test Case 3: Different Format
echo "9. Test - Different Time Format"
echo "--------------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=orthopedic appointment next Monday at 14:00" | jq .
echo -e "\n"

# Test Case 4: Pediatrics
echo "10. Test - Pediatrics with Relative Date"
echo "-----------------------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=Book pediatrician next Monday 2pm for my child" | jq .
echo -e "\n"

# Test Case 5: ENT
echo "11. Test - ENT Department"
echo "-------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=ENT specialist tomorrow 11am" | jq .
echo -e "\n"

# Test Case 6: Missing Time (Should trigger clarification)
echo "12. Test - Missing Time Information"
echo "------------------------------------"
curl -X POST "$BASE_URL/api/step4/appointment" \
  -F "text=Book dentist next Friday" | jq .
echo -e "\n"

echo "========================================="
echo "All tests completed!"
echo "========================================="

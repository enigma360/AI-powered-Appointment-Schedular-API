import os
import json
import logging
from groq import Groq
from typing import Dict, Any

logger = logging.getLogger(__name__)


class EntityExtractionService:
    """Service for extracting appointment entities using Groq LLM"""

    def __init__(self):
        """Initialize Groq client"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.warning("GROQ_API_KEY not set. Entity extraction will fail.")
            self.client = None
        else:
            self.client = Groq(api_key=api_key)
            logger.info("Groq client initialized successfully")

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract date, time, and department entities from text using LLM

        Args:
            text: Input text to extract entities from

        Returns:
            Dictionary with entities and confidence score
        """
        if not self.client:
            raise RuntimeError("Groq client not initialized. Please set GROQ_API_KEY.")

        prompt = f"""Extract appointment information from the following text.

Text: "{text}"

Extract these entities:
1. date_phrase: The phrase mentioning the date (e.g., "next Friday", "tomorrow", "Jan 15")
2. time_phrase: The phrase mentioning the time (e.g., "3pm", "15:00", "3 o'clock")
3. department: The service/department mentioned (e.g., "dentist", "doctor", "cardiology")

Return ONLY a valid JSON object with this exact structure:
{{
    "date_phrase": "extracted date phrase or null",
    "time_phrase": "extracted time phrase or null",
    "department": "extracted department or null",
    "confidence": 0.85
}}

Rules:
- Use null for missing entities
- confidence should be between 0.0 and 1.0
- Return ONLY the JSON, no additional text"""

        try:
            # Call Groq API using llama3 model (free tier)
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",  # Fast and free
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting structured information from text. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=200
            )

            # Parse response
            response_text = completion.choices[0].message.content.strip()
            logger.info(f"LLM response: {response_text}")

            # Extract JSON from response (in case LLM adds extra text)
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            result = json.loads(response_text)

            # Validate and structure response
            entities = {
                "date_phrase": result.get("date_phrase"),
                "time_phrase": result.get("time_phrase"),
                "department": result.get("department")
            }

            confidence = float(result.get("confidence", 0.85))

            # Adjust confidence based on completeness
            missing_count = sum(1 for v in entities.values() if not v)
            if missing_count > 0:
                confidence = max(0.3, confidence - (missing_count * 0.2))

            return {
                "entities": entities,
                "entities_confidence": round(confidence, 2)
            }

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            # Return low confidence result
            return {
                "entities": {
                    "date_phrase": None,
                    "time_phrase": None,
                    "department": None
                },
                "entities_confidence": 0.1
            }
        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
            raise ValueError(f"Failed to extract entities: {str(e)}")


# Global instance
entity_extraction_service = EntityExtractionService()

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import pytz
from groq import Groq

logger = logging.getLogger(__name__)


class NormalizationService:
    """Service for normalizing date/time phrases to ISO format"""

    def __init__(self):
        """Initialize Groq client for date parsing"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.warning("GROQ_API_KEY not set. Normalization will fail.")
            self.client = None
        else:
            self.client = Groq(api_key=api_key)
            logger.info("Normalization service initialized")

        self.timezone = pytz.timezone("Asia/Kolkata")

    def normalize_datetime(
        self,
        date_phrase: Optional[str],
        time_phrase: Optional[str]
    ) -> Dict[str, Any]:
        """
        Normalize date and time phrases to ISO format in Asia/Kolkata timezone

        Args:
            date_phrase: Natural language date phrase
            time_phrase: Natural language time phrase

        Returns:
            Dictionary with normalized date, time, timezone, and confidence
        """
        if not self.client:
            raise RuntimeError("Groq client not initialized. Please set GROQ_API_KEY.")

        # Get current date in Asia/Kolkata timezone
        now = datetime.now(self.timezone)
        current_date_str = now.strftime("%Y-%m-%d")
        current_time_str = now.strftime("%H:%M")

        prompt = f"""Parse the following date and time phrases into ISO format.

Current date (Asia/Kolkata timezone): {current_date_str}
Current time: {current_time_str}

Date phrase: "{date_phrase if date_phrase else 'not provided'}"
Time phrase: "{time_phrase if time_phrase else 'not provided'}"

Convert these to:
1. ISO date format: YYYY-MM-DD
2. 24-hour time format: HH:MM

Rules:
- "next Friday" means the upcoming Friday from current date
- "tomorrow" means current date + 1 day
- "3pm" or "3 pm" means 15:00
- "3:30pm" means 15:30
- If date is missing, return null
- If time is missing, return null

Return ONLY a valid JSON object:
{{
    "date": "YYYY-MM-DD or null",
    "time": "HH:MM or null",
    "confidence": 0.90
}}

Return ONLY the JSON, no additional text."""

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at parsing dates and times. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=150
            )

            response_text = completion.choices[0].message.content.strip()
            logger.info(f"Normalization LLM response: {response_text}")

            # Extract JSON
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            result = json.loads(response_text)

            date_str = result.get("date")
            time_str = result.get("time")
            confidence = float(result.get("confidence", 0.9))

            # Validate date format
            if date_str:
                try:
                    datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    logger.warning(f"Invalid date format: {date_str}")
                    date_str = None
                    confidence *= 0.5

            # Validate time format
            if time_str:
                try:
                    datetime.strptime(time_str, "%H:%M")
                except ValueError:
                    logger.warning(f"Invalid time format: {time_str}")
                    time_str = None
                    confidence *= 0.5

            # If both are missing, low confidence
            if not date_str or not time_str:
                confidence = min(confidence, 0.4)

            return {
                "normalized": {
                    "date": date_str,
                    "time": time_str,
                    "tz": "Asia/Kolkata"
                },
                "normalization_confidence": round(confidence, 2)
            }

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse normalization response: {e}")
            return {
                "normalized": {
                    "date": None,
                    "time": None,
                    "tz": "Asia/Kolkata"
                },
                "normalization_confidence": 0.1
            }
        except Exception as e:
            logger.error(f"Normalization failed: {e}")
            raise ValueError(f"Failed to normalize date/time: {str(e)}")


# Global instance
normalization_service = NormalizationService()

import easyocr
from PIL import Image
import io
import numpy as np
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


class OCRService:
    """Service for OCR text extraction from images"""

    def __init__(self):
        """Initialize EasyOCR reader (supports English)"""
        try:
            # Initialize EasyOCR with English language
            self.reader = easyocr.Reader(['en'], gpu=False)
            logger.info("EasyOCR initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            self.reader = None

    def extract_from_text(self, text: str) -> Tuple[str, float]:
        """
        Process direct text input

        Args:
            text: Input text string

        Returns:
            Tuple of (extracted_text, confidence)
        """
        if not text or not text.strip():
            return "", 0.0

        # For direct text input, confidence is 1.0
        return text.strip(), 1.0

    def extract_from_image(self, image_bytes: bytes) -> Tuple[str, float]:
        """
        Extract text from image using EasyOCR

        Args:
            image_bytes: Image data in bytes

        Returns:
            Tuple of (extracted_text, average_confidence)
        """
        if not self.reader:
            raise RuntimeError("OCR reader not initialized")

        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))

            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Convert PIL Image to numpy array
            image_np = np.array(image)

            # Perform OCR
            results = self.reader.readtext(image_np)

            if not results:
                return "", 0.0

            # Extract text and confidence scores
            texts = []
            confidences = []

            for (bbox, text, confidence) in results:
                texts.append(text)
                confidences.append(confidence)

            # Combine all text
            extracted_text = ' '.join(texts)

            # Calculate average confidence
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

            logger.info(f"OCR extracted: '{extracted_text}' with confidence: {avg_confidence:.2f}")

            return extracted_text, round(avg_confidence, 2)

        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            raise ValueError(f"Failed to process image: {str(e)}")


# Global instance
ocr_service = OCRService()

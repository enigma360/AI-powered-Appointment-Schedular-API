"""Utilities for confidence calculation and department normalization"""

from typing import Dict


# Department mapping for normalization
DEPARTMENT_MAPPING = {
    "dentist": "Dentistry",
    "dental": "Dentistry",
    "teeth": "Dentistry",
    "doctor": "General Medicine",
    "physician": "General Medicine",
    "gp": "General Medicine",
    "cardio": "Cardiology",
    "cardiologist": "Cardiology",
    "heart": "Cardiology",
    "ortho": "Orthopedics",
    "orthopedic": "Orthopedics",
    "bone": "Orthopedics",
    "neuro": "Neurology",
    "neurologist": "Neurology",
    "brain": "Neurology",
    "derma": "Dermatology",
    "dermatologist": "Dermatology",
    "skin": "Dermatology",
    "ent": "ENT",
    "ear": "ENT",
    "nose": "ENT",
    "throat": "ENT",
    "eye": "Ophthalmology",
    "ophthalmology": "Ophthalmology",
    "vision": "Ophthalmology",
    "gynec": "Gynecology",
    "gynecologist": "Gynecology",
    "obgyn": "Gynecology",
    "pediatric": "Pediatrics",
    "pediatrician": "Pediatrics",
    "child": "Pediatrics",
    "kids": "Pediatrics",
}


def normalize_department(department: str) -> str:
    """
    Normalize department name to standard format

    Args:
        department: Raw department name

    Returns:
        Normalized department name
    """
    if not department:
        return "General Medicine"

    department_lower = department.lower().strip()

    # Check exact matches first
    if department_lower in DEPARTMENT_MAPPING:
        return DEPARTMENT_MAPPING[department_lower]

    # Check partial matches
    for key, value in DEPARTMENT_MAPPING.items():
        if key in department_lower or department_lower in key:
            return value

    # If no match, capitalize the input
    return department.strip().title()


def calculate_overall_confidence(
    ocr_confidence: float,
    entities_confidence: float,
    normalization_confidence: float
) -> float:
    """
    Calculate overall pipeline confidence

    Args:
        ocr_confidence: OCR step confidence
        entities_confidence: Entity extraction confidence
        normalization_confidence: Normalization confidence

    Returns:
        Overall confidence score (0.0 to 1.0)
    """
    # Weighted average (normalization is most critical)
    weights = {
        "ocr": 0.2,
        "entities": 0.3,
        "normalization": 0.5
    }

    overall = (
        ocr_confidence * weights["ocr"] +
        entities_confidence * weights["entities"] +
        normalization_confidence * weights["normalization"]
    )

    return round(overall, 2)


def should_request_clarification(
    entities: Dict,
    normalized: Dict,
    overall_confidence: float,
    threshold: float = 0.5
) -> tuple[bool, str]:
    """
    Determine if clarification is needed based on confidence and completeness

    Args:
        entities: Extracted entities
        normalized: Normalized date/time
        overall_confidence: Overall confidence score
        threshold: Confidence threshold for clarification

    Returns:
        Tuple of (should_clarify, message)
    """
    messages = []

    # Check for missing critical fields
    if not normalized.get("date"):
        messages.append("date is missing or ambiguous")

    if not normalized.get("time"):
        messages.append("time is missing or ambiguous")

    if not entities.get("department"):
        messages.append("department is missing")

    # Check confidence
    if overall_confidence < threshold:
        messages.append(f"low confidence ({overall_confidence})")

    if messages:
        return True, f"Ambiguous: {', '.join(messages)}. Please provide clearer date/time or department."

    return False, ""

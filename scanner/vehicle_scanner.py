
import re
import os
import flet as ft


def extract_registration(text: str):
    """Extract a possible South African vehicle registration."""
    if not text:
        return None

    text = text.upper().replace("\n", " ")
    text = re.sub(r"[^A-Z0-9 -]", " ", text)

    patterns = [
        r"\b[A-Z]{2,3}\s?\d{2,3}\s?[A-Z]{2,3}\b",
        r"\b[A-Z]{2,3}\s?\d{2,3}\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return re.sub(r"\s+", "", match.group())

    return None


def process_ocr_text(text: str):
    """Prepare OCR text and extract vehicle registration."""
    registration = extract_registration(text)

    return {
        "registration": registration or "",
        "raw_text": text.strip(),
        "success": registration is not None,
    }


def scanner_status():
    """Return basic scanner availability information."""
    return {
        "available": True,
        "mode": "OCR text processing",
        "camera_ready": False,
        "message": (
            "Text processing is ready. "
            "Camera and OCR integration must still be configured."
        ),
    }


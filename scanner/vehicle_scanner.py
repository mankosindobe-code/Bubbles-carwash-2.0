
import re
import flet_camera as fc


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
    """Process recognised text from a licence disc."""

    registration = extract_registration(text)

    return {
        "registration": registration or "",
        "raw_text": text.strip() if text else "",
        "success": registration is not None,
    }


def create_camera():
    """Create the camera preview control."""

    return fc.Camera(
        preview_enabled=True
    )


async def get_camera_list(camera):
    """Find available phone cameras."""

    return await camera.get_available_cameras()


async def start_camera(camera, camera_description):
    """Initialize the selected camera."""

    await camera.initialize(
        description=camera_description,
        resolution_preset=fc.ResolutionPreset.MEDIUM,
        enable_audio=False,
        image_format_group=fc.ImageFormatGroup.JPEG,
    )

    return True


async def capture_licence_disc(camera):
    """Capture a licence-disc photograph."""

    return await camera.take_picture()


def scanner_status():
    """Report scanner component status."""

    return {
        "available": True,
        "camera_ready": True,
        "ocr_ready": False,
        "online_ocr_ready": False,
        "offline_ocr_ready": False,
        "message": (
            "Camera functions and registration text "
            "processing are prepared. OCR engines "
            "still need to be connected."
        ),
    }

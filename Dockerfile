"""Small, dependency-free validation helpers used across the app."""
import re

MOBILE_REGEX = re.compile(r"^\+?[0-9]{7,15}$")


def is_valid_mobile(value: str) -> bool:
    """Mobile number is optional; if provided it must look like a phone number."""
    if not value:
        return True
    return bool(MOBILE_REGEX.match(value.strip()))


def is_valid_name(value: str) -> bool:
    return bool(value) and 1 <= len(value.strip()) <= 80


def allowed_file(filename: str, allowed_extensions: set) -> bool:
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in allowed_extensions
    )


def to_float_or_none(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

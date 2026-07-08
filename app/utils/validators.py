"""Input validators."""
import re


PHONE_REGEX = re.compile(r"^\+?1?\d{9,15}$")


def validate_phone(phone: str | None) -> bool:
    if not phone:
        return False
    cleaned = re.sub(r"[\s\-\(\).]", "", phone)
    return len(cleaned) >= 10 and len(cleaned) <= 15 and cleaned.isdigit()

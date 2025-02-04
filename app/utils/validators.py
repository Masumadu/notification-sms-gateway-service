import re

from app.constants import RegularExpression
from app.core.exceptions import AppException


def validate_phone_number(phone_number: str):
    # reminder: split regex into local and international format
    split_regex = RegularExpression.phone_number.value.split("|")
    # reminder: check if phone number is in local format
    local_format = re.fullmatch("|".join(split_regex[:2]), phone_number)
    # reminder: check if phone number is in international format
    international_format = re.fullmatch("|".join(split_regex[2:]), phone_number)
    if not local_format and not international_format:
        raise AppException.ValidationException(f"ValidationError({phone_number})")
    # reminder: convert local format to international format
    if local_format:
        phone_number = re.sub(r"^0", "+233", phone_number)
    return phone_number


def remove_none_fields(data: dict):
    data = {key: value for key, value in data.items() if value not in ["", None]}
    return data


def is_gsm_7(text):
    GSM_CHARACTER_TABLE = (
        "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞ\x1bÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>"
        "?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ`¿abcdefghijklmnopqrstuvwxyzäöñüà"
        "{}\\[]~|€"
    )
    for char in text:
        if char not in GSM_CHARACTER_TABLE:
            raise AppException.ValidationException(f"CharacterEncodingError({char})")
    return text

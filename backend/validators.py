import re
from datetime import datetime

def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def luhn_check(card_number: str) -> bool:
    card_number = re.sub(r'\D', '', card_number)
    if not card_number:
        return False
    digits = [int(d) for d in card_number]
    checksum = 0
    reverse_digits = digits[::-1]
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0

def validate_cvv(cvv: str, card_number: str) -> bool:
    cvv = re.sub(r'\D', '', cvv)
    card_number = re.sub(r'\D', '', card_number)
    if card_number.startswith(('34', '37')):
        return len(cvv) == 4
    return len(cvv) == 3

def validate_expiry(month: int, year: int) -> bool:
    try:
        now = datetime.now()
        if year < 100:
            year += 2000
        expiry_date = datetime(year, month, 1)
        current_date = datetime(now.year, now.month, 1)
        return expiry_date >= current_date
    except ValueError:
        return False

def validate_amount(amount_str: str, balance: float) -> tuple[bool, float, str]:
    try:
        amount = float(amount_str)
        if amount <= 0:
            return False, 0.0, "Amount must be positive."
        if round(amount, 2) != amount:
            return False, 0.0, "Amount can have at most 2 decimal places."
        if amount > balance:
            return False, 0.0, "Amount exceeds outstanding balance."
        return True, amount, ""
    except ValueError:
        return False, 0.0, "Invalid amount format."

def validate_aadhaar_last4(value: str) -> bool:
    if value == "[Aadhaar Redacted]":
        return True
    return len(value) == 4 and value.isdigit()

def validate_pincode(value: str) -> bool:
    return len(value) == 6 and value.isdigit()
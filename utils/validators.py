"""
Input validation and sanitization utilities.
All user-submitted data passes through these functions before processing.
"""

import re
import html
from datetime import datetime, date


# ─── Sanitization ──────────────────────────────────────────────────────────────

def sanitize_string(value: str, max_length: int = 2000) -> str:
    """Strip whitespace, escape HTML entities, and truncate to max_length."""
    if not isinstance(value, str):
        return ''
    return html.escape(value.strip())[:max_length]


# ─── Field validators ──────────────────────────────────────────────────────────

EMAIL_RE = re.compile(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$')
PHONE_RE = re.compile(r'^[\+0-9\s\-\(\)]{7,20}$')


def _validate_email(email: str) -> str | None:
    if not email or not EMAIL_RE.match(email.strip()):
        return 'A valid email address is required.'
    return None


def _validate_phone(phone: str) -> str | None:
    if phone and not PHONE_RE.match(phone.strip()):
        return 'Phone number format is invalid.'
    return None


def _validate_required_string(value: str, field_name: str, min_len: int = 2, max_len: int = 2000) -> str | None:
    if not value or not value.strip():
        return f'{field_name} is required.'
    if len(value.strip()) < min_len:
        return f'{field_name} must be at least {min_len} characters.'
    if len(value.strip()) > max_len:
        return f'{field_name} is too long (max {max_len} characters).'
    return None


def _validate_future_date(date_str: str) -> str | None:
    if not date_str:
        return 'Preferred date is required.'
    try:
        d = datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
        if d <= date.today():
            return 'Preferred date must be in the future.'
    except ValueError:
        return 'Preferred date format is invalid (expected YYYY-MM-DD).'
    return None


# ─── Form-level validators ─────────────────────────────────────────────────────

def validate_contact_form(data: dict) -> dict:
    """
    Validate contact form submission.
    Returns a dict of field: error_message pairs. Empty dict = valid.
    """
    errors = {}

    for field, label, min_len in [
        ('name',    'Full name',  2),
        ('subject', 'Subject',    3),
        ('message', 'Message',   10),
    ]:
        err = _validate_required_string(data.get(field, ''), label, min_len=min_len)
        if err:
            errors[field] = err

    err = _validate_email(data.get('email', ''))
    if err:
        errors['email'] = err

    err = _validate_phone(data.get('phone', ''))
    if err:
        errors['phone'] = err

    return errors


def validate_appointment_form(data: dict) -> dict:
    """
    Validate appointment booking submission.
    Returns a dict of field: error_message pairs. Empty dict = valid.
    """
    errors = {}

    for field, label, min_len in [
        ('full_name',        'Full name',        2),
        ('project_type',     'Project type',     3),
        ('project_location', 'Project location', 3),
        ('preferred_time',   'Preferred time',   3),
    ]:
        err = _validate_required_string(data.get(field, ''), label, min_len=min_len)
        if err:
            errors[field] = err

    err = _validate_email(data.get('email', ''))
    if err:
        errors['email'] = err

    err = _validate_phone(data.get('phone', ''))
    if err:
        errors['phone'] = err
    elif not data.get('phone', '').strip():
        errors['phone'] = 'Phone number is required for appointment booking.'

    err = _validate_future_date(data.get('preferred_date', ''))
    if err:
        errors['preferred_date'] = err

    return errors

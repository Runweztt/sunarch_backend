"""
Contact form submission endpoint.
POST /api/contact
"""

import json
import os
import datetime
from flask import Blueprint, request, jsonify
from utils.validators import validate_contact_form, sanitize_string
from services.email_service import send_contact_notification

contact_bp = Blueprint('contact', __name__)

# In-memory store (replace with database in production)
_contact_submissions = []

# Basic rate limiting — tracks IP + timestamp
_rate_limit_store = {}
RATE_LIMIT_WINDOW = 300   # seconds (5 minutes)
RATE_LIMIT_MAX     = 3    # max requests per window


def _is_rate_limited(ip: str) -> bool:
    now = datetime.datetime.utcnow().timestamp()
    window_start = now - RATE_LIMIT_WINDOW

    # Clean old entries
    _rate_limit_store[ip] = [t for t in _rate_limit_store.get(ip, []) if t > window_start]

    if len(_rate_limit_store[ip]) >= RATE_LIMIT_MAX:
        return True

    _rate_limit_store[ip].append(now)
    return False


@contact_bp.route('/contact', methods=['POST'])
def submit_contact():
    # Rate limiting
    ip = request.remote_addr or 'unknown'
    if _is_rate_limited(ip):
        return jsonify({'success': False, 'error': 'Too many requests. Please wait a few minutes before trying again.'}), 429

    # Parse JSON
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'error': 'Invalid request body.'}), 400

    # Validate
    errors = validate_contact_form(data)
    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    # Sanitize
    submission = {
        'id':         len(_contact_submissions) + 1,
        'name':       sanitize_string(data.get('name', '')),
        'email':      sanitize_string(data.get('email', '')).lower(),
        'phone':      sanitize_string(data.get('phone', '')),
        'subject':    sanitize_string(data.get('subject', '')),
        'message':    sanitize_string(data.get('message', '')),
        'ip':         ip,
        'submitted_at': datetime.datetime.utcnow().isoformat() + 'Z',
        'source':     'contact_form',
    }

    # Store
    _contact_submissions.append(submission)

    # Send notification email (non-blocking; errors are logged, not raised)
    send_contact_notification(submission)

    # Log to console (structured)
    print(json.dumps({'event': 'contact_submitted', 'id': submission['id'], 'email': submission['email']}))

    return jsonify({
        'success': True,
        'message': 'Thank you for your message. We will respond within one business day.',
        'submission_id': submission['id'],
    }), 201

"""
Appointment booking endpoint.
POST /api/appointment
"""

import json
import datetime
from flask import Blueprint, request, jsonify
from utils.validators import validate_appointment_form, sanitize_string
from services.email_service import send_appointment_notification

appointment_bp = Blueprint('appointment', __name__)

# In-memory store (replace with database in production)
_appointments = []

# Rate limiting
_rate_limit_store = {}
RATE_LIMIT_WINDOW = 600   # 10 minutes
RATE_LIMIT_MAX     = 2    # max appointment requests per window


def _is_rate_limited(ip: str) -> bool:
    now = datetime.datetime.utcnow().timestamp()
    window_start = now - RATE_LIMIT_WINDOW
    _rate_limit_store[ip] = [t for t in _rate_limit_store.get(ip, []) if t > window_start]
    if len(_rate_limit_store[ip]) >= RATE_LIMIT_MAX:
        return True
    _rate_limit_store[ip].append(now)
    return False


@appointment_bp.route('/appointment', methods=['POST'])
def book_appointment():
    ip = request.remote_addr or 'unknown'
    if _is_rate_limited(ip):
        return jsonify({'success': False, 'error': 'Too many requests. Please wait before submitting again.'}), 429

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'error': 'Invalid request body.'}), 400

    # Validate
    errors = validate_appointment_form(data)
    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    # Sanitize and structure
    appointment = {
        'id':               len(_appointments) + 1,
        'full_name':        sanitize_string(data.get('full_name', '')),
        'email':            sanitize_string(data.get('email', '')).lower(),
        'phone':            sanitize_string(data.get('phone', '')),
        'company':          sanitize_string(data.get('company', '')),
        'project_type':     sanitize_string(data.get('project_type', '')),
        'preferred_date':   sanitize_string(data.get('preferred_date', '')),
        'preferred_time':   sanitize_string(data.get('preferred_time', '')),
        'project_location': sanitize_string(data.get('project_location', '')),
        'budget_range':     sanitize_string(data.get('budget_range', '')),
        'message':          sanitize_string(data.get('message', '')),
        'ip':               ip,
        'submitted_at':     datetime.datetime.utcnow().isoformat() + 'Z',
        'status':           'pending',
        'source':           'appointment_form',
    }

    _appointments.append(appointment)

    # Notify (non-blocking)
    send_appointment_notification(appointment)

    print(json.dumps({'event': 'appointment_requested', 'id': appointment['id'], 'email': appointment['email'], 'project_type': appointment['project_type']}))

    return jsonify({
        'success': True,
        'message': 'Your appointment request has been received. We will confirm within one business day.',
        'appointment_id': appointment['id'],
    }), 201

"""Health check endpoint."""

from flask import Blueprint, jsonify
import datetime

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'SunArch Group API',
        'timestamp': datetime.datetime.utcnow().isoformat() + 'Z',
        'version': '1.0.0',
    }), 200

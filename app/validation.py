from flask import jsonify, request
from werkzeug.exceptions import BadRequest, UnsupportedMediaType


def read_json_object():
    try:
        data = request.get_json()

    except (BadRequest, UnsupportedMediaType):
        return None, (jsonify({
            "code": "validation_error",
            "message": "Request body must be valid JSON",
            "details": {}
        }), 400)

    if not isinstance(data, dict):
        return None, (jsonify({
            "code": "validation_error",
            "message": "Request body must be a JSON object",
            "details": {}
        }), 400)

    return data, None
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def token_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        unauthorized = {
            "code": "invalid_token",
            "message": "Missing or invalid token",
            "details": {}
        }

        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify(unauthorized), 401

        token = parts[1]

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]}
            )

            user_id = int(payload["sub"])

        except jwt.ExpiredSignatureError:
            return jsonify({
                "code": "token_expired",
                "message": "Token has expired",
                "details": {}
            }), 401

        except (jwt.InvalidTokenError, ValueError, TypeError):
            return jsonify(unauthorized), 401

        g.current_user_id = user_id

        return func(*args, **kwargs)

    return wrapper
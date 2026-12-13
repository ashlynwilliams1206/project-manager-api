from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, jsonify, request, current_app, g
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User
from app.auth.decorators import token_required


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/users")
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "validation_error",
            "message": "Request body must be a JSON object",
            "details": {}
        }), 400

    email = data.get("email")
    password = data.get("password")
    errors = {}

    if not isinstance(email, str):
        errors["email"] = "Email is required and must be a string"
    else:
        email = email.strip().lower()

        if not 3 <= len(email) <= 255:
            errors["email"] = "Email must be 3-255 characters"

    if not isinstance(password, str):
        errors["password"] = "Password is required and must be a string"
    elif not 8 <= len(password) <= 128:
        errors["password"] = "Password must be 8-128 characters"

    if errors:
        return jsonify({
            "code": "validation_error",
            "message": "Invalid registration data",
            "details": errors
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            "code": "email_taken",
            "message": "Email already exists",
            "details": {}
        }), 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password)
    )

    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

        if User.query.filter_by(email=email).first():
            return jsonify({
                "code": "email_taken",
                "message": "Email already exists",
                "details": {}
            }), 409

        raise

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 201

def verify_credentials(email, password):
    email = email.strip().lower()
    user = User.query.filter_by(email=email).first()

    if user is None:
        return False

    return check_password_hash(user.password_hash, password)


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)

    invalid_credentials = {
        "code": "invalid_credentials",
        "message": "Invalid email or password",
        "details": {}
    }

    if not isinstance(data, dict):
        return jsonify(invalid_credentials), 401

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify(invalid_credentials), 401

    email = email.strip().lower()

    user = User.query.filter_by(email=email).first()

    if user is None or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify(invalid_credentials), 401

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(
            seconds=current_app.config["JWT_LIFETIME_SECONDS"]
        )
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm="HS256"
    )

    return jsonify({"token": token}), 200


@auth_bp.get("/profile")
@token_required
def profile():
    user = db.session.get(User, g.current_user_id)

    if user is None:
        return jsonify({
            "code": "invalid_token",
            "message": "Missing or invalid token",
            "details": {}
        }), 401

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200


@auth_bp.patch("/profile")
@token_required
def update_profile():
    user = db.session.get(User, g.current_user_id)

    if user is None:
        return jsonify({
            "code": "invalid_token",
            "message": "Missing or invalid token",
            "details": {}
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "validation_error",
            "message": "Request body must be a JSON object",
            "details": {}
        }), 400

    allowed_fields = {"email"}
    disallowed_fields = set(data) - allowed_fields

    if disallowed_fields:
        return jsonify({
            "code": "validation_error",
            "message": "Request contains fields that cannot be updated",
            "details": {
                field: "Field cannot be updated"
                for field in sorted(disallowed_fields)
            }
        }), 400

    email = data.get("email")

    if not isinstance(email, str):
        return jsonify({
            "code": "validation_error",
            "message": "Invalid profile data",
            "details": {
                "email": "Email is required and must be a string"
            }
        }), 400

    email = email.strip().lower()

    if not 3 <= len(email) <= 255:
        return jsonify({
            "code": "validation_error",
            "message": "Invalid profile data",
            "details": {
                "email": "Email must be 3-255 characters"
            }
        }), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user is not None and existing_user.id != user.id:
        return jsonify({
            "code": "email_taken",
            "message": "Email already exists",
            "details": {}
        }), 409

    user.email = email

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

        existing_user = User.query.filter_by(email=email).first()

        if existing_user is not None and existing_user.id != user.id:
            return jsonify({
                "code": "email_taken",
                "message": "Email already exists",
                "details": {}
            }), 409

        raise

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200


@auth_bp.get("/admin/status")
@token_required
def admin_status():
    user = db.session.get(User, g.current_user_id)

    if user is None:
        return jsonify({
            "code": "invalid_token",
            "message": "Missing or invalid token",
            "details": {}
        }), 401

    if user.role != "admin":
        return jsonify({
            "code": "forbidden",
            "message": "Admin access required",
            "details": {}
        }), 403

    return jsonify({
        "status": "ok"
    }), 200

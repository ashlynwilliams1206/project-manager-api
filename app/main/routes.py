
from flask import Blueprint, jsonify, request, g

from app.extensions import db
from app.models import Project, User
from app.auth.decorators import token_required


main_bp = Blueprint("main", __name__)


@main_bp.get("/main/ping")
def ping():
    return jsonify({"status": "ok"}), 200


@main_bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


def project_to_dict(project):
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "priority": project.priority,
        "status": project.status,
        "user_id": project.user_id,
        "created_at": project.created_at.isoformat()
    }


def get_owned_project(project_id):
    project = db.session.get(Project, project_id)

    if project is None:
        return None

    if project.user_id != g.current_user_id:
        return None

    return project


@main_bp.post("/projects")
@token_required
def create_project():
    if db.session.get(User, g.current_user_id) is None:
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

    errors = {}

    for field in ("name", "description", "priority", "status"):
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            errors[field] = "Field is required and must be a non-empty string"

    for field, max_length in (
        ("name", 255),
        ("priority", 20),
        ("status", 20)
    ):
        value = data.get(field)

        if isinstance(value, str) and len(value.strip()) > max_length:
            errors[field] = f"Must not exceed {max_length} characters"

    if "user_id" in data:
        errors["user_id"] = "Field cannot be supplied by the client"

    if errors:
        return jsonify({
            "code": "validation_error",
            "message": "Invalid project data",
            "details": errors
        }), 400

    project = Project(
        name=data["name"].strip(),
        description=data["description"].strip(),
        priority=data["priority"].strip(),
        status=data["status"].strip(),
        user_id=g.current_user_id
    )

    db.session.add(project)
    db.session.commit()

    return jsonify(project_to_dict(project)), 201


@main_bp.get("/projects")
@token_required
def list_projects():
    if db.session.get(User, g.current_user_id) is None:
        return jsonify({
            "code": "invalid_token",
            "message": "Missing or invalid token",
            "details": {}
        }), 401

    projects = Project.query.filter_by(
        user_id=g.current_user_id
    ).all()

    return jsonify([
        project_to_dict(project) for project in projects
    ]), 200


@main_bp.get("/projects/<int:id>")
@token_required
def get_project(id):
    project = get_owned_project(id)

    if project is None:
        return jsonify({
            "code": "not_found",
            "message": "Project not found",
            "details": {}
        }), 404

    return jsonify(project_to_dict(project)), 200


@main_bp.patch("/projects/<int:id>")
@token_required
def update_project(id):
    project = get_owned_project(id)

    if project is None:
        return jsonify({
            "code": "not_found",
            "message": "Project not found",
            "details": {}
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "code": "validation_error",
            "message": "Request body must be a non-empty JSON object",
            "details": {}
        }), 400

    errors = {}

    allowed_fields = {
        "name": 255,
        "description": None,
        "priority": 20,
        "status": 20
    }

    for field, value in data.items():
        if field not in allowed_fields:
            errors[field] = "Field cannot be updated"
        elif not isinstance(value, str) or not value.strip():
            errors[field] = "Must be a non-empty string"
        elif (
            allowed_fields[field] is not None
            and len(value.strip()) > allowed_fields[field]
        ):
            errors[field] = (
                f"Must not exceed {allowed_fields[field]} characters"
            )

    if errors:
        return jsonify({
            "code": "validation_error",
            "message": "Invalid project data",
            "details": errors
        }), 400

    for field, value in data.items():
        setattr(project, field, value.strip())

    db.session.commit()

    return jsonify(project_to_dict(project)), 200


@main_bp.delete("/projects/<int:id>")
@token_required
def delete_project(id):
    project = get_owned_project(id)

    if project is None:
        return jsonify({
            "code": "not_found",
            "message": "Project not found",
            "details": {}
        }), 404

    db.session.delete(project)
    db.session.commit()

    return "", 204

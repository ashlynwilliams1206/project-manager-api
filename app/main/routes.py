from flask import Blueprint, jsonify

main_bp = Blueprint("main", __name__)


@main_bp.get("/main/ping")
def ping():
    return jsonify({"status": "ok"}), 200


@main_bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200
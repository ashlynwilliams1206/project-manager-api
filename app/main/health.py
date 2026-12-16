from flask import jsonify

from . import main_bp


@main_bp.get("/main/ping")
def ping():
    return jsonify({"status": "ok"}), 200


@main_bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200
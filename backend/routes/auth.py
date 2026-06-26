"""
backend/routes/auth.py
Login / token endpoints.
"""
from flask import Blueprint, request, jsonify
from backend.utils.auth_utils import generate_token

auth_bp = Blueprint("auth", __name__)

# In production replace with DB-backed user lookup + bcrypt.
_USERS = {
    "admin":      {"password": "admin123",  "role": "admin"},
    "staff_user": {"password": "staff123",  "role": "staff"},
}


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(force=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    requested_role = data.get("role")   # optional; used by admin/heatmap pages

    user = _USERS.get(username)
    if not user or user["password"] != password:
        return jsonify({"error": "Invalid credentials."}), 401

    # If page requests admin role but user isn't admin, reject
    if requested_role == "admin" and user["role"] != "admin":
        return jsonify({"error": "Admin access required."}), 403

    token = generate_token(username, role=user["role"])
    return jsonify({"token": token, "role": user["role"]}), 200

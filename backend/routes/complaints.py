"""
backend/routes/complaints.py
Handles complaint creation (JSON + multipart) and retrieval.
"""
import uuid
from datetime import datetime

from flask import Blueprint, request, jsonify, current_app
from backend.models.complaint import db, Complaint
from backend.utils.auth_utils import token_required
from backend.utils.ai_triage import triage_complaint
from backend.utils.media_handler import validate_and_save_media

complaints_bp = Blueprint("complaints", __name__)


def _generate_crn():
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    uid = str(uuid.uuid4()).split("-")[0].upper()
    return f"CRN{ts}{uid}"


@complaints_bp.route("/api/complaint", methods=["POST"])
def file_complaint():
    """
    Accepts BOTH:
      - application/json  (legacy, no media)
      - multipart/form-data (new, supports image + video)
    """
    # ── Parse fields ──────────────────────────────────────────────
    if request.content_type and "multipart/form-data" in request.content_type:
        data = request.form.to_dict()
        image_file = request.files.get("image")
        video_file = request.files.get("video")
    else:
        data = request.get_json(force=True) or {}
        image_file = None
        video_file = None

    # ── Required fields ───────────────────────────────────────────
    required = ["pnr", "category", "description"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    crn = _generate_crn()

    # ── Media validation & save ───────────────────────────────────
    image_path, video_path, media_err = validate_and_save_media(crn, image_file, video_file)
    if media_err:
        return jsonify(media_err), 422

    # ── AI triage ─────────────────────────────────────────────────
    triage = triage_complaint(data.get("description", ""), data.get("category", ""))
    priority = triage.get("priority", "medium")
    sentiment = triage.get("sentiment", "neutral")

    # ── Persist ───────────────────────────────────────────────────
    complaint = Complaint(
        crn=crn,
        pnr=data.get("pnr"),
        train_number=data.get("train_number"),
        passenger_name=data.get("passenger_name"),
        contact=data.get("contact"),
        category=data.get("category"),
        subcategory=data.get("subcategory"),
        description=data.get("description"),
        priority=priority,
        sentiment=sentiment,
        status="pending",
        image_path=image_path,
        video_path=video_path,
    )
    db.session.add(complaint)
    db.session.commit()

    return jsonify({
        "message": "Complaint filed successfully.",
        "crn": crn,
        "priority": priority,
        "sentiment": sentiment,
    }), 201


@complaints_bp.route("/api/complaint/<crn>", methods=["GET"])
def get_complaint(crn):
    complaint = Complaint.query.filter_by(crn=crn).first()
    if not complaint:
        return jsonify({"error": "Complaint not found."}), 404
    return jsonify(complaint.to_dict()), 200


@complaints_bp.route("/api/complaints", methods=["GET"])
@token_required
def list_complaints(current_user):
    """Staff: list all complaints."""
    complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
    return jsonify([c.to_dict() for c in complaints]), 200


@complaints_bp.route("/api/complaint/<crn>/status", methods=["PATCH"])
@token_required
def update_status(current_user, crn):
    complaint = Complaint.query.filter_by(crn=crn).first()
    if not complaint:
        return jsonify({"error": "Not found."}), 404
    body = request.get_json(force=True) or {}
    if "status" in body:
        complaint.status = body["status"]
    if "resolution_notes" in body:
        complaint.resolution_notes = body["resolution_notes"]
    if "assigned_to" in body:
        complaint.assigned_to = body["assigned_to"]
    db.session.commit()
    return jsonify({"message": "Updated.", "complaint": complaint.to_dict()}), 200

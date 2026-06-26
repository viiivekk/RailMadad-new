"""
backend/routes/staff.py
Staff-specific routes (thin wrapper, most logic is in complaints.py).
"""
from flask import Blueprint, jsonify
from backend.models.complaint import Complaint
from backend.utils.auth_utils import token_required

staff_bp = Blueprint("staff", __name__)


@staff_bp.route("/api/staff/queue", methods=["GET"])
@token_required
def staff_queue(current_user):
    """
    Returns complaints that are pending or in-progress, ordered by priority then date.
    Staff dashboard uses /api/complaints directly; this is an alternative filtered view.
    """
    priority_order = {"high": 0, "medium": 1, "low": 2}
    complaints = (
        Complaint.query
        .filter(Complaint.status.in_(["pending", "in_progress"]))
        .order_by(Complaint.created_at.desc())
        .all()
    )
    complaints.sort(key=lambda c: priority_order.get(c.priority, 1))
    return jsonify([c.to_dict() for c in complaints]), 200

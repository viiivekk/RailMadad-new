"""
backend/routes/admin.py
Admin routes — dashboard data + heatmap analytics.
"""
from datetime import datetime, timedelta
from collections import defaultdict

from flask import Blueprint, request, jsonify
from backend.models.complaint import db, Complaint
from backend.utils.auth_utils import admin_required

admin_bp = Blueprint("admin", __name__)

TOP_TRAINS = 15


@admin_bp.route("/api/admin/stats", methods=["GET"])
@admin_required
def admin_stats(current_user):
    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status="pending").count()
    resolved = Complaint.query.filter_by(status="resolved").count()
    high_priority = Complaint.query.filter_by(priority="high").count()

    # Recent complaints (last 20)
    recent = Complaint.query.order_by(Complaint.created_at.desc()).limit(20).all()

    return jsonify({
        "total": total,
        "pending": pending,
        "resolved": resolved,
        "high_priority": high_priority,
        "recent": [c.to_dict() for c in recent],
    }), 200


@admin_bp.route("/api/admin/heatmap", methods=["GET"])
@admin_required
def heatmap(current_user):
    """
    Returns complaint heatmap data grouped by train_number × category.

    Query params:
      days: int (default 30, allowed: 7, 14, 30, 90)

    Response:
    {
      "trains": ["12045", ...],         # top-15 busiest, descending
      "categories": ["Cleanliness", ...],
      "matrix": [[int, ...], ...],      # matrix[train_idx][cat_idx]
      "totals": [int, ...],             # per-train totals
      "max_value": int
    }
    """
    try:
        days = int(request.args.get("days", 30))
    except ValueError:
        days = 30
    if days not in (7, 14, 30, 90):
        days = 30

    since = datetime.utcnow() - timedelta(days=days)
    complaints = (
        Complaint.query
        .filter(Complaint.created_at >= since)
        .filter(Complaint.train_number.isnot(None))
        .all()
    )

    # Build counts: {train: {category: count}}
    counts = defaultdict(lambda: defaultdict(int))
    all_categories = set()
    train_totals = defaultdict(int)

    for c in complaints:
        train = c.train_number or "Unknown"
        cat = c.category or "Other"
        counts[train][cat] += 1
        all_categories.add(cat)
        train_totals[train] += 1

    # Top N trains by total
    sorted_trains = sorted(train_totals.items(), key=lambda x: x[1], reverse=True)
    top_trains = [t for t, _ in sorted_trains[:TOP_TRAINS]]
    totals = [train_totals[t] for t in top_trains]

    categories = sorted(all_categories)

    # Build matrix
    matrix = []
    max_value = 0
    for train in top_trains:
        row = []
        for cat in categories:
            val = counts[train][cat]
            row.append(val)
            if val > max_value:
                max_value = val
        matrix.append(row)

    return jsonify({
        "trains": top_trains,
        "categories": categories,
        "matrix": matrix,
        "totals": totals,
        "max_value": max_value,
        "days": days,
    }), 200

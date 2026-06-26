"""
backend/models/complaint.py
Complaint model — extended with media evidence columns.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Complaint(db.Model):
    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)
    crn = db.Column(db.String(20), unique=True, nullable=False)

    # Passenger info
    pnr = db.Column(db.String(20), nullable=False)
    train_number = db.Column(db.String(10), nullable=True)
    passenger_name = db.Column(db.String(120), nullable=True)
    contact = db.Column(db.String(20), nullable=True)

    # Complaint content
    category = db.Column(db.String(60), nullable=False)
    subcategory = db.Column(db.String(60), nullable=True)
    description = db.Column(db.Text, nullable=False)

    # AI triage
    priority = db.Column(db.String(10), default="medium")  # high / medium / low
    sentiment = db.Column(db.String(10), default="neutral")

    # Status & assignment
    status = db.Column(db.String(30), default="pending")
    assigned_to = db.Column(db.String(60), nullable=True)
    resolution_notes = db.Column(db.Text, nullable=True)

    # Media evidence  ← NEW
    image_path = db.Column(db.String(300), nullable=True)
    video_path = db.Column(db.String(300), nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        base_url = "/uploads/"
        return {
            "id": self.id,
            "crn": self.crn,
            "pnr": self.pnr,
            "train_number": self.train_number,
            "passenger_name": self.passenger_name,
            "contact": self.contact,
            "category": self.category,
            "subcategory": self.subcategory,
            "description": self.description,
            "priority": self.priority,
            "sentiment": self.sentiment,
            "status": self.status,
            "assigned_to": self.assigned_to,
            "resolution_notes": self.resolution_notes,
            # Media URLs  ← NEW
            "image_url": (base_url + self.image_path) if self.image_path else None,
            "video_url": (base_url + self.video_path) if self.video_path else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

"""
app.py — RailMadad AI Flask application factory
Extended: media upload support + heatmap page route.
"""
import os
from flask import Flask, send_from_directory, render_template_string

from backend.models.complaint import db
from backend.routes.auth import auth_bp
from backend.routes.complaints import complaints_bp
from backend.routes.staff import staff_bp
from backend.routes.admin import admin_bp


def create_app(config=None):
    app = Flask(
        __name__,
        static_folder="frontend",
        static_url_path="",
    )

    # ── Core config ───────────────────────────────────────────────
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "railmadad-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///railmadad.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ── Media upload config ───────────────────────────────────────
    app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
    app.config["MAX_CONTENT_LENGTH"] = 60 * 1024 * 1024  # 60 MB ceiling

    if config:
        app.config.update(config)

    # ── DB init ───────────────────────────────────────────────────
    db.init_app(app)

    # ── Ensure upload directories exist ───────────────────────────
    with app.app_context():
        os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "complaints"), exist_ok=True)
        db.create_all()

    # ── Blueprints ────────────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(complaints_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(admin_bp)

    # ── Serve uploaded media ──────────────────────────────────────
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # ── Frontend page routes ──────────────────────────────────────
    @app.route("/")
    def index():
        return send_from_directory("frontend", "index.html")

    @app.route("/track")
    def track():
        return send_from_directory("frontend/pages", "track.html")

    @app.route("/staff")
    def staff():
        return send_from_directory("frontend/pages", "staff.html")

    @app.route("/admin")
    def admin_page():
        return send_from_directory("frontend/pages", "admin.html")

    @app.route("/heatmap")
    def heatmap_page():
        return send_from_directory("frontend/pages", "heatmap.html")

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)

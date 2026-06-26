import os
import time
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED_IMAGES = {"png", "jpg", "jpeg", "gif", "webp"}
ALLOWED_VIDEOS = {"mp4", "mov", "webm", "avi", "mkv"}
MAX_IMAGE_SIZE = 8 * 1024 * 1024   # 8 MB
MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 MB


def _ext(filename):
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_and_save_media(crn, image_file=None, video_file=None):
    """
    Validates and saves uploaded media files.
    Returns (image_path, video_path, error_dict).
    error_dict is None on success.
    """
    upload_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], "complaints")
    os.makedirs(upload_dir, exist_ok=True)

    image_path = None
    video_path = None

    if image_file and image_file.filename:
        ext = _ext(image_file.filename)
        if ext not in ALLOWED_IMAGES:
            return None, None, {
                "error": f"Invalid image type '.{ext}'. Allowed: {', '.join(ALLOWED_IMAGES)}"
            }
        # Read to check size
        image_file.stream.seek(0, 2)
        size = image_file.stream.tell()
        image_file.stream.seek(0)
        if size > MAX_IMAGE_SIZE:
            return None, None, {"error": "Image exceeds 8 MB limit."}

        ts = int(time.time())
        safe_name = secure_filename(f"{crn}_{ts}_image.{ext}")
        save_path = os.path.join(upload_dir, safe_name)
        image_file.save(save_path)
        image_path = f"complaints/{safe_name}"

    if video_file and video_file.filename:
        ext = _ext(video_file.filename)
        if ext not in ALLOWED_VIDEOS:
            return None, None, {
                "error": f"Invalid video type '.{ext}'. Allowed: {', '.join(ALLOWED_VIDEOS)}"
            }
        video_file.stream.seek(0, 2)
        size = video_file.stream.tell()
        video_file.stream.seek(0)
        if size > MAX_VIDEO_SIZE:
            return None, None, {"error": "Video exceeds 50 MB limit."}

        ts = int(time.time())
        safe_name = secure_filename(f"{crn}_{ts}_video.{ext}")
        save_path = os.path.join(upload_dir, safe_name)
        video_file.save(save_path)
        video_path = f"complaints/{safe_name}"

    return image_path, video_path, None

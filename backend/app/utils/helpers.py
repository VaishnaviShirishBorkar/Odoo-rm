import os
import uuid
from datetime import datetime


def generate_filename(original: str) -> str:
    ext = os.path.splitext(original)[1]
    return f"{uuid.uuid4().hex}{ext}"


def format_datetime(dt: datetime) -> str:
    if dt is None:
        return ""
    return dt.strftime("%Y-%m-%d %H:%M:%S")

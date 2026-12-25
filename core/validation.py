"""Validate media containers using ffprobe."""
import json
import subprocess

def validate_video(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=60, check=True,
    )
    data = json.loads(result.stdout)
    formats = data.get("format", {}).get("format_name", "").split(",")
    if "mp4" not in formats:
        raise ValueError("Expected MP4 container")
    if not any(s.get("codec_type") == "video" for s in data.get("streams", [])):
        raise ValueError("Missing video stream")
    if float(data.get("format", {}).get("duration", 0)) <= 0:
        raise ValueError("Invalid video duration")
    return data

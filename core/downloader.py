"""Transfer explicitly authorized HTTPS media URLs."""
import os
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen, Request

def download(url, directory, reserve_bytes, max_bytes, timeout=30):
    if urlsplit(url).scheme != "https":
        raise ValueError("HTTPS required")
    if type(max_bytes) is not int or max_bytes <= 0 or reserve_bytes < 0:
        raise ValueError("Invalid storage limits")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=directory, suffix=".mp4")
    target = Path(name)
    try:
        with os.fdopen(fd, "wb") as output:
            with urlopen(Request(url, headers={"User-Agent": "OOPS-DramaBox/0.1"}), timeout=timeout) as response:
                if urlsplit(response.geturl()).scheme != "https":
                    raise ValueError("HTTPS redirect required")
                if response.headers.get_content_type() != "video/mp4":
                    raise ValueError("Expected video/mp4")
                expected = response.headers.get("Content-Length")
                expected = int(expected) if expected is not None else None
                if expected is not None and (expected <= 0 or expected > max_bytes):
                    raise ValueError("Invalid content length")
                size = 0
                while chunk := response.read(1024 * 1024):
                    if size + len(chunk) > max_bytes:
                        raise ValueError("Transfer exceeds limit")
                    if shutil.disk_usage(directory).free - len(chunk) < reserve_bytes:
                        raise OSError("Insufficient disk space")
                    output.write(chunk)
                    size += len(chunk)
                if not size or (expected is not None and size != expected):
                    raise OSError("Incomplete transfer")
                output.flush()
                os.fsync(output.fileno())
        return target
    except BaseException:
        target.unlink(missing_ok=True)
        raise


def download_with_retry(url, directory, reserve_bytes, max_bytes, timeout=30, attempts=3):
    """Retry transient network failures; never retry storage or policy errors."""
    import time
    from urllib.error import HTTPError, URLError
    from http.client import IncompleteRead
    if type(attempts) is not int or not 1 <= attempts <= 5:
        raise ValueError("Invalid retry count")
    for attempt in range(attempts):
        try:
            return download(url, directory, reserve_bytes, max_bytes, timeout)
        except HTTPError as exc:
            if exc.code not in (408, 429, 500, 502, 503, 504) or attempt + 1 == attempts:
                raise
        except (URLError, TimeoutError, IncompleteRead):
            if attempt + 1 == attempts:
                raise
        time.sleep(2 ** attempt)

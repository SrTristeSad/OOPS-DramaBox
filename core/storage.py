"""Atomic import of authorized local media files."""
import hashlib
import os
import shutil
import tempfile
from pathlib import Path

def import_file(source, library, reserve_bytes):
    source = Path(source)
    library = Path(library)
    if not source.is_file() or source.suffix.lower() != ".mp4":
        raise ValueError("Expected a local MP4 file")
    if reserve_bytes < 0:
        raise ValueError("Invalid reserve")
    library.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    size = 0
    fd, temporary = tempfile.mkstemp(suffix=".part", dir=library)
    try:
        with os.fdopen(fd, "wb") as out, source.open("rb") as inp:
            while chunk := inp.read(1024 * 1024):
                if shutil.disk_usage(library).free - len(chunk) < reserve_bytes:
                    raise OSError("Insufficient disk space")
                out.write(chunk)
                digest.update(chunk)
                size += len(chunk)
            out.flush()
            os.fsync(out.fileno())
        if not size:
            raise ValueError("Empty media file")
        checksum = digest.hexdigest()
        target = library / (checksum + ".mp4")
        try:
            os.link(temporary, target)
        except FileExistsError:
            pass
        return {"relative_path": target.name, "size_bytes": size, "sha256": checksum}
    finally:
        Path(temporary).unlink(missing_ok=True)


def publish_staged(source, library):
    """Publish an already validated temporary file on the library filesystem."""
    source = Path(source)
    library = Path(library)
    if source.parent.resolve() != library.resolve() or not source.is_file():
        raise ValueError("Expected staged file inside library")
    digest = hashlib.sha256()
    size = 0
    with source.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    if not size:
        raise ValueError("Empty media file")
    checksum = digest.hexdigest()
    target = library / (checksum + ".mp4")
    try:
        os.link(source, target)
    except FileExistsError:
        pass
    return {"relative_path": target.name, "size_bytes": size, "sha256": checksum}

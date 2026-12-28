import stat
import zipfile
from pathlib import Path, PurePosixPath

SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", ".mypy_cache", ".pytest_cache", "__MACOSX"}

CHUNK_SIZE = 64 * 1024


class UnsafeZipError(Exception):
    """The ZIP file broke a safety rule or a size limit."""


def extract_zip_safely(
    zip_path,
    dest_dir,
    *,
    strip_top_level: bool,
    max_entries: int,
    max_total_bytes: int,
    max_file_bytes: int,
) -> dict:
    dest_root = Path(dest_dir).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)

    files = 0
    total = 0
    skipped = 0

    with zipfile.ZipFile(zip_path) as zf:
        infos = zf.infolist()
        if len(infos) > max_entries:
            raise UnsafeZipError("Repository has too many files")

        for info in infos:
            if info.is_dir():
                continue

            name = info.filename.replace("\\", "/")
            full_parts = PurePosixPath(name).parts
            if name.startswith("/") or ".." in full_parts or any(":" in p for p in full_parts):
                raise UnsafeZipError("Archive contains unsafe file paths")

            parts = full_parts[1:] if strip_top_level else full_parts
            if not parts:
                continue

            # Skip symbolic links and junk folders.
            if stat.S_ISLNK(info.external_attr >> 16):
                skipped += 1
                continue
            if any(p in SKIP_DIRS for p in parts[:-1]):
                skipped += 1
                continue
            if info.file_size > max_file_bytes:
                skipped += 1
                continue

            target = dest_root.joinpath(*parts).resolve()
            if not target.is_relative_to(dest_root):
                raise UnsafeZipError("Archive contains unsafe file paths")

            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                written = 0
                too_big = False
                with zf.open(info) as src, open(target, "wb") as out:
                    while True:
                        chunk = src.read(CHUNK_SIZE)
                        if not chunk:
                            break
                        written += len(chunk)
                        total += len(chunk)
                        if total > max_total_bytes:
                            raise UnsafeZipError("Repository is too large when unpacked")
                        if written > max_file_bytes:
                            too_big = True
                            break
                        out.write(chunk)
                if too_big:
                    target.unlink(missing_ok=True)
                    skipped += 1
                    continue
            except OSError:
                skipped += 1
                continue

            files += 1

    return {"files": files, "bytes": total, "skipped": skipped}
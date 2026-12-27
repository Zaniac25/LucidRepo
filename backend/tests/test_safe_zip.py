import zipfile

import pytest

from app.services.safe_zip import UnsafeZipError, extract_zip_safely

LIMITS = dict(max_entries=100, max_total_bytes=1_000_000, max_file_bytes=100_000)


def make_zip(path, files):
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)


def test_normal_zip_strips_top_folder_and_skips_junk(tmp_path):
    make_zip(
        tmp_path / "a.zip",
        {
            "repo-main/app.py": b"print(1)",
            "repo-main/node_modules/x.js": b"x",
            "repo-main/.git/config": b"x",
        },
    )
    stats = extract_zip_safely(tmp_path / "a.zip", tmp_path / "out", strip_top_level=True, **LIMITS)
    assert (tmp_path / "out" / "app.py").exists()
    assert not (tmp_path / "out" / "node_modules").exists()
    assert stats["files"] == 1
    assert stats["skipped"] == 2


def test_zip_slip_is_rejected(tmp_path):
    make_zip(tmp_path / "evil.zip", {"repo-main/../../evil.txt": b"x"})
    with pytest.raises(UnsafeZipError):
        extract_zip_safely(tmp_path / "evil.zip", tmp_path / "out", strip_top_level=True, **LIMITS)
    assert not (tmp_path / "evil.txt").exists()


def test_absolute_path_is_rejected(tmp_path):
    make_zip(tmp_path / "evil.zip", {"/etc/evil.txt": b"x"})
    with pytest.raises(UnsafeZipError):
        extract_zip_safely(tmp_path / "evil.zip", tmp_path / "out", strip_top_level=True, **LIMITS)


def test_big_file_skipped_and_total_limit_enforced(tmp_path):
    make_zip(tmp_path / "big.zip", {"r/big.bin": b"a" * 200_000, "r/ok.txt": b"hi"})
    stats = extract_zip_safely(tmp_path / "big.zip", tmp_path / "out1", strip_top_level=True, **LIMITS)
    assert stats["files"] == 1 and stats["skipped"] == 1

    make_zip(tmp_path / "bomb.zip", {f"r/f{i}.bin": b"a" * 90_000 for i in range(3)})
    with pytest.raises(UnsafeZipError):
        extract_zip_safely(
            tmp_path / "bomb.zip",
            tmp_path / "out2",
            strip_top_level=True,
            **{**LIMITS, "max_total_bytes": 200_000},
        )
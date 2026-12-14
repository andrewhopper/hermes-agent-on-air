"""Fork delta F4: browser uploads published to an ocpfs export and redeemed in the guest."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from hermes_cli import ocpfs_uploads as fs


def _staged(tmp_path: Path, data: bytes = b"hello ocpfs") -> tuple[Path, Path]:
    home = tmp_path / "profiles" / "work"
    (home / "uploads").mkdir(parents=True)
    staged = home / "uploads" / "web-abc-report.pdf"
    staged.write_bytes(data)
    return staged, home


def test_publish_is_off_without_root(tmp_path):
    staged, home = _staged(tmp_path)
    assert fs.publish(staged, home, env={}) is None
    assert not fs.publish_enabled({})


def test_publish_then_resolve_roundtrip(tmp_path):
    staged, home = _staged(tmp_path)
    export = tmp_path / "export"
    ref = fs.publish(staged, home, env={fs.ROOT_ENV: str(export), fs.EXPORT_ENV: "hermes-uploads-work"})
    assert ref["schema"] == fs.REF_SCHEMA
    assert ref["export"] == "hermes-uploads-work"
    assert ref["path"].startswith("work/") and ref["path"].endswith("web-abc-report.pdf")
    assert ref["size"] == len(b"hello ocpfs")
    # the guest sees the export at its own mount, not at the dashboard's root
    source = fs.resolve(ref, max_bytes=1024, env={fs.MOUNT_ENV: str(export)})
    assert source.read_bytes() == b"hello ocpfs"
    assert oct(os.stat(source).st_mode & 0o777) == "0o640"


@pytest.mark.parametrize("path", ["/etc/passwd", "../outside", "work/../../outside", ""])
def test_resolve_refuses_paths_outside_the_mount(tmp_path, path):
    mount = tmp_path / "mount"
    mount.mkdir()
    (tmp_path / "outside").write_text("x")
    ref = {"schema": fs.REF_SCHEMA, "export": "e", "path": path, "size": 1, "sha256": "0"}
    with pytest.raises((ValueError, FileNotFoundError)):
        fs.resolve(ref, max_bytes=1024, env={fs.MOUNT_ENV: str(mount)})


def test_resolve_refuses_symlink_out_of_mount(tmp_path):
    mount = tmp_path / "mount"
    (mount / "work").mkdir(parents=True)
    secret = tmp_path / "secret"
    secret.write_text("x")
    (mount / "work" / "link").symlink_to(secret)
    ref = {"schema": fs.REF_SCHEMA, "export": "e", "path": "work/link", "size": 1, "sha256": "0"}
    with pytest.raises(ValueError):
        fs.resolve(ref, max_bytes=1024, env={fs.MOUNT_ENV: str(mount)})


def test_resolve_refuses_changed_bytes_and_oversize(tmp_path):
    staged, home = _staged(tmp_path)
    export = tmp_path / "export"
    ref = fs.publish(staged, home, env={fs.ROOT_ENV: str(export)})
    env = {fs.MOUNT_ENV: str(export)}
    with pytest.raises(ValueError, match="size limit"):
        fs.resolve(ref, max_bytes=3, env=env)
    (export / ref["path"]).write_bytes(b"tampered!!!")
    with pytest.raises(ValueError, match="does not match"):
        fs.resolve(ref, max_bytes=1024, env=env)


def test_resolve_without_mount_is_refused(tmp_path):
    assert not fs.redeem_enabled({})
    with pytest.raises(ValueError, match="no ocpfs uploads mount"):
        fs.resolve({"schema": fs.REF_SCHEMA}, max_bytes=1, env={})


def test_has_ref():
    assert fs.has_ref({"install_id": "x", "ocpfs": {"path": "a"}})
    assert not fs.has_ref({"install_id": "x"})
    assert not fs.has_ref(None)

"""Fork delta F4 (Overwatch): browser uploads published to an ocpfs export.

With the agent launcher (F3) the agent runs in an OCP guest on another node, so a file staged in
the dashboard's ``<profile home>/uploads`` is not visible to it. When an export is configured, the
upload route also publishes the staged file into that export and adds an ``ocpfs`` ref to the
``staged_upload`` receipt. The guest mounts the export read-only and redeems the ref from its own
mount; it never trusts the dashboard's paths or install id.

    dashboard: HERMES_OCPFS_UPLOADS_ROOT=<host dir of the export>  HERMES_OCPFS_UPLOADS_EXPORT=<name>
    guest:     HERMES_OCPFS_UPLOADS_MOUNT=/uploads   (launcher adds -v <name>:/uploads:ro)

Unset, both sides behave exactly as upstream. Standard library only, so the guest needs no web stack.
"""

from __future__ import annotations

import hashlib
import os
import re
import secrets
from pathlib import Path, PurePosixPath

ROOT_ENV = "HERMES_OCPFS_UPLOADS_ROOT"
EXPORT_ENV = "HERMES_OCPFS_UPLOADS_EXPORT"
MOUNT_ENV = "HERMES_OCPFS_UPLOADS_MOUNT"
DEFAULT_EXPORT = "hermes-uploads"
REF_SCHEMA = "ocpfs.ref/v1"

_SAFE = re.compile(r"[^A-Za-z0-9._-]+")
_CHUNK = 1024 * 1024


def _safe(name: str) -> str:
    cleaned = _SAFE.sub("_", PurePosixPath(str(name or "")).name).strip("._")
    return cleaned[:120] or "attachment"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def publish_enabled(env: dict[str, str] | None = None) -> bool:
    return bool((env if env is not None else os.environ).get(ROOT_ENV, "").strip())


def publish(staged: Path, profile_home: Path, env: dict[str, str] | None = None) -> dict | None:
    """Copy one staged upload into the export and return its ref, or None when no export is set.

    The copy lands at ``<root>/<profile>/<hex>-<name>``; the ref names the export and that relative
    path, plus the size and sha256 the guest checks before it reads the file.
    """
    env = env if env is not None else dict(os.environ)
    root_text = env.get(ROOT_ENV, "").strip()
    if not root_text:
        return None
    root = Path(root_text)
    profile = _safe(Path(profile_home).name) or "default"
    folder = root / profile
    folder.mkdir(parents=True, exist_ok=True, mode=0o750)
    rel = PurePosixPath(profile) / f"{secrets.token_hex(8)}-{_safe(Path(staged).name)}"
    target = root / rel
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o640)
    digest = hashlib.sha256()
    size = 0
    try:
        with os.fdopen(fd, "wb") as out, Path(staged).open("rb") as src:
            while chunk := src.read(_CHUNK):
                out.write(chunk)
                digest.update(chunk)
                size += len(chunk)
            out.flush()
            os.fsync(out.fileno())
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    return {
        "schema": REF_SCHEMA,
        "export": env.get(EXPORT_ENV, "").strip() or DEFAULT_EXPORT,
        "path": str(rel),
        "size": size,
        "sha256": digest.hexdigest(),
    }


def has_ref(descriptor: object) -> bool:
    return isinstance(descriptor, dict) and isinstance(descriptor.get("ocpfs"), dict)


def redeem_enabled(env: dict[str, str] | None = None) -> bool:
    return bool((env if env is not None else os.environ).get(MOUNT_ENV, "").strip())


def resolve(ref: object, max_bytes: int, env: dict[str, str] | None = None) -> Path:
    """The file an ``ocpfs`` ref names under this guest's read-only mount.

    Refused when the path leaves the mount, is not a regular file, or its size or sha256 differ
    from the ref. Raises ValueError with a message the attach flow shows as is.
    """
    env = env if env is not None else dict(os.environ)
    mount_text = env.get(MOUNT_ENV, "").strip()
    if not mount_text:
        raise ValueError("this agent has no ocpfs uploads mount")
    if not isinstance(ref, dict) or ref.get("schema") != REF_SCHEMA:
        raise ValueError("invalid ocpfs upload ref")
    rel = ref.get("path")
    if not isinstance(rel, str) or not rel or rel.startswith("/") or ".." in PurePosixPath(rel).parts:
        raise ValueError("ocpfs upload ref is outside its export")
    mount = Path(mount_text).resolve(strict=True)
    candidate = mount / rel
    if candidate.is_symlink():
        raise ValueError("ocpfs upload is not a regular file")
    source = candidate.resolve(strict=True)
    if not source.is_relative_to(mount) or not source.is_file():
        raise ValueError("ocpfs upload ref is outside its export")
    size = source.stat().st_size
    if size > max_bytes:
        raise ValueError("ocpfs upload exceeds the browser attachment size limit")
    if ref.get("size") != size or ref.get("sha256") != _sha256(source):
        raise ValueError("ocpfs upload does not match its ref; select the file again")
    return source

"""Verify the immutable supplied CFD snapshot against its SHA-256 manifest."""

import hashlib
import json
from pathlib import Path


def verify(root: Path) -> list[str]:
    """Return missing, unexpected or modified reference paths."""
    manifest = json.loads((root / "SHA256.json").read_text())
    actual = {
        str(p.relative_to(root)) for p in (root / "CFD_Course-main").rglob("*") if p.is_file()
    }
    errors = [f"missing: {p}" for p in sorted(set(manifest) - actual)]
    errors += [f"unexpected: {p}" for p in sorted(actual - set(manifest))]
    for name in sorted(set(manifest) & actual):
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != manifest[name]:
            errors.append(f"modified: {name}")
    return errors


if __name__ == "__main__":
    problems = verify(Path(__file__).resolve().parents[1] / "references")
    if problems:
        raise SystemExit("\n".join(problems))
    print("Reference integrity verified.")

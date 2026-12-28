"""Third-party tools the Referee runs, pinned so a version of me-md always checks the same way."""

import hashlib
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

GITLEAKS_VERSION = "8.30.1"
GITLEAKS_URL = (
    "https://github.com/gitleaks/gitleaks/releases/download"
    f"/v{GITLEAKS_VERSION}/gitleaks_{GITLEAKS_VERSION}_linux_x64.tar.gz"
)
GITLEAKS_SHA256 = "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"


def gitleaks() -> Path:
    """The pinned gitleaks binary, downloaded and verified on first use."""
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    binary = cache / "me-md-referee" / f"gitleaks-{GITLEAKS_VERSION}" / "gitleaks"
    if binary.exists():
        return binary
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "gitleaks.tar.gz"
        subprocess.run(["curl", "-fsSL", "-o", str(archive), GITLEAKS_URL], check=True)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        if digest != GITLEAKS_SHA256:
            raise RuntimeError(
                f"gitleaks download has sha256 {digest}, expected {GITLEAKS_SHA256}"
            )
        with tarfile.open(archive) as tar:
            tar.extract("gitleaks", tmp, filter="data")
        binary.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(Path(tmp) / "gitleaks", binary)
    binary.chmod(0o755)
    return binary

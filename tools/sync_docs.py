"""Publish public pages only. Install a reviewed copy outside the checkout on Linux."""
import ctypes
import fcntl
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

URL = "https://github.com/rustemnasyrov/dante-docs.git"
STATE = Path.home() / ".local/share/dante-docs"
LIVE = Path.home() / "njord/software/update-server/docs"
REPO = STATE / "mirror.git"


def git(*args):
    return subprocess.check_output(["git", "-C", REPO, *args], timeout=100)


def sync():
    if not REPO.exists():
        subprocess.run(["git", "init", "--bare", "-q", REPO], check=True)
    revision = STATE / "revision"
    sha = git("ls-remote", "--exit-code", URL, "refs/heads/main").split()[0]
    if revision.exists() and revision.read_bytes() == sha and (LIVE / "index.html").exists():
        return
    git("fetch", "--quiet", "--depth=1", "--no-tags", URL, "refs/heads/main")
    sha = git("rev-parse", "FETCH_HEAD").strip()
    entries = git("ls-tree", "-rz", sha, "--", "index.html", "dist").split(b"\0")
    with tempfile.TemporaryDirectory(dir=STATE) as tmp:
        stage = Path(tmp)
        stage.chmod(0o755)
        for record in filter(None, entries):
            meta, name = record.split(b"\t", 1)
            mode, kind, oid = meta.split()
            path = Path(name.decode())
            if path != Path("index.html") and (path.parent != Path("dist") or path.suffix not in (".pdf", ".html")):
                continue
            if kind != b"blob" or mode != b"100644":
                raise ValueError(path)
            body = git("cat-file", "blob", oid)
            if not body or (path.suffix == ".pdf" and not body.startswith(b"%PDF-")):
                raise ValueError(path)
            if path.suffix == ".html" and "</html>" not in body.decode().lower():
                raise ValueError(path)
            (stage / path).parent.mkdir(exist_ok=True)
            (stage / path).write_bytes(body)
        for path in LIVE.rglob("*"):
            if path.is_file() and not (stage / path.relative_to(LIVE)).is_file():
                raise ValueError(f"Would drop live file {path.name}")
        if not (stage / "index.html").is_file() or not (stage / "dist").is_dir():
            raise ValueError("Incomplete publication")
        # Linux RENAME_EXCHANGE keeps /docs available during the swap.
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.renameat2(-100, os.fsencode(stage), -100, os.fsencode(LIVE), 2):
            raise OSError(ctypes.get_errno(), "renameat2")
        previous = STATE / "previous"
        if previous.exists():
            shutil.rmtree(previous)
        stage.rename(previous)
    revision.write_bytes(sha)
    print("Published", sha.decode())


if __name__ == "__main__":
    os.environ["GIT_TERMINAL_PROMPT"] = "0"
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "sync.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sync()

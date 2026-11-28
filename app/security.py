import ipaddress
import shlex
import socket
import subprocess
from pathlib import Path
from urllib.parse import urlparse
from .config import settings


class SecurityError(Exception):
    pass


def safe_path(rel: str) -> Path:
    """Resolve a path and refuse anything that leaves the workspace (.., absolute paths, symlinks)."""
    root = settings.workspace.resolve()
    p = (root / rel).resolve()

    if not p.is_relative_to(root):
        raise SecurityError(f"Path escapes workspace: {rel}")
    return p


ALLOWED_COMMANDS = {"ls", "cat", "head", "tail", "wc",
                    "grep", "pwd", "date", "echo", "sort", "uniq"}


def run_command(cmd: str, timeout: int = 10) -> str:
    """Run one allow-listed command, no shell, inside the workspace, with a timeout."""
    argv = shlex.split(cmd)

    if not argv:
        raise SecurityError("Empty command")

    if argv[0] not in ALLOWED_COMMANDS:
        raise SecurityError(f"Command not allowed: {argv[0]}")

    for a in argv[1:]:
        if ".." in a or a.startswith(("/", "~")):
            raise SecurityError(f"Argument not allowed: {a}")

    r = subprocess.run(argv, cwd=settings.workspace, capture_output=True, text=True,
                       timeout=timeout, shell=False, env={"PATH": "/usr/bin:/bin"})
    return f"exit={r.returncode}\n" + (r.stdout + r.stderr)[: settings.max_output_chars]


def is_safe_url(url: str) -> bool:
    """Block non-http(s) schemes and any host resolving to a private/loopback/link-local address (SSRF)."""
    u = urlparse(url)

    if u.scheme not in ("http", "https") or not u.hostname:
        return False

    try:
        infos = socket.getaddrinfo(u.hostname, None)
    except socket.gaierror:
        return False

    for *_, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False

    return True

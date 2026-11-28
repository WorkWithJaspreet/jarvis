import pytest
from app import security
from app.security import SecurityError, is_safe_url, run_command, safe_path


@pytest.fixture(autouse=True)
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(security.settings, "workspace", tmp_path)


def test_path_escape_blocked():
    for bad in ["../../etc/passwd", "/etc/passwd", "a/../../x"]:
        with pytest.raises(SecurityError):
            safe_path(bad)


def test_path_inside_ok():
    assert safe_path("notes/a.txt").name == "a.txt"


def test_shell_allowlist():
    for bad in ["rm -rf x", "cat ../secret", "cat /etc/passwd", "curl http://x"]:
        with pytest.raises(SecurityError):
            run_command(bad)


def test_shell_reads_workspace(tmp_path):
    (tmp_path / "a.txt").write_text("hello")
    assert "hello" in run_command("cat a.txt")


def test_ssrf_blocked():
    for bad in ["http://127.0.0.1:8000", "file:///etc/passwd", "http://169.254.169.254/latest/meta-data"]:
        assert not is_safe_url(bad)

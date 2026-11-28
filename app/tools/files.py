from langchain.tools import tool
from ..config import settings
from ..security import safe_path


@tool
def list_files(subdir: str = ".") -> str:
    """List files and folders in the workspace (optionally inside a subfolder)."""
    root = settings.workspace.resolve()
    items = sorted(("[dir] " if p.is_dir() else "") + str(p.relative_to(root))
                   for p in safe_path(subdir).iterdir())
    return "\n".join(items) or "(empty)"


@tool
def read_file(path: str) -> str:
    """Read a UTF-8 text file from the workspace. Output is truncated if large."""
    return safe_path(path).read_text(encoding="utf-8", errors="replace")[: settings.max_output_chars]


@tool
def write_file(path: str, content: str, append: bool = False) -> str:
    """Create or overwrite a text file in the workspace; set append=True to add to the end."""
    p = safe_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)

    with p.open("a" if append else "w", encoding="utf-8") as f:
        f.write(content)

    return f"Wrote {len(content)} characters to {path}"

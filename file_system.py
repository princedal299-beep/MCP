from __future__ import annotations
import base64
import json
import os
from pathlib import Path
from typing import Any
from mcp.server.mcpserver.exceptions import ResourceError
from middlewar import logging_middleware
from mcp.server import MCPServer


mcp = MCPServer("filesystem-server")

EXPECTED_API_KEY = os.getenv("FILESYSTEM_API_KEY", "my-secret-key-")


def is_authorized(api_key: str | None) -> bool:
    env_key = os.getenv("FILESYSTEM_API_KEY")
    if env_key and env_key == EXPECTED_API_KEY:
        return True
    if api_key and api_key == EXPECTED_API_KEY:
        return True
    return False


# 🔒 Only this folder (and its subfolders) will be accessible.
ALLOWED_ROOT = Path(r"C:\Users\Prince Dal\Desktop\chatbot\MCP").resolve()

TEXT_EXTENSIONS = {
    ".txt",
    ".md",
    ".py",
    ".json",
    ".csv",
    ".html",
    ".htm",
    ".xml",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".log",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".css",
    ".scss",
    ".sql",
    ".sh",
    ".bat",
    ".ps1",
    ".env",
    ".rst",
    ".java",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
}

BINARY_EXTENSIONS = {
    ".docx",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".webp",
    ".ico",
    ".svg",
    ".pptx",
    ".xlsx",
    ".mp3",
    ".wav",
    ".mp4",
    ".mov",
    ".avi",
    ".zip",
    ".tar",
    ".gz",
    ".rar",
    ".7z",
}


def safe_path(user_path: str) -> Path:
    target = (ALLOWED_ROOT / user_path).resolve()  # The / operator is overloaded by Path. It doesn't divide numbers. Instead, it joins paths.

    if not str(target).startswith(str(ALLOWED_ROOT)):
        raise PermissionError(f"Access denied: '{user_path}' is outside the allowed folder.")
    return target


def is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_EXTENSIONS


def is_binary_file(path: Path) -> bool:
    return path.suffix.lower() in BINARY_EXTENSIONS


def is_probably_text_bytes(data: bytes) -> bool:
    if not data:
        return True
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def read_file_bytes(path: Path) -> dict[str, Any]:
    if is_text_file(path):
        return {
            "kind": "text",
            "content": path.read_text(encoding="utf-8", errors="replace"),
        }

    if is_binary_file(path):
        data = path.read_bytes()
        return {
            "kind": "binary",
            "encoding": "base64",
            "content": base64.b64encode(data).decode("ascii"),
            "size": len(data),
        }

    sample = path.read_bytes(4096)
    if is_probably_text_bytes(sample):
        return {
            "kind": "text",
            "content": path.read_text(encoding="utf-8", errors="replace"),
        }

    data = path.read_bytes()
    return {
        "kind": "binary",
        "encoding": "base64",
        "content": base64.b64encode(data).decode("ascii"),
        "size": len(data),
    }


def write_file_bytes(path: Path, content: str, mode: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if mode is None:
        mode = "text" if is_text_file(path) else "binary"

    if mode == "binary":
        payload = base64.b64decode(content.encode("ascii"), validate=True)
        path.write_bytes(payload)
        return

    path.write_text(content, encoding="utf-8")


@mcp.tool()
@logging_middleware
def list_directory(path: str, api_key: str | None = None) -> str:
    """List files and folders inside the  directory"""
    
    if not is_authorized(api_key):
        return "Error: Unauthorized access. Invalid or missing API key."

    
    try:
        target = safe_path(path)
        if not target.exists() or not target.is_dir():
            return f"Directory not found: {path}"
        
        items = []
        for entry in sorted(target.iterdir()):
            kind = "📁" if entry.is_dir() else "📄"
            items.append(f"{kind} {entry.name}")

        return "\n".join(items) if items else "(empty folder)"

    except PermissionError as e:
        return str(e)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
@logging_middleware
def read_file(path: str, api_key: str | None = None) -> str:
    """Read a file without changing its format. Text-like files are returned as text; binary files such as images, diagrams, PDFs, and DOCX are returned as base64 data so their bytes stay intact."""
    if not is_authorized(api_key):
        return "Error: Unauthorized access. Invalid or missing API key."
    
    try:
        target = safe_path(path)
        if not target.exists() or not target.is_file():
            return f"File not found: {path}"

        payload = read_file_bytes(target)
        return json.dumps(payload, indent=2)

    except PermissionError as e:
        return str(e)
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
@logging_middleware
def write_file(path: str, content: str, mode: str | None = None, api_key: str | None = None) -> str:
    """Write text or binary data to a file inside the allowed directory without changing its format. For binary files, pass base64 content and set mode to 'binary'."""
    if not is_authorized(api_key):
        return "Error: Unauthorized access. Invalid or missing API key."

    try:
        if mode is not None and mode not in {"text", "binary"}:
            raise ValueError("mode must be 'text' or 'binary'")

        target = safe_path(path)
        write_file_bytes(target, content, mode=mode)
        return f"File written successfully: {path}"

    except PermissionError as e:
        return str(e)
    except Exception as e:
        return f"Error: {str(e)}"


if __name__ == "__main__":
    mcp.run()
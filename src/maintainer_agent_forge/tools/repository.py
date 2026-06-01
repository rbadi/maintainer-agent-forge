"""Safe read-only repository tools."""

from __future__ import annotations

import subprocess
from pathlib import Path


class ToolError(RuntimeError):
    """Raised when a read-only tool cannot complete safely."""


class RepositoryTools:
    """A tiny read-only tool facade scoped to one repository root."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        if not self.root.exists() or not self.root.is_dir():
            raise ToolError(f"repository root does not exist: {self.root}")

    def resolve(self, path: str | Path) -> Path:
        candidate = (self.root / path).resolve()
        if self.root != candidate and self.root not in candidate.parents:
            raise ToolError(f"path escapes repository root: {path}")
        return candidate

    def exists_any(self, candidates: list[str]) -> str | None:
        for candidate in candidates:
            if self.resolve(candidate).exists():
                return candidate.replace("\\", "/")
        return None

    def count_any(self, candidates: list[str], patterns: list[str] | None = None) -> int:
        count = 0
        for candidate in candidates:
            if self.resolve(candidate).exists():
                count += 1
        for pattern in patterns or []:
            count += sum(1 for path in self.root.rglob(pattern) if ".git" not in path.parts)
        return count

    def read_text(self, path: str, max_chars: int = 12000) -> str:
        target = self.resolve(path)
        if not target.is_file():
            raise ToolError(f"not a readable file: {path}")
        return target.read_text(encoding="utf-8", errors="replace")[:max_chars]

    def list_files(self, max_files: int = 500) -> list[str]:
        files: list[str] = []
        for path in sorted(self.root.rglob("*")):
            if should_skip(path) or not path.is_file():
                continue
            files.append(str(path.relative_to(self.root)).replace("\\", "/"))
            if len(files) >= max_files:
                break
        return files

    def search(self, terms: list[str], max_hits: int = 50) -> list[tuple[str, str]]:
        hits: list[tuple[str, str]] = []
        lowered = [term.lower() for term in terms]
        for file_path in self.list_files(max_files=1000):
            path = self.resolve(file_path)
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for line in text.splitlines():
                if any(term in line.lower() for term in lowered):
                    hits.append((file_path, line.strip()[:200]))
                    if len(hits) >= max_hits:
                        return hits
        return hits

    def git_subjects(self, limit: int = 30) -> list[str]:
        if not (self.root / ".git").exists():
            return []
        try:
            result = subprocess.run(
                ["git", "log", f"-n{limit}", "--pretty=%s"],
                cwd=self.root,
                capture_output=True,
                check=True,
                text=True,
                timeout=10,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
            return []
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]

    def git_authors(self, limit: int = 100) -> set[str]:
        if not (self.root / ".git").exists():
            return set()
        try:
            result = subprocess.run(
                ["git", "log", f"-n{limit}", "--format=%ae"],
                cwd=self.root,
                capture_output=True,
                check=True,
                text=True,
                timeout=10,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
            return set()
        return {line.strip().lower() for line in result.stdout.splitlines() if line.strip()}


def should_skip(path: Path) -> bool:
    ignored_parts = {".git", "__pycache__", ".pytest_cache", ".venv", "dist", "build"}
    if any(part in ignored_parts for part in path.parts):
        return True
    if path.name in {"RUN.md", "run.json"}:
        return True
    return path.suffix in {".pyc", ".pyo", ".png", ".jpg", ".jpeg", ".gif", ".zip", ".gz"}

"""Local JSON store for the Eyecandy technique library."""

from __future__ import annotations

import json
import os
import re
import tempfile
import threading
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

BUNDLED_DATA = Path(__file__).parent / "data" / "techniques.json"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class Example(BaseModel):
    model_config = ConfigDict(extra="ignore")
    title: str
    creator: Optional[str] = None
    year: Optional[int] = None
    url: Optional[str] = None
    notes: Optional[str] = None


class Technique(BaseModel):
    model_config = ConfigDict(extra="ignore")
    slug: str
    name: str
    category: str
    description: str = ""
    tags: List[str] = Field(default_factory=list)
    aliases: List[str] = Field(default_factory=list)
    related: List[str] = Field(default_factory=list)
    examples: List[Example] = Field(default_factory=list)
    url: Optional[str] = None


class Library(BaseModel):
    model_config = ConfigDict(extra="ignore")
    version: int = 1
    categories: Dict[str, str] = Field(default_factory=dict)
    techniques: List[Technique] = Field(default_factory=list)


def data_path() -> Path:
    env = os.environ.get("EYECANDY_DATA_PATH")
    return Path(env).expanduser() if env else BUNDLED_DATA


class Store:
    """Loads the library from disk, reloading when the file changes."""

    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = path or data_path()
        self._lock = threading.Lock()
        self._mtime: Optional[float] = None
        self._lib: Optional[Library] = None

    def library(self) -> Library:
        try:
            mtime = self.path.stat().st_mtime
        except FileNotFoundError:
            raise RuntimeError(
                f"Data file not found at {self.path}. Set EYECANDY_DATA_PATH to a techniques JSON file, "
                "or unset it to use the bundled seed data."
            ) from None
        with self._lock:
            if self._lib is None or mtime != self._mtime:
                try:
                    raw = json.loads(self.path.read_text(encoding="utf-8"))
                except json.JSONDecodeError as e:
                    raise RuntimeError(f"Data file {self.path} is not valid JSON: {e}") from None
                self._lib = Library.model_validate(raw)
                self._mtime = mtime
            return self._lib

    def save(self, lib: Library) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(lib.model_dump(exclude_none=True), f, indent=2, ensure_ascii=False)
                f.write("\n")
            os.replace(tmp, self.path)
            self._lib = lib
            self._mtime = self.path.stat().st_mtime

    # ---- lookups ----

    def by_slug(self) -> Dict[str, Technique]:
        return {t.slug: t for t in self.library().techniques}

    def resolve(self, ref: str) -> Optional[Technique]:
        """Find a technique by slug, display name or alias (case-insensitive)."""
        key = ref.strip().lower()
        norm = slugify(key)
        for t in self.library().techniques:
            if t.slug == key or t.slug == norm or t.name.lower() == key:
                return t
            if any(a.lower() == key for a in t.aliases):
                return t
        return None


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

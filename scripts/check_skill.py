#!/usr/bin/env python3
"""Validate luxury-rust skill manifests, TOML lints, and relative markdown links."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]


FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
FENCE_RE = re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`]*`")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")

REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "README.ru.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "agents/openai.yaml",
    "assets/lints/lints.toml",
    "assets/lints/clippy.toml",
    "evals/evals.json",
    "references/best-practices.md",
    "references/porting-guide.md",
    "references/review-guide.md",
    "references/architecture-and-crates.md",
    "references/pgo-and-performance.md",
    "references/prompt-engine.md",
    "references/rust-api-guidelines.md",
    "references/effective-rust.md",
    "references/rust-design-patterns.md",
    "references/microsoft-rust-guidelines.md",
    "references/google-rust-style-guide.md",
    "references/bevy.md",
)


def _strip_code_blocks(text: str) -> str:
    text = FENCE_RE.sub("", text)
    return INLINE_CODE_RE.sub("", text)


def _normalize_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split()[0] if target.split() else target
        target = target.strip("'\"")
    target = target.split("#", 1)[0].split("?", 1)[0]
    return target


def _check_frontmatter(skill_md: Path, errors: list[str]) -> None:
    text = skill_md.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        errors.append(f"{skill_md}: missing or malformed YAML frontmatter")
        return
    fm = match.group(1)
    if not re.search(r"^name:\s*luxury-rust\s*$", fm, re.MULTILINE):
        errors.append(f"{skill_md}: frontmatter must declare `name: luxury-rust`")
    if not re.search(r"^description:\s*\S+", fm, re.MULTILINE):
        errors.append(f"{skill_md}: frontmatter must declare a non-empty `description`")


def _check_markdown_links(root: Path, errors: list[str]) -> None:
    md_files = list(root.glob("*.md")) + list((root / "references").glob("*.md"))
    for md_file in md_files:
        cleaned = _strip_code_blocks(md_file.read_text(encoding="utf-8"))
        for match in LINK_RE.finditer(cleaned):
            raw_target = match.group(1).strip()
            target = _normalize_target(raw_target)
            if not target or target.startswith("#") or SCHEME_RE.match(target):
                continue
            resolved = (md_file.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"{md_file.relative_to(root)}: broken relative link `{raw_target}`")


def _check_manifests(root: Path, errors: list[str]) -> None:
    openai_yaml = root / "agents" / "openai.yaml"
    if openai_yaml.is_file():
        yaml_text = openai_yaml.read_text(encoding="utf-8")
        for key in ("display_name:", "short_description:", "default_prompt:"):
            if key not in yaml_text:
                errors.append(f"agents/openai.yaml: missing `{key}`")

    evals_path = root / "evals" / "evals.json"
    if evals_path.is_file():
        try:
            data = json.loads(evals_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"evals/evals.json: invalid JSON ({exc})")
        else:
            if data.get("skill_name") != "luxury-rust":
                errors.append("evals/evals.json: `skill_name` must equal `luxury-rust`")
            if not isinstance(data.get("evals"), list) or not data["evals"]:
                errors.append("evals/evals.json: `evals` must be a non-empty list")
            if not isinstance(data.get("trigger_checks"), list) or not data["trigger_checks"]:
                errors.append("evals/evals.json: `trigger_checks` must be a non-empty list")

    if tomllib is not None:
        for rel in ("assets/lints/lints.toml", "assets/lints/clippy.toml"):
            toml_path = root / rel
            if toml_path.is_file():
                try:
                    parsed = tomllib.loads(toml_path.read_text(encoding="utf-8"))
                except tomllib.TOMLDecodeError as exc:
                    errors.append(f"{rel}: invalid TOML ({exc})")
                else:
                    if rel.endswith("lints.toml"):
                        unsafe_level = parsed.get("lints", {}).get("rust", {}).get("unsafe_code")
                        if unsafe_level != "forbid":
                            errors.append(f"{rel}: `[lints.rust].unsafe_code` must be `forbid`")


def validate_repo(root: Path) -> list[str]:
    """Return a list of validation errors for the skill repository at `root`."""
    errors: list[str] = []
    if not root.is_dir():
        return [f"{root}: directory does not exist"]

    for rel in REQUIRED_FILES:
        path = root / rel
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"missing or empty required file: {rel}")

    skill_md = root / "SKILL.md"
    if skill_md.is_file():
        _check_frontmatter(skill_md, errors)

    _check_manifests(root, errors)
    _check_markdown_links(root, errors)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate luxury-rust skill repository.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root path")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    errors = validate_repo(root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"OK: {root} passed all checks ({len(REQUIRED_FILES)} required files verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

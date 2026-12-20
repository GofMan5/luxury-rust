"""Automated validation and scaffold tests for the luxury-rust skill repository."""

from __future__ import annotations

import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_skill  # noqa: E402
import scaffold_workspace  # noqa: E402


class SkillValidationTests(unittest.TestCase):
    def test_repository_passes_check_skill(self) -> None:
        errors = check_skill.validate_repo(REPO_ROOT)
        self.assertEqual(errors, [], f"unexpected validation errors: {errors}")

    def test_detects_broken_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            copy_dir = Path(tmp) / "skill"
            shutil.copytree(REPO_ROOT, copy_dir, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            readme = copy_dir / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8") + "\n[broken](does/not/exist.md)\n",
                encoding="utf-8",
            )
            errors = check_skill.validate_repo(copy_dir)
            self.assertTrue(any("broken relative link" in e for e in errors))

    def test_detects_bad_frontmatter_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            copy_dir = Path(tmp) / "skill"
            shutil.copytree(REPO_ROOT, copy_dir, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            skill_md = copy_dir / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8").replace("name: luxury-rust", "name: wrong"),
                encoding="utf-8",
            )
            errors = check_skill.validate_repo(copy_dir)
            self.assertTrue(any("name: luxury-rust" in e for e in errors))

    def test_prompt_engine_activation_wired(self) -> None:
        skill_text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        prompt_engine_text = (REPO_ROOT / "references" / "prompt-engine.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("prompt-engine activate", skill_text)
        self.assertIn("references/prompt-engine.md", skill_text)
        self.assertIn("prompt-engine activate", prompt_engine_text)
        self.assertIn("prompt-engine deactivate", prompt_engine_text)


class WorkspaceScaffoldTests(unittest.TestCase):
    def test_headless_scaffold_omits_ui_and_gpui(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rust-app"
            scaffold_workspace.scaffold(out, "demo-cli", with_gpui=False, force=False)

            self.assertFalse((out / "crates" / "ui").exists())
            root_toml = tomllib.loads((out / "Cargo.toml").read_text(encoding="utf-8"))
            self.assertEqual(
                root_toml["workspace"]["members"],
                ["crates/domain", "crates/core", "crates/app"],
            )
            self.assertEqual(root_toml["profile"]["release"]["lto"], "fat")
            self.assertEqual(root_toml["profile"]["release"]["panic"], "abort")
            self.assertEqual(
                root_toml["workspace"]["lints"]["rust"]["unsafe_code"],
                "forbid",
            )
            for toml_file in out.rglob("*.toml"):
                text = toml_file.read_text(encoding="utf-8")
                self.assertNotIn("gpui", text.lower())
                if toml_file.name == "Cargo.toml":
                    tomllib.loads(text)

    def test_gpui_scaffold_adds_isolated_ui_crate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rust-app"
            scaffold_workspace.scaffold(out, "demo-gui", with_gpui=True, force=False)

            self.assertTrue((out / "crates" / "ui" / "src" / "lib.rs").is_file())
            root_toml = tomllib.loads((out / "Cargo.toml").read_text(encoding="utf-8"))
            self.assertIn("crates/ui", root_toml["workspace"]["members"])

            domain_text = (out / "crates" / "domain" / "Cargo.toml").read_text(encoding="utf-8")
            core_text = (out / "crates" / "core" / "Cargo.toml").read_text(encoding="utf-8")
            self.assertNotIn("gpui", domain_text.lower())
            self.assertNotIn("gpui", core_text.lower())

            for toml_file in out.rglob("Cargo.toml"):
                tomllib.loads(toml_file.read_text(encoding="utf-8"))

    def test_rejects_invalid_project_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                scaffold_workspace.scaffold(
                    Path(tmp) / "bad",
                    "Invalid Name!",
                    with_gpui=False,
                    force=False,
                )


if __name__ == "__main__":
    unittest.main()

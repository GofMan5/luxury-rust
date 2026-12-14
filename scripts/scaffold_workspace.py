#!/usr/bin/env python3
"""Scaffold a Clean/Hexagonal 100% Safe Rust workspace following luxury-rust standards."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_lints_as_workspace(lints_path: Path) -> str:
    text = lints_path.read_text(encoding="utf-8")
    return text.replace("[lints.rust]", "[workspace.lints.rust]").replace(
        "[lints.clippy]", "[workspace.lints.clippy]"
    )


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def scaffold(target: Path, project_name: str, *, with_gpui: bool, force: bool) -> None:
    """Create a Clean/Hexagonal Cargo workspace under `target`."""
    if not NAME_RE.match(project_name):
        raise ValueError(
            f"invalid project name `{project_name}`: must match ^[a-z][a-z0-9_-]*$"
        )

    if target.exists() and any(target.iterdir()) and not force:
        raise FileExistsError(
            f"target directory `{target}` is not empty (pass --force to overwrite)"
        )

    crate_prefix = project_name.replace("-", "_")
    domain_pkg = f"{project_name}-domain"
    core_pkg = f"{project_name}-core"
    ui_pkg = f"{project_name}-ui"
    domain_ident = f"{crate_prefix}_domain"
    core_ident = f"{crate_prefix}_core"
    ui_ident = f"{crate_prefix}_ui"

    lints_src = REPO_ROOT / "assets" / "lints" / "lints.toml"
    clippy_src = REPO_ROOT / "assets" / "lints" / "clippy.toml"
    workspace_lints = _load_lints_as_workspace(lints_src).strip()
    clippy_toml = clippy_src.read_text(encoding="utf-8")

    members = ['  "crates/domain"', '  "crates/core"', '  "crates/app"']
    if with_gpui:
        members.insert(2, '  "crates/ui"')

    workspace_deps = [
        f'{domain_pkg} = {{ path = "crates/domain" }}',
        f'{core_pkg} = {{ path = "crates/core" }}',
        'anyhow = "1"',
        'thiserror = "2"',
        'tracing = "0.1"',
        'tracing-subscriber = { version = "0.3", features = ["env-filter"] }',
    ]
    if with_gpui:
        workspace_deps.insert(2, f'{ui_pkg} = {{ path = "crates/ui" }}')
        workspace_deps.append('# Pin exact gpui crate or git rev verified for this project:')
        workspace_deps.append('# gpui = "0.2"')

    root_cargo = f"""[workspace]
resolver = "2"
members = [
{",\n".join(members)}
]

[workspace.package]
version = "0.1.0"
edition = "2024"
rust-version = "1.85"
license = "MIT"

[workspace.dependencies]
{chr(10).join(workspace_deps)}

{workspace_lints}

[profile.release]
opt-level = 3
lto = "fat"
codegen-units = 1
strip = true
panic = "abort"

[profile.bench]
inherits = "release"
debug = true
strip = false
"""
    _write(target / "Cargo.toml", root_cargo)
    _write(target / "clippy.toml", clippy_toml)

    # crates/domain (pure domain models & ports, 0 I/O deps)
    _write(
        target / "crates" / "domain" / "Cargo.toml",
        f"""[package]
name = "{domain_pkg}"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
license.workspace = true

[dependencies]
thiserror.workspace = true

[lints]
workspace = true
""",
    )
    _write(
        target / "crates" / "domain" / "src" / "lib.rs",
        """//! Pure domain models, port traits, and typed errors without I/O dependencies.

#![forbid(unsafe_code)]

use thiserror::Error;

/// Domain-level validation and invariant errors.
#[derive(Debug, Error, Clone, PartialEq, Eq)]
#[non_exhaustive]
pub enum DomainError {
    /// Input string was empty after trimming whitespace.
    #[error("input must not be empty")]
    EmptyInput,
}

/// Non-empty validated domain identifier.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct RecordId(String);

impl RecordId {
    /// Validates and constructs a [`RecordId`].
    ///
    /// # Errors
    ///
    /// Returns [`DomainError::EmptyInput`] when `raw` contains only whitespace.
    pub fn try_new(raw: impl Into<String>) -> Result<Self, DomainError> {
        let value = raw.into();
        if value.trim().is_empty() {
            return Err(DomainError::EmptyInput);
        }
        Ok(Self(value))
    }

    /// Returns the identifier slice.
    pub fn as_str(&self) -> &str {
        &self.0
    }
}

/// Port boundary implemented by infrastructure adapters in `core`.
pub trait ClockPort: Send + Sync {
    /// Returns deterministic monotonic nanoseconds from the runtime clock.
    fn now_nanos(&self) -> u64;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_blank_record_id() {
        assert_eq!(RecordId::try_new("   "), Err(DomainError::EmptyInput));
    }

    #[test]
    fn accepts_valid_record_id() {
        let id = RecordId::try_new("alpha").expect("non-empty identifier is valid");
        assert_eq!(id.as_str(), "alpha");
    }
}
""",
    )

    # crates/core (application core & adapters, zero UI deps)
    _write(
        target / "crates" / "core" / "Cargo.toml",
        f"""[package]
name = "{core_pkg}"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
license.workspace = true

[dependencies]
{domain_pkg}.workspace = true
thiserror.workspace = true
tracing.workspace = true

[lints]
workspace = true
""",
    )
    _write(
        target / "crates" / "core" / "src" / "lib.rs",
        f"""//! Core application logic and infrastructure adapters isolated from UI concerns.

#![forbid(unsafe_code)]

use {domain_ident}::{{ClockPort, DomainError, RecordId}};
use thiserror::Error;

/// Core execution failures.
#[derive(Debug, Error)]
#[non_exhaustive]
pub enum CoreError {{
    /// Propagated domain invariant failure.
    #[error("domain invariant failed: {{0}}")]
    Domain(#[from] DomainError),
}}

/// Deterministic fixed clock for reproducible tests and parity harnesses.
#[derive(Debug, Default, Clone, Copy)]
pub struct FixedClock(pub u64);

impl ClockPort for FixedClock {{
    fn now_nanos(&self) -> u64 {{
        self.0
    }}
}}

/// Processes an input identifier using the supplied clock port.
///
/// # Errors
///
/// Returns [`CoreError::Domain`] if `raw_id` fails domain validation.
pub fn stamp_record(raw_id: &str, clock: &dyn ClockPort) -> Result<(RecordId, u64), CoreError> {{
    let id = RecordId::try_new(raw_id)?;
    let ts = clock.now_nanos();
    tracing::debug!(id = id.as_str(), timestamp_nanos = ts, "stamped record");
    Ok((id, ts))
}}

#[cfg(test)]
mod tests {{
    use super::*;

    #[test]
    fn stamps_record_deterministically() {{
        let clock = FixedClock(42);
        let (id, ts) = stamp_record("item-1", &clock).expect("valid id stamps cleanly");
        assert_eq!(id.as_str(), "item-1");
        assert_eq!(ts, 42);
    }}
}}
""",
    )

    # crates/ui (ONLY when --gpui is explicitly requested)
    if with_gpui:
        _write(
            target / "crates" / "ui" / "Cargo.toml",
            f"""[package]
name = "{ui_pkg}"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
license.workspace = true

[dependencies]
{domain_pkg}.workspace = true
thiserror.workspace = true
tracing.workspace = true
# Add the verified `gpui` (and optional `gpui-component`) dependency from [workspace.dependencies]
# gpui.workspace = true

[lints]
workspace = true
""",
        )
        _write(
            target / "crates" / "ui" / "src" / "lib.rs",
            f"""//! Native GPUI presentation layer decoupled from core via typed commands and events.

#![forbid(unsafe_code)]

use {domain_ident}::RecordId;

/// Commands dispatched from GPUI `Entity` views toward `core` background workers.
#[derive(Debug, Clone, PartialEq, Eq)]
#[non_exhaustive]
pub enum UiCommand {{
    /// Request processing for a specific record identifier.
    SubmitRecord(RecordId),
    /// Request graceful background worker shutdown.
    Shutdown,
}}

/// Immutable snapshots pushed from `core` into GPUI view models.
#[derive(Debug, Clone, PartialEq, Eq)]
#[non_exhaustive]
pub enum UiEvent {{
    /// Acknowledges completion of a processed record.
    RecordProcessed {{
        /// Processed record ID.
        id: RecordId,
        /// Monotonic completion timestamp in nanoseconds.
        timestamp_nanos: u64,
    }},
}}
""",
        )

    # crates/app (composition root)
    app_ui_dep = f"{ui_pkg}.workspace = true\n" if with_gpui else ""
    app_ui_note = (
        f"use {ui_ident}::UiCommand;\n"
        if with_gpui
        else ""
    )
    app_ui_check = (
        '    let _ = std::any::type_name::<UiCommand>();\n'
        if with_gpui
        else ""
    )
    _write(
        target / "crates" / "app" / "Cargo.toml",
        f"""[package]
name = "{project_name}"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
license.workspace = true

[dependencies]
{domain_pkg}.workspace = true
{core_pkg}.workspace = true
{app_ui_dep}anyhow.workspace = true
tracing.workspace = true
tracing-subscriber.workspace = true

[lints]
workspace = true
""",
    )
    _write(
        target / "crates" / "app" / "src" / "main.rs",
        f"""//! Application composition root: logging setup, dependency wiring, and execution.

#![forbid(unsafe_code)]

use anyhow::Result;
use {core_ident}::{{FixedClock, stamp_record}};
{app_ui_note}use tracing_subscriber::EnvFilter;

fn main() -> Result<()> {{
    tracing_subscriber::fmt()
        .with_env_filter(EnvFilter::from_default_env())
        .init();

    let clock = FixedClock(1);
    let (id, ts) = stamp_record("bootstrap", &clock)?;
{app_ui_check}    tracing::info!(id = id.as_str(), timestamp_nanos = ts, "application initialized");
    Ok(())
}}
""",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a Clean/Hexagonal 100% Safe Rust workspace."
    )
    parser.add_argument("target", help="Output directory for the Cargo workspace")
    parser.add_argument("--name", default="rust-app", help="Workspace/app package name")
    parser.add_argument(
        "--gpui",
        action="store_true",
        help="Include crates/ui skeleton for native GPUI (opt-in only)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow scaffolding into a non-empty target directory",
    )
    args = parser.parse_args(argv)
    try:
        scaffold(Path(args.target), args.name, with_gpui=args.gpui, force=args.force)
    except (ValueError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    mode = "with GPUI (crates/ui)" if args.gpui else "headless (no GUI crates)"
    print(f"Scaffolded Clean/Hexagonal workspace `{args.name}` at {args.target} [{mode}].")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

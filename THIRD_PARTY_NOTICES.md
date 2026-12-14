# Third-Party Notices and Attribution

`luxury-rust` integrates and builds upon open-source Rust engineering skills and guidelines.
All original repository material is licensed under the [MIT License](LICENSE).

## Integrated Material

### BeautifulRust (`morganlinton/BeautifulRust`)
- **Repository:** https://github.com/morganlinton/BeautifulRust
- **License:** MIT License (Copyright (c) 2026 Morgan Linton)
- **Used in `luxury-rust`:**
  - `references/best-practices.md` (derived from `skills/rust-best-practices/SKILL.md`)
  - `references/porting-guide.md` (derived from `skills/rust-port/SKILL.md`)
  - `references/review-guide.md` (derived from `skills/rust-review/SKILL.md`)
  - `references/rust-api-guidelines.md`, `references/effective-rust.md`, `references/rust-design-patterns.md`, `references/microsoft-rust-guidelines.md`, `references/google-rust-style-guide.md`, `references/bevy.md`
  - `assets/lints/lints.toml` and `assets/lints/clippy.toml` (adapted from `lints/lints.toml` and `lints/clippy.toml` with `unsafe_code = "forbid"` enabled by default)

## Ecosystem Synergy

- **Google `migrate-to-rust`** (`google/skills`, Apache-2.0): https://github.com/google/skills/tree/main/skills/developers/migrate-to-rust — if installed on the host machine alongside `luxury-rust`, `luxury-rust` integrates its SoA/SIMD benchmarking staircase, A/B parity workflow, LLVM PGO pipeline, and telemetry hooks in autonomous Zero-Stop mode. No upstream Apache-2.0 files are redistributed inside this repository.

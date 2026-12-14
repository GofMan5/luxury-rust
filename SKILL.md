---
name: luxury-rust
description: >-
  Autonomous 100% Safe Rust engineering skill with two modes: (1) Full Zero-Stop Project
  Rewrite/Migration ("перепиши проект на rust", "rewrite/port/migrate to Rust") into a
  Clean/Hexagonal workspace with A/B parity and LLVM PGO, and (2) Direct Rust Craft,
  Optimization, Refactoring, and Code Review ("создай", "оптимизируй", "отрефактори",
  "проверь", "build/optimize/review Rust") using idiomatic best practices, SoA/SIMD tuning,
  and strict clippy lints. Conditionally wires native GPUI (crates/ui) ONLY when the user
  explicitly requests GPUI.
---

# Luxury Rust — Autonomous Safe Rust Pipeline & Craft Standard

Unified, self-contained Rust engineering system combining Clean/Hexagonal architecture,
battle-tested crate selection, zero-stop project migration, idiomatic Rust best practices,
prioritized code review, SoA/SIMD/PGO optimization, and conditional native GPUI.

## 0. Mode Router & Zero-Stop Contract

Work autonomously from start to finish. Do **not** pause to ask for plan approval, build/test
permission, or crate choices unless an irreversible external action or missing secret blocks progress.

Classify the request immediately into **Mode A** or **Mode B**:

| Mode | Trigger Examples | Scope & Output |
|---|---|---|
| **Mode A — Full Rewrite / Migration** | `"юзай luxury-rust и перепиши проект фулл на rust"`, `"перепиши на Rust"`, `"rewrite/port/migrate this repo to Rust"` | Full 4-stage pipeline (`AUDIT_AND_STACK.md`, `./rust-app` Clean/Hexagonal workspace, `MIGRATION_CHECKLIST.md`, self-healing loop, A/B parity, PGO/LTO, `PORTING.md`, `FINAL_REPORT.md`). |
| **Mode B — Craft / Optimize / Review** | `"юзай luxury-rust создай ..."`, `"оптимизируй ..."`, `"отрефактори ..."`, `"проверь/ревью ..."`, general Rust feature/debug tasks | Direct work inside the active crate/workspace — **skip** migration scaffolding (`./rust-app`, `AUDIT_AND_STACK.md`, `MIGRATION_CHECKLIST.md`, `PORTING.md`) unless creating a full new app. |

> **Ecosystem note:** If `migrate-to-rust` (`google/skills`) is installed alongside this skill,
> integrate its telemetry/infographic utilities while keeping Zero-Stop autonomous execution.
> Otherwise execute everything natively using `luxury-rust`'s self-contained references and tools.

## 1. Conditional GPUI Gate (All Modes)

- **GPUI explicitly requested** (`"с GPUI"`, `"на GPUI"`, `"GPUI"`, `"with GPUI"`):
  Create `crates/ui` (or UI module) using native **GPUI** (`gpui` + compatible `gpui-component`
  when helpful): reactive `Entity`, `Context<Self>`, `Window`, `cx.notify()`, Tailwind-like `div()`
  builders, virtualized `uniform_list`/`list` for large collections, and a typed command/event
  channel bridge to `crates/core`. Never block the UI thread with I/O or heavy CPU work.
- **GPUI NOT requested:**
  Strictly **forbid** `gpui` and all GUI crates (`egui`, `iced`, `tauri`, etc.). Deliver a clean
  high-performance CLI, service/daemon, engine, or library.

## 2. Core Engineering Laws (All Modes)

1. **Never reinvent the wheel:** Choose proven, fast ecosystem crates for networking, serialization,
   storage, parsing, crypto, compression, concurrency, and CLI; verify current versions via
   `cargo search` / crates.io (`references/architecture-and-crates.md`).
2. **100% Safe Rust:** Enforce `#![forbid(unsafe_code)]` / `unsafe_code = "forbid"` across workspace
   crates. Never wrap legacy C/C++ behind FFI when rewriting — port natively to pure Rust.
   (Only isolate `unsafe` in a dedicated `-sys` boundary if the user explicitly mandates FFI.)
3. **Zero-cost & idiomatic ownership:** Read `references/best-practices.md`. Take `&str`/`&[T]`/`impl AsRef<Path>`,
   not `&String`/`&Vec<T>`; never `.clone()` merely to satisfy the borrow checker; ban `bool`
   parameters in public signatures; use `thiserror` in libraries/`domain` and `anyhow` in `app`;
   push invariants into types (`Option`, enums, validated newtypes) so invalid states cannot compile.
4. **Zero stubs:** `todo!()`, `unimplemented!()`, empty handlers, commented-out features, and
   production mocks are strictly forbidden.
5. **Mandatory verification gate:** Before finishing any code change, run and pass with zero warnings:
   - `cargo fmt --check`
   - `cargo clippy --workspace --all-targets --all-features -- -D warnings`
   - `cargo test --workspace` (unit, integration, doc-tests, and `proptest` invariants)
   - Never hardcode `#![deny(warnings)]` in `.rs` files; enforce via `assets/lints/` + CI flags.

## 3. Mode A — Full Rewrite Pipeline (Zero-Stop)

Consult [references/porting-guide.md](references/porting-guide.md),
[references/architecture-and-crates.md](references/architecture-and-crates.md), and
[references/pgo-and-performance.md](references/pgo-and-performance.md).

### Stage 1: Full Audit, Baseline & Stack Selection
1. Scan the source codebase, build scripts, tests, and dependencies.
2. Capture baseline runtime metrics (latency/throughput, peak memory) and deterministic golden inputs/outputs.
3. Map every subsystem to vetted Rust crates (`cargo search`), avoiding C/FFI wrappers where pure Rust exists.
4. Write `AUDIT_AND_STACK.md` (architecture, dependency replacement table, crate justifications, parity plan) and advance immediately.

### Stage 2: Clean / Hexagonal Workspace (`./rust-app`)
1. Scaffold `./rust-app` (optionally with `scripts/scaffold_workspace.py [--gpui]`):
   - `crates/domain`: pure models, newtypes, port traits, `thiserror` errors — **zero I/O or UI deps**.
   - `crates/core`: business logic, SoA/SIMD algorithms, storage, network adapters, workers — **zero UI deps**.
   - `crates/ui` *(ONLY if GPUI was requested)*: native GPUI views communicating with `core` via typed commands/events.
   - `crates/app`: composition root (`tracing`, config, DI wiring, optional `mimalloc`, entrypoint).
2. Configure `[workspace.lints]` from [assets/lints/lints.toml](assets/lints/lints.toml), copy [assets/lints/clippy.toml](assets/lints/clippy.toml), and set the release profile:
   ```toml
   [profile.release]
   opt-level = 3
   lto = "fat"
   codegen-units = 1
   strip = true
   panic = "abort"
   ```
3. Write `MIGRATION_CHECKLIST.md` covering every module, test, and parity target, then start implementation immediately.

### Stage 3: Test-First Implementation & Self-Healing Loop
1. Work through `MIGRATION_CHECKLIST.md` item by item, checking off `[x]`.
2. Port original tests (or baseline characterization tests) first, keeping 1-to-1 traceability.
3. After **each** module, run `cargo fmt`, `cargo check --workspace`, `cargo test --workspace`, and `cargo clippy --workspace --all-targets -- -D warnings`. Fix every error or warning before advancing.
4. Apply SoA/SIMD & zero-copy optimizations on measured hot paths (`references/pgo-and-performance.md`).
5. Run A/B differential parity checks against the original across deterministic seeds (`N >= 5`), bisecting and fixing any discrepancy.

### Stage 4: Release Build, LLVM PGO & Final Report
1. Build `cargo build --release --workspace`. If `llvm-profdata` is available, run the 3-step PGO pipeline (`-Cprofile-generate` -> representative workload -> `llvm-profdata merge` -> `-Cprofile-use -Ctarget-cpu=native`); otherwise build with fat LTO and document the skipped PGO step honestly.
2. Measure before/after runtime and peak memory.
3. Write `PORTING.md` (API mapping, test mapping, deliberate differences, preserved quirks) and `FINAL_REPORT.md` (architecture, crate inventory, test/parity results, benchmarks, run instructions).

## 4. Mode B — Direct Craft, Optimization & Review

Select the matching track cleanly:

- **Create / Feature / Refactor (`создай`, `добавь`, `отрефактори`):**
  1. Follow [references/best-practices.md](references/best-practices.md) and the appropriate canonical digest in `references/`.
  2. Preserve Clean/Hexagonal boundaries; if creating a new multi-layer app, use `domain`/`core`/(conditional `ui`)/`app` via [references/architecture-and-crates.md](references/architecture-and-crates.md).
  3. Apply `assets/lints/` when setting up new crates (`unsafe_code = "forbid"`, `clippy::pedantic`, `unwrap_used = "warn"`).
  4. Verify with `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`, and `cargo test --workspace`.

- **Optimize (`оптимизируй`, `ускорь`):**
  1. Follow [references/pgo-and-performance.md](references/pgo-and-performance.md). Measure baseline first (`criterion`/`divan` or reproducible timed workload + RSS).
  2. Eliminate borrow-checker clones, heap allocations in loops, lock contention (`parking_lot`/`flume`), and non-vectorizable AoS layouts (refactor hot arrays to SoA + slice loops, `bytes`/`rkyv`, `mimalloc`).
  3. Re-benchmark and run `cargo test` + A/B output equivalence checks; report exact measured before/after numbers.

- **Review / Audit (`проверь`, `ревью`, `аудит`):**
  1. Follow [references/review-guide.md](references/review-guide.md). Do **not** rewrite code unless asked.
  2. Run `cargo fmt --check`, `cargo clippy --all-targets --all-features -- -W clippy::pedantic`, and `cargo test`.
  3. Report prioritized findings (**Must fix** -> **Should fix** -> **Consider** -> **What's already good**), citing `file:line`, named rule, concrete code fix, and offering `assets/lints/` if missing.

## 5. Bundled References & Tools

- **Core Guides:** [best-practices.md](references/best-practices.md), [architecture-and-crates.md](references/architecture-and-crates.md), [porting-guide.md](references/porting-guide.md), [review-guide.md](references/review-guide.md), [pgo-and-performance.md](references/pgo-and-performance.md)
- **Canonical Digests:** [rust-api-guidelines.md](references/rust-api-guidelines.md), [effective-rust.md](references/effective-rust.md), [rust-design-patterns.md](references/rust-design-patterns.md), [microsoft-rust-guidelines.md](references/microsoft-rust-guidelines.md), [google-rust-style-guide.md](references/google-rust-style-guide.md), [bevy.md](references/bevy.md)
- **Drop-In Lints:** [lints.toml](assets/lints/lints.toml), [clippy.toml](assets/lints/clippy.toml)
- **Scripts:** [scaffold_workspace.py](scripts/scaffold_workspace.py), [check_skill.py](scripts/check_skill.py)

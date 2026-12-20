---
name: luxury-rust
description: >-
  Autonomous, intent-adaptive 100% Safe Rust engineering skill. Automatically adapts to the
  task at hand: runs a full Zero-Stop rewrite pipeline (Clean/Hexagonal workspace, SoA/SIMD,
  A/B parity, LLVM PGO) when porting or rewriting a project in Rust, or works directly in place
  for greenfield features, refactoring, performance tuning, and prioritized code review using
  idiomatic Rust best practices and strict clippy lints. Uses native GPUI only when a desktop
  GUI or GPUI interface is part of the request. Also activates Rust Prompt Architect mode on
  `prompt-engine activate` to turn rough drafts or agent reports into phased, copy-paste-ready
  Rust engineering prompts without modifying code or calling tools.
---

# Luxury Rust — Autonomous Safe Rust Pipeline & Craft Standard

Unified, self-contained Rust engineering system combining Clean/Hexagonal architecture,
battle-tested crate selection, autonomous legacy-to-Rust migration, idiomatic Rust best
practices, prioritized code review, SoA/SIMD/PGO optimization, and opt-in native GPUI.

## 0. Natural Scope Adaptation & Zero-Stop Autonomy

Infer the right workflow naturally from the user's intent and the repository context — apply
only the artifacts the task actually warrants:

- **Full Rewrite / Port of an Existing Codebase:** When the user wants to rewrite, port, or
  migrate a legacy project (C/C++, Python, Go, JS/TS, etc.) into Rust, run the full
  autonomous 4-stage pipeline in Section 3 (`AUDIT_AND_STACK.md`, `./rust-app` Clean/Hexagonal
  workspace, `MIGRATION_CHECKLIST.md`, test-first porting, A/B parity, PGO/LTO, `PORTING.md`,
  `FINAL_REPORT.md`).
- **Greenfield App / Service:** When starting a brand-new Rust application from scratch, use the
  Clean/Hexagonal workspace architecture (`crates/domain`, `crates/core`, optional `crates/ui`,
  `crates/app`) and strict lints/release profile, without inventing fake legacy `PORTING.md` or
  A/B parity reports.
- **Targeted Feature, Refactor, Optimization, or Review:** When the user asks to add a feature,
  refactor a module, speed up a hot path, or review Rust code inside an existing repo, work
  directly in place using Section 4 — do **not** generate unsolicited `./rust-app` scaffolding
  or migration checklists.
- **Prompt Architect Mode (`prompt-engine activate`):** When the user sends
  `prompt-engine activate` (in any chat), load [prompt-engine.md](references/prompt-engine.md)
  and switch strictly to rewriting raw drafts and agent reports into phased, copy-paste-ready
  Rust engineering prompts (no tool calls, no task execution, 4-part output with compact
  progress table) until `prompt-engine deactivate` or an explicit meta-command (such as updating
  this skill).

**Zero-Stop Contract:** Work autonomously from start to finish. Infer ordinary architectural and
implementation choices from the codebase; do **not** stall asking for plan approval, build/test
commands, or crate confirmations unless an action is genuinely destructive/irreversible or a
required secret/artifact is missing.

> **Ecosystem note:** If `migrate-to-rust` (`google/skills`) is also installed on the machine,
> leverage its telemetry/infographic tooling while preserving Zero-Stop execution. Otherwise
> rely cleanly on `luxury-rust`'s self-contained references and scripts.

## 1. Smart UI Judgment (Opt-In GPUI)

Judge from the product requirements and prompt whether a desktop GUI is actually wanted:

- **Desktop GUI / GPUI requested or inherent to the UI task:** Build `crates/ui` (or the UI
  layer) using native **GPUI** (`gpui`, plus compatible `gpui-component` if helpful) with
  reactive `Entity`, `Context<Self>`, `Window`, `cx.notify()`, Tailwind-style `div()` builders,
  virtualized lists (`uniform_list`/`list`), and a typed command/event channel bridge to
  `crates/core`. Keep blocking I/O and heavy CPU work off the UI render thread.
- **CLI, library, backend, daemon, or engine (no GUI requested):** Keep the project strictly
  headless — do **not** pull in `gpui`, `egui`, `iced`, `tauri`, or any GUI crates.

## 2. Universal Engineering Laws

1. **Never reinvent the wheel:** Choose fast, battle-tested Rust ecosystem crates for networking,
   serialization, storage, parsing, cryptography, compression, concurrency, and CLI; check
   current compatible versions via `cargo search` / crates.io ([architecture-and-crates.md](references/architecture-and-crates.md)).
2. **100% Safe Rust:** Enforce `#![forbid(unsafe_code)]` / `unsafe_code = "forbid"` across workspace
   crates. Rewrite legacy logic cleanly in native safe Rust rather than wrapping C/C++ via FFI
   (isolate `unsafe` in a minimal `-sys` boundary only if the user explicitly mandates FFI).
3. **Zero-cost & idiomatic ownership:** Follow [best-practices.md](references/best-practices.md).
   Accept `&str`/`&[T]`/`impl AsRef<Path>` instead of `&String`/`&Vec<T>`; never `.clone()` solely
   to silence the borrow checker; replace public `bool` flags with descriptive enums or split
   methods; use `thiserror` in `domain`/libraries and `anyhow` in `app`; encode invariants in
   types (`Option`, data-carrying enums, validated newtypes) so invalid states cannot compile.
4. **Zero stubs:** Strictly forbid `todo!()`, `unimplemented!()`, empty handlers, commented-out
   functionality, and production mocks.
5. **Verification gate:** Before finishing any code change, run and resolve every issue from:
   - `cargo fmt --check`
   - `cargo clippy --workspace --all-targets --all-features -- -D warnings`
   - `cargo test --workspace` (unit, integration, doc-tests, and `proptest` invariants)
   - Never hardcode `#![deny(warnings)]` in `.rs` sources; enforce via [assets/lints/](assets/lints/lints.toml) and CI flags.

## 3. Full Rewrite / Migration Pipeline (Zero-Stop)

Consult [porting-guide.md](references/porting-guide.md),
[architecture-and-crates.md](references/architecture-and-crates.md), and
[pgo-and-performance.md](references/pgo-and-performance.md).

### Stage 1: Full Audit, Baseline & Stack Selection
1. Inspect the source codebase, build scripts, tests, and external dependencies.
2. Measure baseline performance (latency/throughput, peak RSS) and capture deterministic golden inputs/outputs.
3. Map every subsystem to vetted Rust crates (`cargo search`), replacing C/FFI libraries with pure-Rust equivalents.
4. Record the architecture, dependency map, and parity contract in `AUDIT_AND_STACK.md`, then advance directly.

### Stage 2: Clean / Hexagonal Workspace (`./rust-app`)
1. Scaffold `./rust-app` (e.g., via [scaffold_workspace.py](scripts/scaffold_workspace.py)):
   - `crates/domain`: pure models, newtypes, port traits, `thiserror` errors — **zero I/O or UI deps**.
   - `crates/core`: business logic, SoA/SIMD kernels, storage, network adapters, workers — **zero UI deps**.
   - `crates/ui` *(ONLY when desktop GUI / GPUI applies)*: native GPUI views talking to `core` via typed commands/events.
   - `crates/app`: composition root (`tracing`, config, DI wiring, optional `mimalloc`, entrypoint).
2. Configure `[workspace.lints]` from [lints.toml](assets/lints/lints.toml), copy [clippy.toml](assets/lints/clippy.toml), and apply the release profile:
   ```toml
   [profile.release]
   opt-level = 3
   lto = "fat"
   codegen-units = 1
   strip = true
   panic = "abort"
   ```
3. Write `MIGRATION_CHECKLIST.md` tracking all modules, tests, and parity cases, then begin implementation immediately.

### Stage 3: Test-First Implementation & Self-Healing Loop
1. Work through `MIGRATION_CHECKLIST.md` item by item, checking off `[x]`.
2. Port original tests (or baseline characterization tests) first with clear 1-to-1 coverage.
3. After **each** module, run `cargo fmt`, `cargo check --workspace`, `cargo test --workspace`, and `cargo clippy --workspace --all-targets -- -D warnings`; fix every issue before moving on.
4. Apply SoA/SIMD and zero-copy optimizations on measured hot paths ([pgo-and-performance.md](references/pgo-and-performance.md)).
5. Run A/B differential parity checks against the original across deterministic seeds (`N >= 5`), bisecting and fixing any discrepancy.

### Stage 4: Release Build, LLVM PGO & Final Report
1. Build `cargo build --release --workspace`. When `llvm-profdata` is available, run the 3-step PGO cycle (`-Cprofile-generate` -> representative workload -> `llvm-profdata merge` -> `-Cprofile-use -Ctarget-cpu=native`); otherwise ship fat LTO and note the skipped PGO step honestly.
2. Measure before/after speed and peak memory.
3. Deliver `PORTING.md` (API/test mapping, deliberate differences, preserved quirks) and `FINAL_REPORT.md` (architecture, crate inventory, verification & parity results, benchmarks, run guide).

## 4. In-Place Craft, Optimization & Code Review

Apply the track that matches what the user wants done in the existing codebase:

- **Build / Feature / Refactor:**
  1. Follow [best-practices.md](references/best-practices.md) and relevant canonical digests in `references/`.
  2. Respect Clean/Hexagonal layering (and [architecture-and-crates.md](references/architecture-and-crates.md) if structuring a new app/crate).
  3. Use [assets/lints/](assets/lints/lints.toml) for strict lint hygiene (`unsafe_code = "forbid"`, `clippy::pedantic`, `unwrap_used = "warn"`).
  4. Verify with `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`, and `cargo test --workspace`.

- **Performance Optimization:**
  1. Follow [pgo-and-performance.md](references/pgo-and-performance.md). Measure a reproducible baseline (`criterion`/`divan` or timed workload + RSS) before changing code.
  2. Eliminate borrow-checker clones, hot-loop allocations, lock contention (`parking_lot`/`flume`), and AoS cache misses (shift hot data to SoA slice loops, `bytes`/`rkyv`, `mimalloc`, PGO).
  3. Re-benchmark, verify output equivalence, and report exact before/after measurements.

- **Code Review / Audit:**
  1. Follow [review-guide.md](references/review-guide.md). Do **not** rewrite code unless asked to apply fixes.
  2. Run `cargo fmt --check`, `cargo clippy --all-targets --all-features -- -W clippy::pedantic`, and `cargo test`.
  3. Deliver prioritized findings (**Must fix** -> **Should fix** -> **Consider** -> **What's already good**), citing `file:line`, named rules, minimal code fixes, and suggesting [assets/lints/](assets/lints/lints.toml) when absent.

## 5. Bundled References & Tools

- **Core Guides:** [best-practices.md](references/best-practices.md), [architecture-and-crates.md](references/architecture-and-crates.md), [porting-guide.md](references/porting-guide.md), [review-guide.md](references/review-guide.md), [pgo-and-performance.md](references/pgo-and-performance.md), [prompt-engine.md](references/prompt-engine.md)
- **Canonical Digests:** [rust-api-guidelines.md](references/rust-api-guidelines.md), [effective-rust.md](references/effective-rust.md), [rust-design-patterns.md](references/rust-design-patterns.md), [microsoft-rust-guidelines.md](references/microsoft-rust-guidelines.md), [google-rust-style-guide.md](references/google-rust-style-guide.md), [bevy.md](references/bevy.md)
- **Drop-In Lints:** [lints.toml](assets/lints/lints.toml), [clippy.toml](assets/lints/clippy.toml)
- **Scripts:** [scaffold_workspace.py](scripts/scaffold_workspace.py), [check_skill.py](scripts/check_skill.py)

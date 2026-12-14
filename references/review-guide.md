# Rust Code Review & Audit Playbook

Integrates `rust-review` prioritized inspection rules with Luxury Rust safety, architecture, and lint enforcement.

> **Scope Discipline:** When the user asks for a review/audit, inspect and report findings with concrete
> minimal diffs. Do **not** rewrite the entire codebase unless the user asks you to apply the fixes.

## 1. Determine Review Context

1. **Scope:** Read the exact target — file, module, crate, workspace, or `git diff`. For a diff, inspect changed lines and every invariant or caller they touch.
2. **Library vs. Application:** Check for `lib.rs`, `pub` exports consumed across crates, or published `Cargo.toml`:
   - **Library / `crates/domain`:** enforce strict API design rules (typed `thiserror`, `&str`/`&[T]`, `#[non_exhaustive]`, `Debug` on all public types, docs with `# Errors` / `# Panics`).
   - **Application / `crates/app`:** favor simplicity and directness (concrete types, `anyhow::Context`, no speculative generics).
3. **Edition, MSRV & Safety Mode:** Read `Cargo.toml` (`edition`, `rust-version`, `[lints]` / `[workspace.lints]`). Verify `#![forbid(unsafe_code)]` / `unsafe_code = "forbid"` compliance.
4. **Framework Digests:** If the target uses `bevy` / `bevy_ecs`, consult [bevy.md](bevy.md) first so idiomatic ECS patterns (by-value system params, `bevy::prelude::*`, plain-data components) are not misflagged.

## 2. Run Automated Checks First

When a Rust toolchain is available, execute from the workspace root before reading line by line:

```bash
cargo fmt --check
cargo clippy --workspace --all-targets --all-features -- -W clippy::pedantic
cargo test --workspace
```

Summarize repeated mechanical warnings into grouped findings instead of pasting raw terminal spam. If Cargo cannot run in the environment, state that explicitly and perform static inspection.

## 3. Priority Checklist

Inspect in strict impact order — bugs and soundness first, style last:

### 1. Correctness & Soundness (`Must fix`)
- Unauthorized `unsafe` blocks in a safe codebase, or `unsafe` without `// SAFETY:` comments / `# Safety` docs, `transmute` across enums or lifetimes, or `unsafe impl Send`/`Sync` masking race hazards.
- Reachable panics on untrusted or boundary inputs: `.unwrap()`, `.expect()`, raw slice indexing `s[i]`, wrapping `as` casts, integer overflow in release/debug, or `todo!()` / `unimplemented!()`.
- Broken std trait contracts: hand-written `Ord` paired with derived `PartialEq`, or `Hash` disagreeing with `Eq` (corrupts `HashMap`, `BTreeMap`, `sort`, `dedup`).
- Concurrency & lock hazards: `MutexGuard` held across `.await` or returned publicly, user closures called under a lock, `.into_inner()` recovering poisoned locks, non-`Send` futures across await points.
- Destructors (`Drop`) that panic, block on I/O, or silently swallow required teardown failures.
- Stubs or mocked logic shipped in non-test production paths.

### 2. Error Handling (`Must fix` / `Should fix`)
- Libraries exposing `()`, `String`, `Box<dyn Error>`, or `anyhow::Error`, or error enums missing `Display` / `std::error::Error`.
- Lossy `map_err(|_| ...)` erasing `source()` chains or missing failing paths/inputs/values.
- Using panics or `catch_unwind` for control flow (broken under `panic = "abort"`).

### 3. API Design & Architecture (`Must fix` for libraries / `Should fix`)
- Layer violations: `crates/domain` depending on I/O, DB, HTTP, or UI crates; `crates/core` coupled to GPUI or UI types.
- Borrowed wrapper params (`&String`, `&Vec<T>`, `&Box<T>`) instead of `&str`, `&[T]`, `&T`.
- `bool` parameters in public signatures instead of descriptive enums or split methods.
- Taking ownership and `.clone()`-ing needlessly, or `Rc`/`RefCell`/`Arc` leaking into public signatures.
- Missing standard traits (`Debug`, `Display`, `Default` alongside `new()`, `FromStr` instead of `from_str`), `get_` prefixes on getters, `Manager`/`Helper`/`Util` names.
- Missing `#[non_exhaustive]` on public library enums or unsealed internal traits.

### 4. Performance, Idioms & Clarity (`Should fix` / `Consider`)
- Hot-loop heap allocations, `.clone()` solely to appease the borrow checker, `+` string concatenation instead of `format!`/`write!`.
- Nondeterministic `HashMap` iteration leaking into serialized output or tests.
- Check-then-unwrap (`if x.is_some() { x.unwrap() }`), `#![deny(warnings)]` hardcoded in source, unexplained `#[allow(...)]` (prefer `#[expect(..., reason = "...")]`), wildcard imports outside tests/preludes.
- Reinventing heavy wheels poorly (hand-rolled JSON/HTTP/crypto/locks instead of `serde`/`simd-json`, `reqwest`/`hyper`, `ring`/`rustls`, `parking_lot`).

### 5. Documentation & Tests (`Should fix` / `Consider`)
- Missing `//!` crate/module summaries, missing `///` or `# Errors` / `# Panics` on public library items.
- Doc examples using `unwrap()` instead of `?`.
- Missing unit, edge-case, or `proptest` invariants; tests mirroring implementation constants instead of behavior.

## 4. Structured Review Report Format

```markdown
# Rust Review: <target>

<1 paragraph: library vs. application classification, overall verdict, single highest-impact fix,
and exact verification commands run + outcomes.>

## Must fix
### 1. <Short title> (`path/to/file.rs:42`)
**Rule:** <rule name + source, e.g. `Errors implement std::error::Error (C-GOOD-ERR, Rust API Guidelines)`>
**Problem:** <1-2 sentences explaining the failure mode or breaking-API impact>
**Fix:**
```rust
// minimal targeted patch
```

## Should fix
### 2. ...

## Consider
### 3. ...

## What's already good
- <2-4 concrete strengths observed in the code>
```

Rules for every finding:
- Cite `file:line` (or `whole crate` for workspace-wide issues) and name the governing rule (`C-GETTER`, `M-PANIC-ON-BUG`, `clippy::unwrap_used`, `Effective Rust`, `Google Rust Style Guide`).
- Group repeated instances into one finding listing line numbers.
- Respect documented intentional quirks under **Consider** rather than **Must fix**.
- Always include **What's already good**.
- If the workspace lacks strict lints, recommend copying [assets/lints/lints.toml](../assets/lints/lints.toml) and [assets/lints/clippy.toml](../assets/lints/clippy.toml) into `Cargo.toml` (`[workspace.lints]`) and cite 2–3 concrete findings they catch automatically.

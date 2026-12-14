# Behavioral Porting & Parity Guide

Integrates `rust-port` behavioral equivalence rules with Luxury Rust's native rewrite & A/B parity pipeline.

> **Goal:** Deliver the Rust a senior Rust engineer would write to solve the same problem —
> with **100% behavioral parity**, `#![forbid(unsafe_code)]`, zero C/C++ FFI shims, and zero stubs.

## 1. Understand Observable Behavior Before Writing Code

1. **Read the entire target:** source files, build manifests, tests, call sites, and configs.
2. **Capture the behavioral contract:**
   - Every public command, function, protocol message, input format, output format, and failure mode.
   - Edge cases where ports silently diverge: result ordering, tie-breaking, empty inputs, whitespace/`\r\n`/Unicode handling, integer overflow/wrap rules, floating-point tolerances, and sentinel values.
3. **Separate essential behavior from language accidents:**
   - Manual memory management (`malloc`/`free`, `new`/`delete`), out-parameters, `NULL` pointers, global mutable state, fixed-size scratch buffers, class hierarchies used only as namespaces, and `isinstance` checks are incidental — do **not** transliterate them.
4. **Preserve intentional quirks and flag ambiguities:** if the original has an odd quirk that existing callers rely on, preserve it and document it in `PORTING.md` (only fix actual memory bugs or explicitly broken invariants, noting the change clearly).

## 2. Port Tests First

Translate existing tests into Rust unit/integration/property tests before implementing modules:
- Map each original test name 1-to-1 to a Rust test so coverage is auditable.
- If the original lacks tests, write characterization tests from the baseline binary/runtime before porting.
- Isolate PRNG/time/I/O behind `crates/domain` port traits (`Clock`, `RngSource`, `Storage`) so deterministic A/B parity tests can feed identical seeds into original and Rust builds.

## 3. Language-to-Rust Idiom Mapping

### From C and C++

| Original Construct | Native Safe Rust Replacement |
|---|---|
| `malloc`/`free`, `new`/`delete`, manual RAII | Owned values (`String`, `Vec`, `Box`, `Arc`), deterministic `Drop` |
| `NULL` / `nullptr` | `Option<T>` |
| Error codes (`-1`, `ERR_*`), `errno` | `Result<T, E>` with `thiserror` enum (`Display + Error + Send + Sync`) |
| Out-parameters (`int *out_len`) | Return struct or tuple (caller-owned buffer `&mut Vec<u8>` only on hot I/O) |
| Bitmask flags (`FLAG_A \| FLAG_B`) | `Options` struct with `Default` or `bitflags` crate (never raw `u32`) |
| `char*` + len, `strcmp`, `strcasecmp` | `&str`/`String`, `==`, `eq_ignore_ascii_case` |
| Raw pointer + count / pointer arithmetic | Slices (`&[T]`, `&mut [T]`), iterators, safe checked indexing |
| Fixed-size char buffers & truncation | Growable `String`/`Vec` (keep explicit limit only if part of spec) |
| `#define` constants & C macros | Typed `const`, `enum`, generic functions, or minimal `macro_rules!` |
| Global / static mutable state | Owned context structs passed explicitly (`crates/core`) |
| `strtol`, `atoi`, `sscanf` | `str::parse::<T>()` or `nom`/`winnow` mapped to domain error enum |
| C/C++ third-party libraries | Native Pure-Rust crates (`rustls`, `flate2`/`zstd`, `simd-json`, `redb`, `reqwest`, `quinn`) — **NO FFI wrappers** |

### From Python

| Original Construct | Native Safe Rust Replacement |
|---|---|
| Exception hierarchy | Domain `thiserror` enum with contextual fields |
| `None` | `Option<T>` |
| Closed string sets (`kind in ("a", "b")`) | Typed `enum` with `FromStr`, `Display`, `serde` |
| Dicts / dataclasses | Named structs with strong domain newtypes |
| Insertion-ordered `dict` iteration | `Vec` or `indexmap::IndexMap` when order is observable (`HashMap` is randomized!) |
| Duck typing, `isinstance` | Traits (`crates/domain`) or closed data-carrying enums |
| Unbounded `int` | Explicit sized integer (`u64`, `i64`, `u128`) with `checked_*` arithmetic |
| `sorted(..., key=...)` | `.sort_by_key(...)` / `.sort_by(...)` (stable sort) |
| `splitlines()`, `strip()`, `isalnum()` | `.lines()`, `.trim()`, `char::is_alphanumeric` (verify `\r\n` & Unicode edge cases) |

### From Go, JavaScript, and TypeScript

- **Go:** `(T, error)` -> `Result<T, E>`; `nil` -> `Option<T>`; implicit interfaces -> explicit `crates/domain` traits; goroutines + channels -> `tokio` tasks / `rayon` + `flume` / `tokio::sync::mpsc`.
- **JS/TS:** `null` & `undefined` -> `Option<T>` (or tri-state enum if `null` vs `undefined` differs); thrown exceptions -> `Result<T, E>`; plain objects -> typed structs; `number` -> deliberate `i64`/`u64`/`f64` (or `rust_decimal` for money); JSON -> `serde` + `simd-json`/`sonic-rs`.

## 4. Keep the Port Proportionate & Clean

- **Don't reimplement the source language's stdlib runtime:** use Rust's `str::lines`, `str::trim`, `str::parse`, `PathBuf`, `Duration`. List subtle exotic divergences (e.g. non-ASCII whitespace, `OOM` elimination) in `PORTING.md`.
- **Don't bloat public APIs unnecessarily:** expose what callers need plus standard Rust traits (`Debug`, `Clone`, `PartialEq`, `Eq`, `Display`, `Error`, `Default`, `FromStr`).
- **Keep files focused (`<= 400` LOC target, `600` LOC ceiling):** split monolithic legacy files into clean single-responsibility domain/core modules.

## 5. Differential A/B Parity Verification

Run the original program and the compiled Rust binary side by side over deterministic seeds / golden inputs:
- Compare structured outputs, exit codes, and serialized artifacts.
- For numeric simulations or floating-point pipelines, assert within a documented tolerance (`max_abs_error` / ULP bound) and bisect any FMA/PRNG divergence to root cause.
- Never silently swallow mismatches; fix the logic or document an intentional specification difference in `PORTING.md`.

## 6. Required `PORTING.md` Template

Every full rewrite delivers a concise `PORTING.md` alongside `FINAL_REPORT.md`:

```markdown
# Porting Notes

## API & Module Mapping
| Original Symbol / File | Rust Crate & Symbol | Notes |
|---|---|---|

## Test Mapping
| Original Test / Case | Rust Test (`crate::tests::...`) | Status |
|---|---|---|

## Deliberate Differences
- (e.g. fixed-buffer truncation replaced by bounded validation error)

## Preserved Quirks
- (e.g. legacy tie-breaking rule kept for exact parity)

## Verification & Parity Commands
- `cargo fmt --check` -> PASS
- `cargo test --workspace` -> PASS (N passed)
- `cargo clippy --workspace --all-targets -- -D warnings` -> PASS
- Differential A/B parity across N seeds -> max abs error = ...
```

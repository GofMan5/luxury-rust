# Clean / Hexagonal Architecture, Curated Crates & Conditional GPUI

Reference blueprint for workspace layout, dependency selection, Cargo profile settings, and native GPUI interfaces.

## 1. Clean / Hexagonal Cargo Workspace (`./rust-app`)

Use `scripts/scaffold_workspace.py` or build this exact flat workspace layout:

```text
rust-app/
├── Cargo.toml                 # [workspace], [workspace.dependencies], [workspace.lints], [profile.release]
├── clippy.toml                # max-fn-params-bools = 0, test allowances
├── crates/
│   ├── domain/                # Pure domain models, value newtypes, port traits, thiserror domain errors (0 I/O deps)
│   ├── core/                  # Business logic, algorithms, SoA/SIMD engines, networking, DB adapters, workers
│   ├── ui/                    # ONLY if GPUI was explicitly requested by the user! Native GPUI views & components
│   └── app/                   # Composition root: CLI/args, config, tracing init, DI wiring, startup/shutdown
└── tests/                     # End-to-end workspace integration & parity harnesses
```

### Dependency Direction Rules (Strict Invariant)
1. `domain` depends ONLY on zero-I/O pure utilities (`thiserror`, `bitflags`, optional `serde` behind a feature). Never `tokio`, `reqwest`, `sqlx`, `std::fs`, or `gpui`.
2. `core` depends on `domain` and implements `domain` port traits (`Repository`, `Transport`, `Clock`, `RngSource`). Zero UI dependencies (`gpui` NEVER appears in `core`).
3. `ui` *(ONLY when GPUI is explicitly requested)* depends on `domain` (and typed command/event handles to `core`), never directly touching DB connections, sockets, or raw filesystem state.
4. `app` depends on `domain`, `core`, and (if enabled) `ui`, constructs concrete adapters, configures `tracing`, sets optional `#[global_allocator]` (`mimalloc`), and runs the application.

### Standard Root `Cargo.toml` Release & Lint Profile

```toml
[workspace.package]
edition = "2024"
rust-version = "1.85"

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
```

Wire `[workspace.lints]` from [assets/lints/lints.toml](../assets/lints/lints.toml) and add `[lints] workspace = true` in every crate's `Cargo.toml`.

## 2. Curated Crate Matrix (Never Reinvent the Wheel)

Always verify current versions and compatibility via `cargo search <crate>` or crates.io before adding a dependency. Prefer minimal feature sets (`default-features = false` + explicit features) to keep compile times fast and attack surface small.

| Subsystem | Recommended Production Standard | Notes |
|---|---|---|
| Async runtime | `tokio` (`rt-multi-thread`, `macros`, `net`, `signal`) or `smol` | Use `tokio` for server/ecosystem compatibility; `smol` for minimal footprint |
| Data parallelism | `rayon` | Work-stealing parallel iterators for CPU-bound batch work |
| Sync & channels | `parking_lot`, `flume`, `crossbeam-channel`, `tokio::sync` | `parking_lot` avoids std lock poisoning; `flume` bridges sync <-> async |
| Error handling | `thiserror` (`domain`/`core`/libs), `anyhow` or `eyre` (`app`) | Typed enums in libraries, contextual chains in binaries |
| Logging & telemetry | `tracing`, `tracing-subscriber` (`env-filter`, `fmt`, `json`) | Structured spans & events; avoid `println!` in libraries |
| CLI & config | `clap` (derive), `figment` or `toml` + `serde` | Strong typed flags and layered configuration |
| Serialization | `serde`, `serde_json` / `simd-json` / `sonic-rs`, `rkyv`, `prost`, `bincode` | `rkyv` for zero-copy IPC/snapshots; `sonic-rs`/`simd-json` for high-throughput JSON |
| HTTP & QUIC/networking | `reqwest` (`rustls-tls`), `hyper`, `axum`, `tower`, `quinn` | Pure-Rust TLS via `rustls` (no OpenSSL build headaches!) |
| Storage & databases | `redb`, `rusqlite` (`bundled` if needed), `sqlx`, `fjall` | `redb` for pure-Rust embedded ACID KV; `sqlx` for async SQL with compile-time checks |
| Cryptography & hashing | `ring` / `aws-lc-rs`, `rustls`, `blake3`, `sha2`, `argon2`, `chacha20poly1305` | Never roll custom crypto; prefer audited pure-Rust/Ring primitives |
| Compression & archives | `zstd`, `flate2` (`zlib-rs`), `lz4_flex`, `tar`, `zip` | Prefer pure-Rust backends (`zlib-rs`, `lz4_flex`) to avoid C deps |
| Memory & collections | `bytes`, `smallvec`, `compact_str`, `indexmap`, `foldhash` / `rustc-hash`, `mimalloc` | `bytes` for zero-copy network buffers; `IndexMap` when order matters |
| Parsing & regex | `winnow` / `nom`, `regex`, `memchr`, `aho-corasick` | `memchr` / `aho-corasick` for SIMD-accelerated byte scanning |
| Testing & benchmarking | `proptest`, `rstest`, `insta`, `criterion` / `divan`, `cargo-fuzz` | Deterministic seeded property tests + statistical benchmarks |

## 3. Conditional GPUI Architecture (`crates/ui`)

### UI Scope Judgment
- **ONLY** create `crates/ui` and add `gpui` when the user wants a desktop GUI / GPUI interface (or the target application is inherently a GPUI desktop app).
- **NEVER** pull `gpui`, `gpui-component`, `egui`, `iced`, `tauri`, or any windowing crate into headless CLIs, libraries, servers, daemons, or engines.

### GPUI Engineering Blueprint (When Applicable)
1. **Verify exact `gpui` version / git rev first:** GPUI evolves rapidly (Zed `gpui` crate vs `gpui-component` / `gpui-ce`). Check crates.io or the target workspace's existing `Cargo.lock` / Zed tag before pinning so `gpui` and `gpui-component` match cleanly.
2. **Reactive State & Ownership:**
   - Model views as `Entity<AppState>` / `Entity<View>` structs implementing `Render`.
   - Use `cx: &mut Context<Self>` and `window: &mut Window` cleanly; propagate state updates via `cx.notify()` and typed `EventEmitter` subscriptions rather than shared `Arc<Mutex<UI>>` spaghetti.
3. **Decoupled Core Bridge:**
   - `crates/ui` sends immutable `Command` enums over a bounded `flume` / `async_channel` channel to `crates/core` workers running on background executors (`cx.background_executor()` or `tokio`).
   - `crates/core` emits `CoreEvent` / snapshot updates back to GPUI (`cx.spawn(...)` polling the event receiver and updating `Entity` models on the foreground UI thread).
4. **Layout, Styling & Performance:**
   - Build responsive UI via GPUI's Tailwind-inspired `div()` builder (`flex()`, `flex_col()`, `gap_2()`, `p_4()`, `rounded_md()`, `bg(...)`, `hover(...)`).
   - Centralize theme tokens (`ThemePalette`) instead of scattering raw hex colors across render methods.
   - Always virtualize large tables, logs, or feeds (`uniform_list` for fixed-height rows or `list` for variable-height rows) — never instantiate thousands of naive `div()` children per frame.
   - Keep `crates/ui` safe (`#![forbid(unsafe_code)]`) and responsive (zero blocking I/O or heavy CPU loops on the UI render thread).

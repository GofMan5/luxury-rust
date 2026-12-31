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

### GPUI CE field checks (0.3.0)

Recheck these behaviors against the pinned version. For parity work, reproduce the interaction that opens the surface, not just the final view state.

- **Non-modal overlays.** Share one predicate for whether a HUD permits underlying input, popup construction, animation, and dismissal. A tinted trigger can look active while the popup is absent. Test with a side inspector and HUD together; Escape should dismiss the innermost transient layer first. Keep real modals blocking.
- **Hover vs. click.** Track the current trigger or panel, not just a boolean. Ignore an old target's late leave event. Store the delayed hide or hold as an owned `Task<()>`; cancel by dropping it on re-entry, release outside, or owner change. When a timer fires, recheck the active owner. With a press-drag chooser, handle mouse-up over the destination and suppress the source click. Shield the list so it cannot scroll out from under the chooser. Keep keyboard activation separate.
- **Layout and scale.** Percent heights need a bounded parent, including inside animation wrappers. Clamp the card against the actual viewport, reserve fixed controls with `flex_none()`, and give the scrolling body `min_h_0()`. Use a stable ID for scroll state. Give virtual rows `w_full()` and long text `min_w_0()`; put `truncate()` on a bounded block, not a no-wrap flex row. If `line_clamp(2)` loses centering on wrapped lines, try two explicit line heights with `max_h(...)` and `overflow_hidden()`. Check long translations and the last reachable action at 125% and 150%, including shared badges and close icons.
- **Color and resources.** Separate the translucent window backdrop, opaque popup surface, selection fill, and subtle accent wash. Check initial theme construction, runtime theme switching, and accent reset on both light and dark backgrounds. Inspect mask padding and luminance before sizing icons. For large WebP atlases, prewarm the first visible sheets off-thread, convert RGBA to BGRA once for `RenderImage`, share the result, and notify the view when ready. Avoid decoding the same bytes again through a fallback source. Compare cold Debug rendering of large SVGs against existing size-appropriate raster assets.
- **Verification.** In `TestApp`, advance the virtual clock on both sides of each delay and draw after transitions. With `test-support`, `Window::painted_quads()` exposes the last scene. Compare `quad.background == Background::from(rgb(...))` and `quad.bounds.size == size(px(w), px(h)).scale(window.scale_factor())` for logical dimensions that already include app zoom. Then click inside the measured row and verify its effect. This tests geometry and paint commands, not GPU rasterization. Reject flat captures of hidden windows; verify cold-start sprites, glyph fallback, native chrome and backdrop compositing separately on a live renderer.
- **Segmented input.** Use one focused editor and one `ElementInputHandler` at the active cell, not a second input below a preview. Keep IME preedit separate from committed text. Check the current step and buffer again in deferred callbacks; test partial paste, composition, correction and Enter after auto-submit. Verify each cell with `quad.bounds.is_contained_within(&quad.content_mask.bounds)`; a size match alone can include a partially clipped cell.
- **Enter and IME in GPUI CE 0.3.0.** In tests, `Window::dispatch_keystroke` can send an unconsumed Enter to the focused input handler as a newline after key-down. A single-line normalizer may strip it but still emit a change and clear a validation error. For handled submits with no marked text, call `window.prevent_default()` and `cx.stop_propagation()`; keep IME composition and multiline shortcuts separate. Assert the error survives an empty submit and the next edit clears it, not just that the command queue is empty.
- **Windows pixel checks.** With synthetic data only, enable `test-support` on the GPUI platform crate as well as GPUI. On the native backend, `Window::render_to_image()` rasterizes the last scene with DirectX without capturing the desktop. For `show: false`, initial bounds can differ from the request. Call `resize`, yield to the event loop, check `viewport_size()` and the image dimensions, then inspect the frame after `window.draw(cx).clear(cx)`. This does not verify desktop composition or native input.
- **Clicking links below wrapped text.** A native screenshot's link position can miss in GPUI CE 0.3.0 TestApp when the title wraps differently. From a measured anchor, simulate pointer moves within the visible region and draw after each move until the expected hover quad appears. Check its bounds against the content mask. Divide the quad center by `Window::scale_factor()` to click in logical pixels, then assert the command and focus. For scannable symbols, also decode the native raster with an independent reader using only synthetic text. Check that loading and expired frames contain no decodable symbol.
- **Focus across stacked dialogs.** Before opening the first layer, save the focused editor’s `FocusHandle` and move focus off the form. Do not overwrite the saved handle when opening a child dialog. A delayed snapshot may acknowledge the same visible step; preserve the exact subfield in that case, but replace the target on a real step change. Restore focus only when the last layer closes. In `TestApp`, inject both transitions while the dialog is open, draw after dismissal, then check `is_focused(window)`, the original buffer and the command queue.
- **Underlines and editor overlays.** In GPUI CE 0.3.0, `Window::painted_quads()` can show several transparent border quads with identical bounds but different strip masks. For an underline, require one mask to cover the full width and thickness of the bottom edge, not the whole field. Reserve trailing padding for an overlaid button and use `.block_mouse_except_scroll()` on it. Select multibyte text, click the button and check the byte range and editor focus. For a password reveal, test window deactivation separately from editor blur.
- **Wrapped errors at high zoom.** Stable button bounds do not prove that a preceding message fits. Compare the native frames immediately before and after showing a two-line error with a descender on its last line. If the last changed row touches the button, check for clipped glyphs. Give the text bottom padding inside its clipping boundary, reserve that space in the empty state too, then check the gap and button coordinates at fractional zoom as well as 200%.
- **Retained editor after submit.** When a shell restores focus during render after a button click, `is_focused(window)` can be true while the retained editor still paints its blurred underline. Notify the editor entity itself (`cx.notify()` in its update) when scheduling that restoration, not only the shell. Test the click path and check both the handle and the painted underline on the next draw. Enter alone can miss this because it need not blur the editor.

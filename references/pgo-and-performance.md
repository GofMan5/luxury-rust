# Performance Engineering, SoA/SIMD & LLVM PGO Pipeline

Playbook for high-throughput optimization, 4-stage benchmarking, deterministic A/B parity, and Profile-Guided Optimization.

## 1. Optimization Discipline (Measure First)

Never optimize blindly. Establish reproducible numbers before and after every change:
- **Latency & throughput:** `criterion` or `divan` microbenchmarks using `std::hint::black_box`, plus end-to-end wall-clock runs on representative workloads.
- **Memory & allocations:** measure peak RSS and allocation counts before/after.
- **Keep readability & safety:** all optimizations remain `#![forbid(unsafe_code)]`. Safe Rust + LLVM auto-vectorization matches or beats hand-written C when memory layout is clean.

## 2. The 4-Stage Performance Staircase

When rewriting or optimizing a performance-critical system, isolate gains across 4 stages:

1. **Baseline (`baseline` / `1.0x`)** — original implementation or unoptimized Rust code measured on fixed deterministic inputs.
2. **Clean Idiomatic Safe Rust (`safe_rust`)** — eliminate redundant `.clone()`, reuse caller-owned buffers (`&mut Vec<u8>`), replace string `+` with `write!`, pre-size with `Vec::with_capacity`, swap `HashMap` for `IndexMap`/`foldhash` (trusted keys only), replace `std::sync::Mutex` with `parking_lot` or lock-free channels (`flume`), and optionally set `#[global_allocator]` to `mimalloc` in `crates/app`.
3. **Data-Oriented SoA & Auto-Vectorizable Loops (`soa_simd`)**:
   - **Struct-of-Arrays (SoA):** split hot fields (`positions_x: Vec<f32>`, `velocities_x: Vec<f32>`) out of cold metadata (`names: Vec<String>`) so inner loops stream contiguous cache lines without pointer chasing (`Box<dyn Trait>` inside tight loops kills vectorization!).
   - **Slice-based SIMD-friendly loops:** iterate equal-length slices (`xs.iter_mut().zip(vs).for_each(...)` or fixed-width chunks `chunks_exact(8)`) with no early breaks or inner branches so LLVM emits AVX2/NEON vector instructions automatically. Verify assembly or `RUSTFLAGS="-C target-cpu=native"` benchmarks.
   - **Zero-copy I/O & parsing:** use `bytes::Bytes`, `memchr`, `memmap2` (only when file immutability contract allows — note `memmap2` requires `unsafe`, so prefer buffered `BufReader` / `tokio::io` / `rkyv` in 100% `#![forbid(unsafe_code)]` crates!), and arena/slab indices (`slotmap`, `slab`) instead of graph pointers.
4. **Release LTO + LLVM PGO (`pgo_lto`)** — compile with fat LTO, `codegen-units = 1`, `panic = "abort"`, and Profile-Guided Optimization.

## 3. LLVM Profile-Guided Optimization (PGO) Workflow

### Check Tool Availability
First inspect whether `llvm-profdata` (via `rustup component add llvm-tools-preview` or system LLVM) is present:

```bash
which llvm-profdata || find "$(rustc --print sysroot)" -name "llvm-profdata*" 2>/dev/null
```

### Full 3-Step PGO Pipeline (When `llvm-profdata` is Available)

1. **Instrumented build:**
   ```bash
   rm -rf ./pgo-data
   RUSTFLAGS="-Cprofile-generate=./pgo-data" cargo build --release --workspace
   ```
2. **Collect representative profiles** (run realistic deterministic workloads, NOT synthetic empty runs):
   ```bash
   ./target/release/<app_bin> <representative_workload_1>
   ./target/release/<app_bin> <representative_workload_2>
   ```
3. **Merge & rebuild with PGO + native CPU tuning:**
   ```bash
   llvm-profdata merge -o ./pgo-data/merged.profdata ./pgo-data
   RUSTFLAGS="-Cprofile-use=./pgo-data/merged.profdata -Ctarget-cpu=native" \
     cargo build --release --workspace
   ```
4. **Re-verify:** run `cargo test --release --workspace` (or release binary parity checks) to confirm identical semantics and record before/after wall-clock time, throughput, and peak RSS. Clean up `./pgo-data` after recording metrics so profile artifacts aren't committed.

### Fallback When `llvm-profdata` is Unavailable

Build with `[profile.release]` (`opt-level = 3`, `lto = "fat"`, `codegen-units = 1`, `strip = true`, `panic = "abort"`) plus `RUSTFLAGS="-Ctarget-cpu=native"` for local benchmarks (omit `-Ctarget-cpu=native` when shipping portable distribution binaries). Report cleanly in `FINAL_REPORT.md` that LLVM PGO was skipped due to missing `llvm-profdata`.

## 4. A/B Differential Parity Protocol

When verifying a rewrite or an aggressive optimization against a baseline:
1. Drive both baseline and candidate with identical deterministic inputs/seeds (`N >= 5` distinct seeds covering normal, empty, boundary, and stress cases).
2. Compare byte-exact outputs for discrete tasks, or document `max_abs_error` / relative epsilon for floating-point kernels (accounting for FMA contraction `-C target-feature` differences if any).
3. On mismatch, binary-search / bisect the earliest diverging step or function rather than guessing; fix root cause and re-run the full verification suite.

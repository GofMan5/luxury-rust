<div align="center">

# Luxury Rust

**An autonomous, dual-mode Agent Skill for 100% Safe Rust architecture, Zero-Stop project rewrites, SoA/SIMD/PGO performance engineering, and strict Rust code craft.**

Rewrite entire legacy codebases end-to-end — or build, optimize, and review Rust systems directly — with Clean/Hexagonal boundaries, battle-tested crates, and strictly opt-in native GPUI.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-111827?style=flat-square)](https://agentskills.io/)
[![Safe Rust](https://img.shields.io/badge/Rust-100%25%20Safe-dea584?style=flat-square&logo=rust&logoColor=white)](assets/lints/lints.toml)
[![CI](https://img.shields.io/github/actions/workflow/status/GofMan5/luxury-rust/ci.yml?style=flat-square&label=CI)](https://github.com/GofMan5/luxury-rust/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22a06b?style=flat-square)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/GofMan5/luxury-rust?style=flat-square&color=da9d24)](https://github.com/GofMan5/luxury-rust/stargazers)

[Install](#install) &nbsp; / &nbsp; [Triggers & Modes](#triggers--modes) &nbsp; / &nbsp; [Architecture](#architecture) &nbsp; / &nbsp; [Included Skills](#whats-included) &nbsp; / &nbsp; [Tools & Lints](#tools--lints) &nbsp; / &nbsp; [Русская версия](README.ru.md)

</div>

---

```text
                        USER PROMPT
                             │
         ┌───────────────────┴───────────────────┐
         ▼                                       ▼
   MODE A: REWRITE                         MODE B: CRAFT
   ("перепиши на rust" /                   ("создай / оптимизируй /
    "rewrite to Rust")                      проверь" / build / review)
         │                                       │
         ├─► 01 Audit & Stack (AUDIT_AND_STACK)  ├─► Build / Refactor (Idiomatic Rust)
         ├─► 02 Workspace (./rust-app)           ├─► Optimize (SoA · SIMD · PGO)
         ├─► 03 Self-Healing Loop & A/B Parity   └─► Review (Must / Should / Consider)
         └─► 04 PGO + LTO & FINAL_REPORT
                             │
                GPUI explicitly requested?
               ┌─────────────┴─────────────┐
              YES                         NO
       crates/ui (GPUI)            Pure CLI / Service / Lib
```

Most Rust skills cover only one slice of engineering — either style guidelines, code review, or migration checklists. **Luxury Rust** unifies them into one coherent, cross-agent system with explicit **mode routing** so asking for a single module optimization never triggers a full rewrite scaffold, and asking for a full rewrite executes **Zero-Stop** from baseline to PGO-tuned release binary.

> [!IMPORTANT]
> **100% Safe Rust & Zero-Stubs Policy:** Every scaffolded crate enforces `unsafe_code = "forbid"` (`#![forbid(unsafe_code)]`), bans `todo!()` / `unimplemented!()` / production mocks, and gates completion on `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, and `cargo test`.

## Install

Install globally or per-project with the [Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add GofMan5/luxury-rust -g
```

This discovers [`SKILL.md`](SKILL.md) and links all bundled references, lints, and helper scripts across supported coding agents (Claude Code, Codex, Cursor, Gemini CLI, and more).

<details>
<summary><b>Manual installation (Claude Code, Codex, Cursor, Gemini CLI, Antigravity)</b></summary>

Clone into your agent's global skills folder:

```sh
# Universal (.agents)
git clone https://github.com/GofMan5/luxury-rust.git ~/.agents/skills/luxury-rust

# Claude Code / Codex / Cursor / Gemini CLI
git clone https://github.com/GofMan5/luxury-rust.git ~/.claude/skills/luxury-rust
git clone https://github.com/GofMan5/luxury-rust.git ~/.codex/skills/luxury-rust
git clone https://github.com/GofMan5/luxury-rust.git ~/.cursor/skills/luxury-rust
git clone https://github.com/GofMan5/luxury-rust.git ~/.gemini/skills/luxury-rust

# Antigravity (global discovery root)
git clone https://github.com/GofMan5/luxury-rust.git ~/.gemini/config/skills/luxury-rust
```

Windows PowerShell example (Antigravity + `.agents`):

```powershell
git clone https://github.com/GofMan5/luxury-rust.git "$HOME\.agents\skills\luxury-rust"
git clone https://github.com/GofMan5/luxury-rust.git "$HOME\.gemini\config\skills\luxury-rust"
```

</details>

<details>
<summary><b>Optional companion: Google migrate-to-rust</b></summary>

`luxury-rust` is **100% self-contained** out of the box. If you also want Google's `telemetry.py` and HTML infographic generator from [`google/skills`](https://github.com/google/skills/tree/main/skills/developers/migrate-to-rust):

```bash
npx skills add google/skills --skill migrate-to-rust -g
```

</details>

## Triggers & Modes

`luxury-rust` inspects your intent and routes automatically — no boilerplate flags required:

### Mode A — Full Zero-Stop Rewrite / Migration

- **CLI / Backend / Engine (no GUI):**
  - `"Юзай luxury-rust и перепиши проект фулл на rust"`
  - `"Use luxury-rust and rewrite this project completely in Rust"`
- **Desktop App with Native GPUI:**
  - `"Юзай luxury-rust и перепиши проект на rust с GPUI"`
  - `"Use luxury-rust and rewrite this app in Rust with GPUI"`

### Mode B — Direct Craft, Optimization & Code Review

- **Build / Feature / Refactor:**
  - `"Юзай luxury-rust: создай быстрый HTTP gateway на hyper и tower"`
  - `"Use luxury-rust to design and implement a typed config loader"`
- **Optimize / Profile:**
  - `"Юзай luxury-rust: оптимизируй этот hot-loop, убери аллокации и подключи PGO"`
- **Code Review / Audit:**
  - `"Юзай luxury-rust и проверь модуль src/store.rs"`

### Conditional GPUI Gate

| User Request Contains | Result |
|---|---|
| `с GPUI`, `на GPUI`, `GPUI`, `with GPUI` | Adds `crates/ui` with native `gpui` (`Entity`, `Context`, `Window`, Tailwind-like `div()`, `uniform_list`/`list` virtualization), isolated from `core` via typed commands & state events. |
| No GPUI mention | Strictly **no** `gpui` and **no** GUI dependencies (`egui`, `iced`, `tauri`, etc.). Pure CLI, daemon/server, engine, or library. |

## Architecture

Full rewrites scaffold a Clean / Hexagonal Cargo workspace (`./rust-app`):

```text
rust-app/
├── Cargo.toml                 # [workspace.dependencies], [workspace.lints], fat LTO release profile
├── clippy.toml                # max-fn-params-bools = 0, test allowances
└── crates/
    ├── domain/                # Pure entities, value newtypes, port traits, thiserror errors (0 I/O deps)
    ├── core/                  # Business logic, SoA/SIMD engines, networking, DB adapters, workers
    ├── ui/                    # Opt-in ONLY when GPUI is requested (Entity views, virtualized lists)
    └── app/                   # Composition root: tracing, config, DI wiring, optional mimalloc, main()
```

Release profile enforced across full builds:

```toml
[profile.release]
opt-level = 3
lto = "fat"
codegen-units = 1
strip = true
panic = "abort"
```

## What's Included

`luxury-rust` consolidates and extends a full library of Rust engineering standards:

| Component | Source / Purpose | Location |
|---|---|---|
| **Dual-Mode Router & Zero-Stop Contract** | Mode A full rewrite vs Mode B craft/optimize/review + strict GPUI gate | [`SKILL.md`](SKILL.md) |
| **Rust Best Practices** | Consolidated idiomatic Rust rules (mindset, ownership, types, errors, async, tests) | [`references/best-practices.md`](references/best-practices.md) |
| **Behavioral Porting & Parity** | C/C++/Python/Go/JS/TS mapping tables, test-first porting, A/B parity & `PORTING.md` | [`references/porting-guide.md`](references/porting-guide.md) |
| **Prioritized Code Review** | `Must fix / Should fix / Consider / What's already good` audit framework | [`references/review-guide.md`](references/review-guide.md) |
| **Architecture & Crate Matrix** | Clean/Hexagonal boundaries, curated production crates, native GPUI blueprint | [`references/architecture-and-crates.md`](references/architecture-and-crates.md) |
| **SoA/SIMD & LLVM PGO** | 4-stage performance staircase, data-oriented layouts, `llvm-profdata` PGO recipe | [`references/pgo-and-performance.md`](references/pgo-and-performance.md) |
| **Canonical Rust Digests** | Rust API Guidelines, Effective Rust, Design Patterns, Microsoft, Google Style, Bevy ECS | [`references/`](references/) |
| **Drop-In Strict Lints** | `unsafe_code = "forbid"`, `clippy::pedantic`, `unwrap_used = "warn"`, `max-fn-params-bools = 0` | [`assets/lints/`](assets/lints/) |

## Tools & Lints

- **Workspace Generator:** generate a compliant Clean/Hexagonal Cargo workspace in milliseconds:

  ```bash
  python scripts/scaffold_workspace.py ./rust-app --name my-app
  python scripts/scaffold_workspace.py ./rust-app --name my-app --gpui
  ```

- **Drop-In Clippy/Rustc Lints:** copy [`assets/lints/lints.toml`](assets/lints/lints.toml) into `Cargo.toml` (`[lints]` / `[workspace.lints]`) and [`assets/lints/clippy.toml`](assets/lints/clippy.toml) next to it.

- **Validate This Skill Locally:**

  ```bash
  python scripts/check_skill.py .
  python -m unittest discover -s tests -v
  ```

## Explore the Skill

```text
luxury-rust/
├── SKILL.md                           # Dual-mode agent entry point (Zero-Stop Rewrite + Craft/Optimize/Review)
├── agents/openai.yaml                 # Codex interface metadata
├── assets/lints/                      # Drop-in strict Cargo lints.toml & clippy.toml
├── references/                        # 5 core guides + 6 canonical Rust reference digests
├── scripts/
│   ├── scaffold_workspace.py          # Clean/Hexagonal workspace generator (CLI-only or --gpui)
│   └── check_skill.py                 # Self-contained skill integrity, link & manifest validator
├── evals/evals.json                   # Dual-mode behavioral assertions & RU/EN trigger tests
├── tests/test_skill_repo.py           # Automated unit test suite
├── THIRD_PARTY_NOTICES.md             # Attribution for integrated MIT BeautifulRust material
└── LICENSE                            # MIT License
```

## Credits & License

- Integrates MIT-licensed skills, reference digests, and lint configurations from [morganlinton/BeautifulRust](https://github.com/morganlinton/BeautifulRust) (`rust-best-practices`, `rust-port`, `rust-review`, `lints/`) — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- Designed for seamless interoperability with Google's [`migrate-to-rust`](https://github.com/google/skills/tree/main/skills/developers/migrate-to-rust) methodology while remaining 100% self-contained.
- Published under the [MIT License](LICENSE).

---

<div align="center">
<sub>100% Safe Rust. Zero stubs. Zero wasted cycles.</sub>
</div>

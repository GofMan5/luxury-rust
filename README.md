<div align="center">

# Luxury Rust

**An autonomous, intent-adaptive Agent Skill for 100% Safe Rust architecture, Zero-Stop project rewrites, SoA/SIMD/PGO performance engineering, and strict Rust code craft.**

Rewrite entire legacy codebases end-to-end — or build, optimize, and review Rust systems directly in place — with Clean/Hexagonal boundaries, battle-tested crates, and strictly opt-in native GPUI.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-111827?style=flat-square)](https://agentskills.io/)
[![Safe Rust](https://img.shields.io/badge/Rust-100%25%20Safe-dea584?style=flat-square&logo=rust&logoColor=white)](assets/lints/lints.toml)
[![CI](https://img.shields.io/github/actions/workflow/status/GofMan5/luxury-rust/ci.yml?style=flat-square&label=CI)](https://github.com/GofMan5/luxury-rust/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22a06b?style=flat-square)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/GofMan5/luxury-rust?style=flat-square&color=da9d24)](https://github.com/GofMan5/luxury-rust/stargazers)

[Install](#install) &nbsp; / &nbsp; [How It Adapts](#how-it-adapts) &nbsp; / &nbsp; [Architecture](#architecture) &nbsp; / &nbsp; [Included Skills](#whats-included) &nbsp; / &nbsp; [Tools & Lints](#tools--lints) &nbsp; / &nbsp; [Русская версия](README.ru.md)

</div>

---

```text
                        TASK INTENT
                             │
         ┌───────────────────┼───────────────────┐
         ▼                   ▼                   ▼
   LEGACY REWRITE      GREENFIELD APP      IN-PLACE CRAFT
   (port/migrate)     (new Clean App)     (build / opt / review)
         │                   │                   │
         ├─► Audit & Stack   ├─► domain/core     ├─► Idiomatic Safe Rust
         ├─► ./rust-app      ├─► (opt) ui + app  ├─► SoA · SIMD · PGO
         ├─► A/B Parity      └─► Strict Lints    └─► Prioritized Audit
         └─► PGO + Report
                             │
                Desktop GUI / GPUI needed?
               ┌─────────────┴─────────────┐
              YES                         NO
       crates/ui (GPUI)            Pure CLI / Service / Lib
```

Most Rust skills cover only one slice of engineering — either style guidelines, code review, or migration checklists. **Luxury Rust** unifies them into one coherent, cross-agent system that **infers scope from your request and codebase**: asking to optimize a hot loop never dumps unwanted migration boilerplate, while asking to rewrite a whole repository runs **Zero-Stop** from baseline capture to PGO-tuned release binary.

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

## How It Adapts

No magic command flags or rigid phrasing required — just ask naturally with `luxury-rust`:

- **Full Legacy Rewrite (Headless CLI / Backend / Engine):**
  - `"Use luxury-rust and rewrite this project completely in Rust"`
  - `"Юзай luxury-rust и перепиши проект фулл на rust"`
- **Full Rewrite or New App with Native GPUI:**
  - `"Use luxury-rust and build a native GPUI desktop client for this service"`
  - `"Юзай luxury-rust и перепиши проект на rust с GPUI"`
- **In-Place Feature / Refactor / Architecture:**
  - `"Use luxury-rust to design and implement a typed config loader"`
  - `"Юзай luxury-rust: создай быстрый HTTP роутер на hyper и tower"`
- **Performance Tuning (SoA / SIMD / PGO):**
  - `"Юзай luxury-rust: оптимизируй этот hot-loop, убери аллокации и прогони PGO"`
- **Prioritized Code Review:**
  - `"Use luxury-rust to audit src/store.rs"` / `"Юзай luxury-rust и проверь модуль src/store.rs"`
- **Rust Prompt Architect Mode (`prompt-engine activate`):**
  - `"prompt-engine activate"` → locks the chat into a zero-tool, copy-paste-ready Rust prompt architect that turns raw drafts and agent reports into phased engineering prompts with a compact progress summary table. Exit with `"prompt-engine deactivate"`.

### UI Judgment

| Project Intent | Result |
|---|---|
| User wants a desktop GUI or GPUI interface | Creates `crates/ui` with native `gpui` (`Entity`, `Context`, `Window`, Tailwind-style `div()`, `uniform_list`/`list` virtualization), isolated from `core` via typed commands & events. |
| CLI, library, daemon, backend, or engine | Strictly **no** `gpui` and **no** GUI dependencies (`egui`, `iced`, `tauri`, etc.). |

## Architecture

Full rewrites and new multi-layer apps follow a Clean / Hexagonal Cargo workspace (`./rust-app`):

```text
rust-app/
├── Cargo.toml                 # [workspace.dependencies], [workspace.lints], fat LTO release profile
├── clippy.toml                # max-fn-params-bools = 0, test allowances
└── crates/
    ├── domain/                # Pure entities, value newtypes, port traits, thiserror errors (0 I/O deps)
    ├── core/                  # Business logic, SoA/SIMD engines, networking, DB adapters, workers
    ├── ui/                    # Opt-in ONLY when desktop GUI / GPUI applies (Entity views, virtualized lists)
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
| **Intent-Adaptive Pipeline & Craft Rules** | Zero-Stop full rewrites, in-place craft/optimization/review, opt-in GPUI | [`SKILL.md`](SKILL.md) |
| **Rust Best Practices** | Consolidated idiomatic Rust rules (mindset, ownership, types, errors, async, tests) | [`references/best-practices.md`](references/best-practices.md) |
| **Behavioral Porting & Parity** | C/C++/Python/Go/JS/TS mapping tables, test-first porting, A/B parity & `PORTING.md` | [`references/porting-guide.md`](references/porting-guide.md) |
| **Prioritized Code Review** | `Must fix / Should fix / Consider / What's already good` audit framework | [`references/review-guide.md`](references/review-guide.md) |
| **Architecture & Crate Matrix** | Clean/Hexagonal boundaries, curated production crates, native GPUI blueprint | [`references/architecture-and-crates.md`](references/architecture-and-crates.md) |
| **SoA/SIMD & LLVM PGO** | 4-stage performance staircase, data-oriented layouts, `llvm-profdata` PGO recipe | [`references/pgo-and-performance.md`](references/pgo-and-performance.md) |
| **Rust Prompt Architect (`prompt-engine activate`)** | Evolving zero-tool prompt rewriter, 1-pass review checklist, real engine/security/Windows patterns & progress table | [`references/prompt-engine.md`](references/prompt-engine.md) |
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
├── SKILL.md                           # Intent-adaptive entry point (Zero-Stop Rewrite + Craft/Optimize/Review)
├── agents/openai.yaml                 # Codex interface metadata
├── assets/lints/                      # Drop-in strict Cargo lints.toml & clippy.toml
├── references/                        # 6 core guides (incl. prompt-engine.md) + 6 canonical Rust digests
├── scripts/
│   ├── scaffold_workspace.py          # Clean/Hexagonal workspace generator (CLI-only or --gpui)
│   └── check_skill.py                 # Self-contained skill integrity, link & manifest validator
├── evals/evals.json                   # Behavioral assertions & intent checks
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

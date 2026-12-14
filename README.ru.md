<div align="center">

# Luxury Rust

**Автономный двухрежимный Agent Skill для 100% Safe Rust: полного переписывания проектов (Zero-Stop), Clean/Hexagonal архитектуры, SoA/SIMD/PGO-оптимизации и условного GPUI.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-111827?style=flat-square)](https://agentskills.io/)
[![Safe Rust](https://img.shields.io/badge/Rust-100%25%20Safe-dea584?style=flat-square&logo=rust&logoColor=white)](assets/lints/lints.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22a06b?style=flat-square)](LICENSE)

[English README](README.md) &nbsp; / &nbsp; [Установка](#установка) &nbsp; / &nbsp; [Режимы и триггеры](#режимы-и-триггеры) &nbsp; / &nbsp; [Что внутри](#что-входит-в-скилл)

</div>

---

## Установка

Через [Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add GofMan5/luxury-rust -g
```

Или вручную (`git clone` в нужные папки скиллов `~/.agents/skills/luxury-rust`, `~/.claude/skills/luxury-rust`, `~/.codex/skills/luxury-rust`, `~/.cursor/skills/luxury-rust`, `~/.gemini/skills/luxury-rust`, `~/.gemini/config/skills/luxury-rust`).

Опционально можно доставить [`migrate-to-rust`](https://github.com/google/skills/tree/main/skills/developers/migrate-to-rust) от Google (но `luxury-rust` полностью автономен и работает без внешних зависимостей):

```bash
npx skills add google/skills --skill migrate-to-rust -g
```

## Режимы и триггеры

Скилл автоматически распознаёт, что именно вы просите, и не создаёт лишних миграционных файлов при обычной разработке:

### Режим A — Полное переписывание проекта (Zero-Stop)

- **Без GUI (CLI, сервер, библиотека, движок):**
  - `Юзай luxury-rust и перепиши проект фулл на rust`
- **С нативным интерфейсом GPUI:**
  - `Юзай luxury-rust и перепиши проект на rust с GPUI`

Запускает 4-этапный конвейер без лишних вопросов:
1. Полный аудит, замер бейзлайна и выбор лучших крейтов (`AUDIT_AND_STACK.md`).
2. Clean/Hexagonal workspace `./rust-app` (`crates/domain`, `crates/core`, опционально `crates/ui` только при запросе GPUI, `crates/app`), `unsafe_code = "forbid"`, fat LTO, `MIGRATION_CHECKLIST.md`.
3. Перенос тестов и реализация в самоисправляющемся цикле (`cargo fmt --check`, `cargo check`, `cargo test`, `cargo clippy -- -D warnings`), SoA/SIMD и A/B parity-сверка против оригинала.
4. Релизная сборка с LLVM PGO (`llvm-profdata` при наличии), `PORTING.md` и `FINAL_REPORT.md`.

### Режим B — Создание, оптимизация и ревью кода на Rust

- **Создать фичу / модуль / сервис:**
  `Юзай luxury-rust: создай асинхронный прокси-роутер на hyper и tower`
- **Оптимизировать существующий код:**
  `Юзай luxury-rust: оптимизируй этот hot-loop, убери аллокации и клонирования`
- **Код-ревью и аудит:**
  `Юзай luxury-rust и проверь модуль src/store.rs`

Работает точечно в текущем репозитории: применяет лучшие практики Rust, запрещает `unsafe` и заглушки (`todo!()`, `unimplemented!()`), подбирает топовые крейты и выдаёт приоритизированный аудит (`Must fix` / `Should fix` / `Consider` / `What's already good`).

### Условие по GPUI

- **`с GPUI` / `на GPUI` / `GPUI`:** подключается нативный `gpui` (и совместимый `gpui-component`) в `crates/ui` с `Entity`, `Context`, `Window`, Tailwind-like `div()` и виртуализацией (`uniform_list`/`list`).
- **Без упоминания GPUI:** никаких GUI-крейтов — чистый CLI, сервер или библиотека.

## Что входит в скилл

- Единый роутер [`SKILL.md`](SKILL.md)
- Гайд по лучшим практикам Rust ([`references/best-practices.md`](references/best-practices.md)) + 6 выжимoк стандартов (`Rust API Guidelines`, `Effective Rust`, `Rust Design Patterns`, `Microsoft Rust Guidelines`, `Google Rust Style Guide`, `Bevy ECS`)
- Методика поведенческого портирования и A/B сверки ([`references/porting-guide.md`](references/porting-guide.md))
- Методика код-ревью ([`references/review-guide.md`](references/review-guide.md))
- Clean/Hexagonal архитектура, матрица крейтов и архитектура GPUI ([`references/architecture-and-crates.md`](references/architecture-and-crates.md))
- SoA/SIMD и конвейер LLVM PGO ([`references/pgo-and-performance.md`](references/pgo-and-performance.md))
- Строгие конфиги [`assets/lints/lints.toml`](assets/lints/lints.toml) и [`assets/lints/clippy.toml`](assets/lints/clippy.toml)
- Генератор workspace [`scripts/scaffold_workspace.py`](scripts/scaffold_workspace.py) и валидатор [`scripts/check_skill.py`](scripts/check_skill.py)

## Лицензия

[MIT License](LICENSE) &copy; 2026 GofMan5. Используемые открытые материалы [BeautifulRust](https://github.com/morganlinton/BeautifulRust) также распространяются по лицензии MIT и указаны в [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
